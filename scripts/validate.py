"""Validate Artificer's source files and release assets."""

import argparse
import hashlib
import json
import re
from pathlib import Path, PureWindowsPath
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def text(value, maximum, label):
    require(isinstance(value, str) and 0 < len(value.strip()) <= maximum,
            f"{label}: expected nonempty text of at most {maximum} characters")


def skill_metadata(path):
    require(path.name == "SKILL.md" and path.name in (entry.name for entry in path.parent.iterdir()),
            f"{path}: entrypoint must be named exactly SKILL.md")
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    require(len(lines) >= 5 and lines[0] == "---" and lines[3] == "---",
            f"{path}: use two frontmatter lines: name and JSON-quoted description")
    require(lines[1].startswith("name: ") and lines[2].startswith("description: "),
            f"{path}: frontmatter must contain only name and description, in that order")
    name = lines[1][6:]
    description = json.loads(lines[2][13:])
    require(re.fullmatch(NAME, name) and len(name) <= 64 and name == path.parent.name,
            f"{path}: skill name must match its folder and use single hyphens")
    text(description, 1024, str(path))
    require("<" not in description and ">" not in description, f"{path}: invalid description")
    require("\n".join(lines[4:]).strip(), f"{path}: empty skill body")
    return name, description


def check_links(path, boundary):
    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    # Keep file URLs visible to the path checks
    parser.validateLink = lambda target: True
    boundary = boundary.resolve()
    for block in parser.parse(path.read_text(encoding="utf-8")):
        for token in block.children or ():
            target = token.attrGet("href") or token.attrGet("src")
            if not target or target.startswith("#"):
                continue
            parts = urlsplit(target)
            message = f"{path}: broken or external local link: {target}"
            require(parts.scheme != "file" and len(parts.scheme) != 1, message)
            if parts.scheme or parts.netloc:
                continue
            local = unquote(parts.path) or path.name
            require(not PureWindowsPath(local).anchor, message)
            resolved = (path.parent / local).resolve()
            require(resolved.is_relative_to(boundary) and resolved.is_file(), message)
            current = path.parent
            for component in Path(local).parts:
                if component != "..":
                    require(component in (entry.name for entry in current.iterdir()), message)
                current /= component


def package_inputs(root):
    paths = [root / name for name in ("plugin.json", "LICENSE", "assets/icon.png")]
    paths.extend(sorted((root / "skills").glob("*/SKILL.md")))
    return sorted(paths, key=lambda path: path.relative_to(root).as_posix())


def source_digest(root):
    digest = hashlib.sha256()
    for path in package_inputs(root):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def validate(root):
    root = root.resolve()
    manifest = read_json(root / "plugin.json")
    require(isinstance(manifest, dict), "plugin.json: expected object")
    string_fields = {"$schema", "name", "version", "description", "homepage", "repository", "license"}
    require(set(manifest) <= string_fields | {"author", "keywords", "extensions"},
            "plugin.json: unknown root field; portable components use fixed paths")
    for key in string_fields & manifest.keys():
        require(isinstance(manifest[key], str), f"plugin.json: {key} must be a string")
    require(manifest.get("$schema") == SCHEMA, "plugin.json: unsupported schema")
    text(manifest.get("name"), 64, "plugin name")
    require(re.fullmatch(NAME, manifest["name"]), "plugin.json: use a submission-compatible name")
    require(re.fullmatch(r"\d+\.\d+\.\d+", manifest.get("version", "")),
            "plugin.json: use a release version such as 0.1.0")
    text(manifest.get("description"), 4000, "plugin description")
    author = manifest.get("author")
    require(isinstance(author, dict) and set(author) <= {"name", "email", "url"}, "Invalid author")
    require(all(isinstance(value, str) for value in author.values()), "Author fields must be strings")
    text(author.get("name"), 120, "author.name")
    keywords = manifest.get("keywords", [])
    require(isinstance(keywords, list) and len(keywords) <= 25
            and all(isinstance(value, str) for value in keywords), "Invalid keywords")
    extensions = manifest.get("extensions", {})
    require(isinstance(extensions, dict) and all(isinstance(value, dict) for value in extensions.values()),
            "Extensions must be objects")
    openai = extensions.get("com.openai", {})
    require(set(openai) == {"interface"}, "Update checks before adding OpenAI integration settings")
    interface = openai["interface"]
    require(isinstance(interface, dict), "OpenAI interface must be an object")
    limits = {"displayName": 30, "shortDescription": 30, "longDescription": 4000,
              "developerName": 80, "category": 80}
    require(set(interface) - {"websiteURL"} == set(limits) | {"capabilities", "defaultPrompt", "composerIcon", "logo"},
            "OpenAI interface: missing or unsupported fields")
    for key, maximum in limits.items():
        text(interface.get(key), maximum, key)
    if "websiteURL" in interface:
        text(interface["websiteURL"], 2048, "websiteURL")
        website = urlsplit(interface["websiteURL"])
        require(website.scheme == "https" and website.hostname,
                "websiteURL: expected an absolute HTTPS URL")
    for key, count, maximum in (("capabilities", 20, 120), ("defaultPrompt", 3, 128)):
        values = interface.get(key)
        require(isinstance(values, list) and len(values) <= count, f"Invalid {key}")
        for value in values:
            text(value, maximum, key)
    for key in ("composerIcon", "logo"):
        require(interface[key] == "./assets/icon.png", f"{key}: update the asset allowlist first")
    icon_path = root / "assets/icon.png"
    try:
        with Image.open(icon_path, formats=("PNG",)) as icon:
            require(icon.size == (96, 96), "Icon must be 96 by 96 pixels")
            icon.verify()
        with Image.open(icon_path, formats=("PNG",)) as icon:
            icon.load()
        # Pillow skips IEND's checksum
        with icon_path.open("rb") as png:
            png.seek(8)
            header = png.read(8)
            while len(header) == 8 and header[4:] != b"IEND":
                png.seek(int.from_bytes(header[:4], "big") + 4, 1)
                header = png.read(8)
            require(header + png.read(5) == b"\x00\x00\x00\x00IEND\xae\x42\x60\x82",
                    f"{icon_path}: invalid or incomplete PNG IEND chunk")
    except (OSError, SyntaxError, Image.DecompressionBombError) as error:
        raise ValueError(f"{icon_path}: invalid or incomplete PNG: {error}") from error

    skills_dir = root / "skills"
    require(skills_dir.is_dir(), "Missing skills directory")
    skill_paths = sorted(skills_dir.glob("*/SKILL.md"))
    require(skill_paths, "No skills discovered at skills/<name>/SKILL.md")
    expected = set(package_inputs(root))
    for path in expected | {root / "README.md", root / "AGENTS.md"}:
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root),
                f"Required file is missing or outside the source root; symlinks aren't allowed: {path}")
    for path in skills_dir.rglob("*"):
        require(not path.is_symlink(), f"Skill symlinks aren't packaged: {path}")
        if path.is_file():
            require(path in expected, f"Update package allowlist for skill resource: {path}")
        elif path.is_dir() and path.parent == skills_dir:
            require((path / "SKILL.md").is_file(), f"Undiscoverable skill: {path}")
    for path in skill_paths:
        skill_metadata(path)
        check_links(path, path.parent)
    docs = [root / "README.md", root / "AGENTS.md", *sorted((root / "docs").rglob("*.md"))]
    for path in docs:
        check_links(path, root)
    return len(skill_paths), source_digest(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        count, digest = validate(args.root)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Validation failed: {error}\n")
    print(f"Validated {count} skills; package-source SHA-256: {digest}")


if __name__ == "__main__":
    main()

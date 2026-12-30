"""Validate Artificer source files and report the package source digest."""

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
            f"{label}: enter nonempty text of at most {maximum} characters")


def skill_metadata(path):
    require(path.name == "SKILL.md" and path.name in (entry.name for entry in path.parent.iterdir()),
            f"{path}: name the file SKILL.md with this exact capitalization")
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    require(len(lines) >= 5 and lines[0] == "---" and lines[3] == "---",
            f"{path}: put name and a JSON-quoted description on separate lines between --- markers")
    require(lines[1].startswith("name: ") and lines[2].startswith("description: "),
            f"{path}: frontmatter must contain only name and description, in that order")
    name = lines[1][6:]
    description = json.loads(lines[2][13:])
    require(re.fullmatch(NAME, name) and len(name) <= 64 and name == path.parent.name,
            f"{path}: skill name must match its folder and fit in 64 characters. "
            "Use lowercase a-z or digits with single hyphens between words.")
    text(description, 1024, f"{path}: description")
    require("<" not in description and ">" not in description,
            f"{path}: remove angle brackets from the description")
    require("\n".join(lines[4:]).strip(),
            f"{path}: empty skill body. Add instructions below the frontmatter.")
    return name, description


def check_links(path, boundary):
    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    # MarkdownIt normally filters out file URLs before we can reject them
    parser.validateLink = lambda target: True
    boundary = boundary.resolve()
    for block in parser.parse(path.read_text(encoding="utf-8")):
        for token in block.children or ():
            target = token.attrGet("href") or token.attrGet("src")
            if not target or target.startswith("#"):
                continue
            parts = urlsplit(target)
            message = (f"{path}: invalid local link {target!r}. Use a relative path to an "
                       f"existing file under {boundary} with matching capitalization.")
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


def read_scenarios(root):
    cases = read_json(root / "tests/scenarios.json")
    skills = {path.parent.name for path in (root / "skills").glob("*/SKILL.md")}
    require(isinstance(cases, list) and cases, "Provide a scenario pair for each skill")
    seen = set()
    for case in cases:
        require(isinstance(case, dict), "Each scenario pair must be an object")
        for key in ("skill", "nearby_skill"):
            name = case.get(key)
            require(isinstance(name, str) and name in skills, f"Unknown {key}: {name}")
        skill = case["skill"]
        require(skill not in seen, f"Duplicate scenario for {skill}")
        seen.add(skill)
        require(skill != case["nearby_skill"], f"{skill}: choose a different nearby skill")
        for prefix in ("", "nearby_"):
            request = case.get(prefix + "request")
            checks = case.get(prefix + "checks")
            require(isinstance(request, str) and request.strip(),
                    f"{skill}: missing {prefix}request")
            require(isinstance(checks, list) and checks
                    and all(isinstance(item, str) and item.strip() for item in checks),
                    f"{skill}: provide nonempty {prefix}checks")
        require(case["request"].strip() != case["nearby_request"].strip(),
                f"{skill}: give the neighboring task a distinct request")
    require(seen == skills, f"Missing scenarios for {sorted(skills - seen)}")
    return cases


def validate(root):
    root = root.resolve()
    manifest = read_json(root / "plugin.json")
    require(isinstance(manifest, dict), "plugin.json: the root must be a JSON object")
    string_fields = {"$schema", "name", "version", "description", "homepage", "repository", "license"}
    require(set(manifest) <= string_fields | {"author", "keywords", "extensions"},
            "plugin.json: remove the unknown root field. Portable components use fixed paths.")
    for key in string_fields & manifest.keys():
        require(isinstance(manifest[key], str), f"plugin.json: {key} must be a string")
    require(manifest.get("$schema") == SCHEMA, f"plugin.json: set $schema to {SCHEMA}")
    text(manifest.get("name"), 64, "plugin name")
    require(re.fullmatch(NAME, manifest["name"]),
            "plugin.json: name must use lowercase a-z or digits with single hyphens between words")
    require(re.fullmatch(r"\d+\.\d+\.\d+", manifest.get("version", "")),
            "plugin.json: use a major.minor.patch release version")
    text(manifest.get("description"), 4000, "plugin description")
    author = manifest.get("author")
    require(isinstance(author, dict) and set(author) <= {"name", "email", "url"},
            "plugin.json: author must be an object with name and optional email and url fields")
    require(all(isinstance(value, str) for value in author.values()),
            "plugin.json: author fields must be strings")
    text(author.get("name"), 120, "author.name")
    keywords = manifest.get("keywords", [])
    require(isinstance(keywords, list) and len(keywords) <= 25
            and all(isinstance(value, str) for value in keywords),
            "plugin.json: keywords must be an array of at most 25 strings")
    extensions = manifest.get("extensions", {})
    require(isinstance(extensions, dict) and all(isinstance(value, dict) for value in extensions.values()),
            "plugin.json: extensions must map each extension name to a JSON object")
    openai = extensions.get("com.openai", {})
    require(set(openai) == {"interface"},
            "plugin.json: com.openai must contain only the interface field")
    interface = openai["interface"]
    require(isinstance(interface, dict), "plugin.json: com.openai.interface must be an object")
    limits = {"displayName": 30, "shortDescription": 30, "longDescription": 4000,
              "developerName": 80, "category": 80}
    require(set(interface) - {"websiteURL"} == set(limits) | {"capabilities", "defaultPrompt", "composerIcon", "logo"},
            "com.openai.interface: check required fields and remove unsupported keys. "
            "Only websiteURL is optional.")
    for key, maximum in limits.items():
        text(interface.get(key), maximum, key)
    if "websiteURL" in interface:
        text(interface["websiteURL"], 2048, "websiteURL")
        website = urlsplit(interface["websiteURL"])
        require(website.scheme == "https" and website.hostname,
                "websiteURL: expected an absolute HTTPS URL")
    for key, count, maximum in (("capabilities", 20, 120), ("defaultPrompt", 3, 128)):
        values = interface.get(key)
        require(isinstance(values, list) and len(values) <= count,
                f"{key}: use an array of at most {count} strings")
        for value in values:
            text(value, maximum, key)
    for key in ("composerIcon", "logo"):
        require(interface[key] == "./assets/icon.png",
                f"{key}: use ./assets/icon.png, the only image on the package allowlist")
    icon_path = root / "assets/icon.png"
    try:
        with Image.open(icon_path, formats=("PNG",)) as icon:
            require(icon.size == (96, 96), f"{icon_path}: icon must be 96 by 96 pixels")
            icon.verify()
        with Image.open(icon_path, formats=("PNG",)) as icon:
            icon.load()
        # Pillow stops before checking the IEND checksum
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
    require(skills_dir.is_dir(), f"Missing skills directory: {skills_dir}")
    skill_paths = sorted(skills_dir.glob("*/SKILL.md"))
    require(skill_paths, "No skills discovered at skills/<name>/SKILL.md")
    expected = set(package_inputs(root))
    for path in expected | {root / "README.md", root / "AGENTS.md"}:
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root),
                f"{path}: provide a regular file inside the source tree without a symlink")
    for path in skills_dir.rglob("*"):
        require(not path.is_symlink(), f"{path}: remove the symlink from the skill folder")
        if path.is_file():
            require(path in expected,
                    f"{path}: skill resource is missing from the package allowlist")
        elif path.is_dir() and path.parent == skills_dir:
            require((path / "SKILL.md").is_file(), f"{path}: missing SKILL.md in the skill folder")
    for path in skill_paths:
        skill_metadata(path)
        check_links(path, path.parent)
    read_scenarios(root)
    docs = [root / "README.md", root / "AGENTS.md", *sorted((root / "docs").rglob("*.md"))]
    for path in docs:
        check_links(path, root)
    return len(skill_paths), source_digest(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT,
                        help="Artificer source directory (defaults to this checkout).")
    args = parser.parse_args()
    try:
        count, digest = validate(args.root)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Validation failed: {error}\n")
    print(f"Validated {count} skills; package-source SHA-256: {digest}")


if __name__ == "__main__":
    main()

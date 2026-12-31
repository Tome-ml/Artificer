"""Publish the verified distribution from the main branch workflow."""

import hashlib
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_STORED, BadZipFile, ZipFile

from checks import linked
from commits import git, resolve
from package import package_files
from version import precedence, read_version, unique_object

REPOSITORY = "Tome-ml/Artificer"
SECTIONS = ("Added", "Changed", "Fixed", "Research", "Breaking Changes")
PREFIX = re.compile(
    r"(feat(?:ure)?|fix|bugfix|hotfix|docs?|tests?|ci|build|perf|refactor|chore|style|"
    r"revert|research|breaking(?:[ -]change)?|release|format|[a-z][\w-]*(?=[(!]))"
    r"(?:\([^)]+\))?(!?):\s*", re.I
)
DETAIL = re.compile(r"(research|breaking[ -]change):\s*", re.I)
HOUSEKEEPING = re.compile(
    r"(?:(?:prepare|cut|publish|bump|update|set|release)(?: the)?(?: release| version)?"
    r"(?: to)? v?\d+\.\d+\.\d+|v?\d+\.\d+\.\d+|(?:format|reformat|tidy) "
    r"(?:code|sources?|files|whitespace)|(?:run|apply) (?:ruff|black|formatting))", re.I
)


def _entry(line):
    prefix = PREFIX.match(line)
    text = line[prefix.end():].strip() if prefix else line
    text = re.sub(r"(?:\s+\(#\d+\)|[.!?])+$", "", text).strip()
    if not text or not text.isprintable():
        return None
    verb = text.split()[0].lower()
    kind = prefix[1].lower() if prefix else verb
    if prefix and (prefix[2] or kind.startswith("breaking")):
        section = "Breaking Changes"
    elif (prefix and kind in {"style", "format"}) or HOUSEKEEPING.fullmatch(text):
        return None
    elif kind in {"add", "added", "feat", "feature", "introduce"}:
        section = "Added"
    elif kind in {"fix", "fixed", "fixes", "correct", "repair", "bugfix", "hotfix"}:
        section = "Fixed"
    elif kind in {"research", "study", "evaluation", "evaluate"}:
        section = "Research"
    else:
        section = "Changed"
        if kind == "revert" and prefix and verb != "revert":
            text = "Revert " + text
    return section, text


def notes(log):
    entries = {}
    for message in log.split("\0"):
        lines = message.strip().splitlines()
        if not lines or lines[0].startswith(("fixup! ", "squash! ", "amend! ")):
            continue
        title, *body = lines
        if title.startswith("Merge pull request "):
            title = next((line.strip() for line in body if line.strip()), "")
            if re.match(r"(?i)(co-authored-by|signed-off-by):", title):
                title = ""
        elif title.startswith(("Merge branch ", "Merge remote-tracking branch ", "Merge tag ")):
            title = ""
        for line in [title, *(line for line in body if DETAIL.match(line))]:
            entry = _entry(line)
            if entry:
                section, text = entry
                key = text.casefold()
                if key not in entries or section == "Breaking Changes":
                    entries[key] = entry
    groups = {section: [] for section in SECTIONS}
    for section, text in entries.values():
        escaped = html.escape(text, quote=False).replace("@", "&#64;")
        groups[section].append("- " + re.sub(r"([\\\[\]])", r"\\\1", escaped))
    return "\n\n".join("## " + name + "\n" + "\n".join(items)
                       for name, items in groups.items() if items)


def release_notes(head, tag, previous=None):
    if git("rev-parse", "--is-shallow-repository").strip() != "false":
        raise ValueError("Fetch full history before generating release notes")
    span = head
    if previous:
        old_tag, base = previous
        if base not in git("rev-list", "--first-parent", head).splitlines():
            raise ValueError("Published revision is outside the first-parent history")
        span = f"{base}..{head}"
    body = notes(git("log", "--first-parent", "--reverse", "-z", "--format=%B", span))
    if not body and previous:
        return f"[Full comparison](https://github.com/{REPOSITORY}/compare/{old_tag}...{tag})"
    return body


def stable(version):
    if not isinstance(version, str) or "-" in version or "+" in version:
        raise ValueError("Expected a final major.minor.patch release")
    return precedence(version)


def version_at(sha):
    data = json.loads(git("show", f"{sha}:plugin.json"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or data.get("name") != "artificer":
        raise ValueError(f"Expected Artificer metadata at {sha}")
    return stable(data.get("version"))


def check_push(head):
    if (os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_EVENT_NAME") != "push"
            or os.getenv("GITHUB_REF") != "refs/heads/main" or os.getenv("GITHUB_JOB") != "publish"
            or os.getenv("GITHUB_REPOSITORY") != REPOSITORY or not os.getenv("GH_TOKEN")):
        raise ValueError("Publication requires a push to main in the release job")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes(),
                       object_pairs_hook=unique_object)
    before = event["before"]
    if (event["ref"] != "refs/heads/main" or event["repository"]["full_name"] != REPOSITORY
            or event["after"] != head or not re.fullmatch("[0-9a-f]{40}", head)
            or not re.fullmatch("[0-9a-f]{40}", before) or resolve("HEAD") != head
            or git("rev-parse", "--is-shallow-repository").strip() != "false"):
        raise ValueError("Check push revisions and fetch full history for the tested commit")
    current = version_at(head)
    if before == "0" * 40:
        if git("rev-list", "-1", "--parents", head).strip() != head:
            raise ValueError("Cannot establish the previous main revision")
    else:
        git("merge-base", "--is-ancestor", before, head)
        if current < version_at(before):
            raise ValueError("Version regression since the previous push")


def artifacts(root, head):
    version = read_version(root / "plugin.json")
    stable(version)
    archive = root / "dist" / f"artificer-{version}.zip"
    checksum = archive.with_suffix(".zip.sha256")
    if (linked(archive.parent)
            or {p.name for p in archive.parent.iterdir()} != {archive.name, checksum.name}
            or any(linked(p) or not p.is_file() or p.stat().st_nlink != 1
                   for p in (archive, checksum))):
        raise ValueError(f"Expected only {archive.name} and {checksum.name} in dist")
    assets = {p.name: {"size": p.stat().st_size,
                       "digest": "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()}
              for p in (archive, checksum)}
    digest = assets[archive.name]["digest"].removeprefix("sha256:")
    if checksum.read_bytes() != f"{digest}  {archive.name}\n".encode():
        raise ValueError("Distribution differs from the validated checksum. Rerun validation.")
    expected = package_files(root)
    with ZipFile(archive) as package:
        if package.namelist() != sorted(expected) or package.comment:
            raise ValueError("Unexpected archive manifest. Check the package allowlist.")
        for entry in package.infolist():
            content = expected[entry.filename]
            if (entry.external_attr >> 16 != 0o100644 or entry.compress_type != ZIP_STORED
                    or entry.file_size != len(content) or entry.orig_filename != entry.filename
                    or entry.flag_bits or entry.extra or entry.comment
                    or package.read(entry) != content):
                raise ValueError(f"Archive entry differs from the tested source: {entry.filename}")
    return {"commit": head, "version": version, "assets": assets}


def verified_build(root, head, expected=None):
    if not re.fullmatch("[0-9a-f]{40}", head) or resolve("HEAD") != head:
        raise ValueError("Checkout differs from the tested commit")
    if git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Expected a clean checkout before verifying the distribution")
    manifest = artifacts(root, head)
    if expected is not None and manifest != json.loads(expected, object_pairs_hook=unique_object):
        raise ValueError("Downloaded distribution differs from the tested build")
    return manifest


def listing(resource):
    # Only a successful, complete listing can establish absence, including drafts
    output = subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{{owner}}/{{repo}}/{resource}?per_page=100"
    ])
    pages = json.loads(output)
    if not pages or not isinstance(pages, list) or not all(isinstance(p, list) for p in pages):
        raise ValueError(f"Unexpected GitHub response listing {resource}")
    return [item for page in pages for item in page]


def publish(tag, archive, checksum, sha):
    existing = [item for item in listing("releases") if item["tag_name"] == tag]
    if any(item["draft"] for item in existing):
        raise ValueError(f"Inspect draft {tag} and its assets before retrying")
    if existing:
        print(f"Keeping published release {tag} unchanged.")
        return

    tags = {item["name"]: item["commit"]["sha"] for item in listing("tags")}
    if tag in tags:
        if tags[tag] != sha:
            raise ValueError(f"{tag} points to {tags[tag]}, not {sha}. Check plugin.json.")
    else:
        # Creating a ref fails if a competing publisher claimed it after the lookup
        subprocess.run(["gh", "api", "--method", "POST", "repos/{owner}/{repo}/git/refs",
                        "-f", f"ref=refs/tags/{tag}", "-f", f"sha={sha}"], check=True)
    subprocess.run(["gh", "release", "create", tag, archive, checksum, "--verify-tag",
                    "--target", sha, "--title", tag, "--generate-notes"], check=True)


def main():
    head = os.getenv("GITHUB_SHA", "")
    if sys.argv[1:] == ["verify"]:
        print("manifest=" + json.dumps(verified_build(Path.cwd(), head), separators=(",", ":")))
        return
    if sys.argv[1:] != ["publish"]:
        sys.exit("Use verify for local checks. Publication requires a push to main.")
    check_push(head)
    manifest = verified_build(Path.cwd(), head, os.environ["VERIFIED_MANIFEST"])
    archive, checksum = (Path("dist") / name for name in manifest["assets"])
    publish("v" + manifest["version"], archive, checksum, head)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, BadZipFile,
            subprocess.CalledProcessError) as error:
        sys.exit(f"Publication stopped: {error}. Check the tag and any draft before retrying.")

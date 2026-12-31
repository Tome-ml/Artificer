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
    r"(feat(?:ure)?|added|changed|fix(?:ed|es)?|bugfix|hotfix|docs?|tests?|ci|build|perf|"
    r"refactor|chore|style|"
    r"revert|research|breaking(?:[ -]change)?|release|format|[a-z][\w-]*(?=[(!]))"
    r"(?:\([^)]+\))?(!?):\s*", re.I
)
DETAIL = re.compile(r"(research|breaking[ -]change):\s*", re.I)
RELEASE_NUMBER = r"v?\d+\.\d+\.\d+"
HOUSEKEEPING = re.compile(
    r"(?:(?:(?:prepare|cut|publish|bump|update|set|release)(?: the)?(?: artificer)?"
    rf"(?: release| version)?(?: from {RELEASE_NUMBER})?(?: to)? )?{RELEASE_NUMBER}"
    r"|(?:format|reformat|tidy) "
    r"(?:code|sources?|files|whitespace)|(?:run|apply) (?:ruff|black|formatting))", re.I
)


def _entry(line):
    prefix = PREFIX.match(line)
    text = line[prefix.end():].strip() if prefix else line
    text = re.sub(r"(?:\s+\(#\d+\)|\s+\[(?:skip ci|ci skip)\]|[.!?])+$", "", text,
                  flags=re.I).strip()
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
        elif title.startswith(("Merge branch ", "Merge remote-tracking branch ", "Merge tag ",
                               "Merge request !")):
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


def api(resource, *, method="GET", data=None, upload=None, pages=False):
    route = f"repos/{REPOSITORY}/{resource}"
    command = ["gh", "api", "--method", method]
    payload = None
    if pages:
        command.extend(["--paginate", "--slurp"])
        route += "?per_page=100"
    elif upload:
        route = f"https://uploads.github.com/{route}?name={upload.name}"
        command.extend(["--input", str(upload), "-H", "Content-Type: application/octet-stream"])
    elif data is not None:
        command.extend(["--input", "-"])
        payload = json.dumps(data).encode()
    output = subprocess.check_output([*command, route], input=payload)
    result = json.loads(output, object_pairs_hook=unique_object)
    if pages:
        if (not isinstance(result, list) or not result
                or not all(isinstance(page, list) for page in result)):
            raise ValueError(f"Unexpected GitHub response listing {resource}")
        return [item for page in result for item in page]
    if not isinstance(result, dict):
        raise ValueError(f"Unexpected GitHub response for {resource}")
    return result


def history(tag, head):
    tags = {}
    for item in api("tags", pages=True):
        name = item["name"]
        if name in tags:
            raise ValueError(f"Ambiguous tag {name}")
        tags[name] = item["commit"]["sha"]

    current = None
    published = {}
    for item in api("releases", pages=True):
        name = item["tag_name"]
        if type(item["draft"]) is not bool or type(item["prerelease"]) is not bool:
            raise ValueError("Invalid GitHub release status")
        if name == tag:
            if current or item["prerelease"]:
                raise ValueError(f"Conflicting releases for {tag}")
            current = item
        if item["draft"] or item["prerelease"]:
            continue
        if not isinstance(name, str) or not name.startswith("v") or not item["published_at"]:
            raise ValueError(f"Unrecognized stable publication {name}")
        version = stable(name[1:])
        target = tags.get(name)
        if (not target or not re.fullmatch("[0-9a-f]{40}", target)
                or item["target_commitish"] != target or version in published):
            raise ValueError(f"Check the published revision and tag for {name}")
        published[version] = (name, target)

    if tag[1:] in tags or (tag in tags and (not current or current["draft"])):
        raise ValueError(f"Inspect the existing tag for {tag} before retrying")
    latest = max(published, default=None)
    previous = published.get(latest)
    if latest:
        if latest > stable(tag[1:]):
            raise ValueError(f"Superseded by {previous[0]}")
        lineage = git("rev-list", "--first-parent", head).splitlines()
        positions = {sha: i for i, sha in enumerate(lineage)}
        order = [positions.get(published[v][1], -1) for v in sorted(published, reverse=True)]
        if -1 in order or order != sorted(set(order)) or version_at(previous[1]) != latest:
            raise ValueError("Published versions disagree with main history or plugin.json")
    return previous, current


def check_main(head):
    if api("git/ref/heads/main")["object"]["sha"] != head:
        raise ValueError("Stale workflow. Check the run for the current main revision.")


def release_path(item):
    if type(item["id"]) is not int or item["id"] <= 0:
        raise ValueError("Invalid GitHub release ID")
    return f"releases/{item['id']}"


def check_metadata(item, expected, path):
    body = item["body"] if item["body"] is not None else ""
    if (not isinstance(body, str) or item["draft"] is not expected["draft"]
            or item["prerelease"] is not False):
        raise ValueError(f"Unexpected release state for {path}")
    actual = {**item, "body": body.replace("\r\n", "\n")}
    if (release_path(item) != path or item["author"]["login"] != "github-actions[bot]"
            or any(actual[key] != value for key, value in expected.items())):
        raise ValueError(f"Conflicting release metadata. Inspect {path} before retrying.")


def check_assets(path, assets, *, partial=False, compare=True):
    missing = set(assets)
    for item in api(path + "/assets", pages=True):
        name = item["name"]
        if (name not in missing or item["state"] != "uploaded" or type(item["size"]) is not int
                or item["size"] <= 0
                or not re.fullmatch("sha256:[a-f0-9]{64}", item["digest"] or "")
                or compare and any(item[k] != v for k, v in assets[name].items())):
            raise ValueError(f"Unexpected or mismatched release asset {name}")
        missing.remove(name)
    if missing and not partial:
        raise ValueError(f"Missing release assets: {sorted(missing)}")
    return sorted(missing)


def publish(manifest):
    head = manifest["commit"]
    tag = "v" + manifest["version"]
    assets = manifest["assets"]
    previous, current = history(tag, head)
    if current and not current["draft"]:
        if current["name"] != tag:
            raise ValueError(f"Unexpected published title for {tag}")
        # Later documentation pushes need not reproduce a historical distribution
        check_assets(release_path(current), assets, compare=current["target_commitish"] == head)
        print(f"Keeping published release {tag} unchanged.")
        return

    body = release_notes(head, tag, previous)
    draft = dict(tag_name=tag, name=tag, target_commitish=head, body=body,
                 prerelease=False, draft=True)
    check_main(head)
    if not current:
        current = api("releases", method="POST", data=draft)
    path = release_path(current)
    check_metadata(current, draft, path)
    for name in check_assets(path, assets, partial=True):
        check_metadata(api(path), draft, path)
        api(path + "/assets", method="POST", upload=Path("dist") / name)

    baseline, pending = history(tag, head)
    if baseline != previous or not pending:
        raise ValueError("Publication history changed during upload. Inspect the draft.")
    check_metadata(pending, draft, path)
    check_assets(path, assets)
    check_main(head)
    # GitHub creates the missing tag from target_commitish on publication
    result = api(path, method="PATCH", data={"draft": False, "make_latest": "true"})
    public = {**draft, "draft": False}
    check_metadata(result, public, path)
    latest, published = history(tag, head)
    if latest != (tag, head) or not published:
        raise ValueError(f"Cannot confirm {tag} at the tested revision")
    check_metadata(published, public, path)
    check_assets(path, assets)


def main():
    head = os.getenv("GITHUB_SHA", "")
    if sys.argv[1:] == ["verify"]:
        print("manifest=" + json.dumps(verified_build(Path.cwd(), head), separators=(",", ":")))
        return
    if sys.argv[1:] != ["publish"]:
        sys.exit("Use verify for local checks. Publication requires a push to main.")
    check_push(head)
    manifest = verified_build(Path.cwd(), head, os.environ["VERIFIED_MANIFEST"])
    publish(manifest)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, BadZipFile,
            subprocess.CalledProcessError) as error:
        sys.exit(f"Publication stopped: {error}. Check the tag and any draft before retrying.")

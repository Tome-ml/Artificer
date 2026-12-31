"""Publish the verified distribution from the main branch workflow."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from version import precedence


def artifacts(root, expected):
    manifest = json.loads((root / "plugin.json").read_bytes())
    version = manifest["version"]
    if not precedence(version)[3] or "+" in version:
        raise ValueError("Expected a final major.minor.patch release")
    archive = root / "dist" / f"artificer-{version}.zip"
    checksum = archive.with_suffix(".zip.sha256")
    if set(archive.parent.iterdir()) != {archive, checksum}:
        raise ValueError(f"Expected only {archive.name} and {checksum.name} in dist")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != expected or checksum.read_bytes() != f"{digest}  {archive.name}\n".encode():
        raise ValueError("Distribution differs from the validated checksum. Rerun validation.")
    with ZipFile(archive) as package:
        if json.loads(package.read("plugin.json")) != manifest:
            raise ValueError("Packaged manifest differs from the validated revision")
    return f"v{version}", archive, checksum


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


if __name__ == "__main__":
    if (os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("GITHUB_EVENT_NAME") != "push"
            or os.getenv("GITHUB_REF") != "refs/heads/main"):
        sys.exit("Publication requires a push to main")
    try:
        files = artifacts(Path.cwd(), os.environ["VERIFIED_SHA256"])
        publish(*files, os.environ["GITHUB_SHA"])
    except (OSError, ValueError, KeyError, BadZipFile, subprocess.CalledProcessError) as error:
        sys.exit(f"Publication stopped: {error}. Check the tag and any draft before retrying.")

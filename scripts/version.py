"""Calculate a SemVer target from reviewed changes since a confirmed publication."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "plugin.json"
NUMBER = r"(?:0|[1-9][0-9]*)"
IDENTIFIERS = r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*"
VERSION = re.compile(
    rf"({NUMBER})\.({NUMBER})\.({NUMBER})(?:-({IDENTIFIERS}))?(?:\+{IDENTIFIERS})?"
)
IMPACTS = {
    "editorial": 0, "internal": 0,
    "fix": 1, "packaged-fix": 1, "skill-fix": 1,
    "feature": 2, "skill-feature": 2,
    "breaking": 3,
}


def precedence(value):
    match = VERSION.fullmatch(value)
    if not match:
        raise ValueError(f"Invalid semantic version {value!r}")
    prerelease = match[4]
    fields = []
    if prerelease:
        for part in prerelease.split("."):
            if part.isdigit():
                if part != "0" and part.startswith("0"):
                    raise ValueError(f"Invalid numeric prerelease field {part!r}")
                fields.append((0, int(part)))
            else:
                fields.append((1, part))
    return (int(match[1]), int(match[2]), int(match[3]), not prerelease, tuple(fields))


def recommend(published, impacts):
    major, minor, patch, final, _ = precedence(published)
    if not final:
        raise ValueError("Use the last final release and assess prerelease promotion separately")
    rank = max(IMPACTS[impact] for impact in impacts)
    if rank == 3 and major:
        return "major", f"{major + 1}.0.0"
    if rank >= 2:
        return "minor", f"{major}.{minor + 1}.0"
    if rank == 1:
        return "patch", f"{major}.{minor}.{patch + 1}"
    return "no release", published


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_version(path):
    source = path.read_text(encoding="utf-8")
    if path.name in {"package.json", "plugin.json"}:
        data = json.loads(source, object_pairs_hook=unique_object)
        value = data.get("version") if isinstance(data, dict) else None
    elif path.name in {"pyproject.toml", "Cargo.toml"}:
        if sys.version_info < (3, 11):
            raise ValueError("Use Python 3.11+ to read TOML")
        import tomllib

        section = "project" if path.name == "pyproject.toml" else "package"
        data = tomllib.loads(source).get(section)
        value = data.get("version") if isinstance(data, dict) else None
    elif path.name == "CMakeLists.txt":
        matches = re.findall(r'^\s*project\s*\(\s*\S+\s+VERSION\s+"?([0-9.]+)"?(?=\s|\))',
                             source, re.IGNORECASE | re.MULTILINE)
        value = matches[0] if len(matches) == 1 else None
    else:
        raise ValueError(f"Select a supported product manifest instead of {path}")
    if not isinstance(value, str):
        raise ValueError(f"{path}: trace the missing, inherited or dynamic version to its source")
    precedence(value)
    return value


def synchronize(path, current, target):
    if path.absolute() != MANIFEST or path.is_symlink():
        raise ValueError("Only this Artificer checkout's plugin.json can be synchronized")
    original = path.read_bytes()
    if json.loads(original).get("name") != "artificer":
        raise ValueError("Expected the Artificer manifest")
    if current == target:
        return
    pattern = rb'(?m)^  "version": "' + re.escape(current.encode()) + b'"'
    updated, count = re.subn(pattern, b'  "version": "' + target.encode() + b'"', original)
    if count != 1 or json.loads(updated) != {**json.loads(original), "version": target}:
        raise ValueError("Inspect the version field before editing plugin.json")
    path.write_bytes(updated)


def assess(path, published, impacts, *, sync=False, check=False):
    current = read_version(path)
    change, target = recommend(published, impacts)
    _, _, _, final, _ = precedence(current)
    if not final:
        raise ValueError(f"Review prerelease promotion for {current} before preparing {target}")
    if current not in {published, target}:
        if not precedence(published) < precedence(current) < precedence(target):
            raise ValueError(f"Reconcile {path.name} ({current}) with the supplied baseline "
                             f"{published} and target {target}. Check earlier unpublished work "
                             "and the purpose of the prepared version before editing")
        print("The aggregate change supersedes a prepared version. Check its draft status.")
    print(f"Supplied baseline {published}, {current} in {path.name}. "
          f"{', '.join(impacts)} -> {change} ({target})")
    if "breaking" in impacts:
        print("Review migration and obtain compatibility approval before release.")
    if change != "no release" and (path.parent / ".git").exists():
        tags = subprocess.check_output(["git", "tag", "--list", target, f"v{target}"],
                                       cwd=path.parent)
        if tags:
            raise ValueError(f"Inspect the existing local tag for {target} before proceeding")
    if current == target and current != published:
        print(f"Keep the prepared version {current}. It already covers the aggregate change.")
    if sync:
        synchronize(path, current, target)
    elif check and current != target:
        raise ValueError(f"Expected {target} in {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--published", required=True, help="Confirmed final release on this line")
    parser.add_argument("impacts", nargs="+", choices=IMPACTS)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--sync", action="store_true", help="Update Artificer's plugin.json")
    action.add_argument("--check", action="store_true", help="Require the recommended version")
    args = parser.parse_args()
    try:
        assess(args.manifest, args.published, args.impacts, sync=args.sync, check=args.check)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"Version assessment blocked: {error}\n")


if __name__ == "__main__":
    main()

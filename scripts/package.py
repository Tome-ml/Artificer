"""Build a reproducible Artificer ZIP and write its SHA-256 checksum."""

import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from validate import ROOT, package_inputs, read_json, validate


def package_files(root):
    count, digest = validate(root)
    manifest = read_json(root / "plugin.json")
    guide = f"""# Artificer {manifest['version']}

Tome.ml's Artificer includes {count} skills for software engineering and experimental research.
Each skill works on its own. Keep application code and data in the project that uses them.

If your client offers the Artificer plugin, install it there. For standalone use in Codex,
copy a `skills/<name>` folder to your project's `.agents/skills/` or to
`$HOME/.agents/skills/` for all local projects. Check for existing copies first.
For development, link `$HOME/.agents/skills/artificer` to the checkout's `skills`
directory if your client discovers nested skills. Edits take effect through the link.
The source checkout includes additional standards checks.

Codex can select a skill automatically. To request one explicitly in the CLI, use
`/skills` or name it with `$<name>`.

Installation grants no Git permissions. You can authorize incremental local commits
and warranted version preparation in trusted instructions. Publication requires
separate permission.

`$engineering Fix read_records dropping the last record when a file lacks a trailing newline.`

Expect a fix with a regression case and a record of which checks ran. Test installation
and behavior in the target assistant separately from file validation.

If Codex can't find the skill, check the installed folder for `SKILL.md`.
Make sure the skill is enabled and its name is unique, then restart Codex.

## Check a commit

With Python 3.10 or later, run
`python scripts/commits.py subject "Reject duplicate feedback in restored snapshots"`.
Use `commit HEAD` in a Git checkout to check an existing commit. Run `--help` for modes.
The limit is 72 Unicode code points. Review the actual diff for meaning and scope.

For an optional local hook, run the script by absolute path from the target checkout
with `install`. Keep the script and Python in place. Use the same command with `remove`
before relocating or replacing the installation. Existing hooks and custom hook paths
require manual integration. Installing skills alone enables no enforcement.

Package-source SHA-256: {digest}
This digest covers `plugin.json`, `LICENSE`, `assets/icon.png`, `scripts/commits.py` and the skills.
It excludes the generated guide and build tools.

## Skills

"""
    files = {path.relative_to(root).as_posix(): path.read_bytes() for path in package_inputs(root)}
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        guide += f"- [{path.parent.name}]({path.relative_to(root).as_posix()})\n"
    files["README.md"] = (guide + "\n[MIT license](LICENSE)\n").encode("utf-8")
    return files


def package_bytes(root):
    files = package_files(root)
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_STORED) as archive:
        for name, content in sorted(files.items()):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist",
                        help="Write the ZIP and checksum here (default: dist in the source tree).")
    args = parser.parse_args()
    try:
        content = package_bytes(ROOT)
        manifest = read_json(ROOT / "plugin.json")
        args.output.mkdir(parents=True, exist_ok=True)
        path = args.output / f"{manifest['name']}-{manifest['version']}.zip"
        path.write_bytes(content)
        digest = hashlib.sha256(content).hexdigest()
        checksum = path.with_suffix(".zip.sha256")
        checksum.write_text(f"{digest}  {path.name}\n", encoding="utf-8", newline="\n")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Packaging failed: {error}\n")
    print(f"Built {path}\nZIP SHA-256: {digest}")


if __name__ == "__main__":
    main()

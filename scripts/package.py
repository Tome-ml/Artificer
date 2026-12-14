"""Build a reproducible, allowlisted Artificer ZIP and checksum."""

import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from validate import ROOT, package_inputs, read_json, validate


def package_bytes(root):
    count, digest = validate(root)
    manifest = read_json(root / "plugin.json")
    guide = f"""# Artificer {manifest['version']}

{count} skills for software engineering and experimental research from Tome.ml.

In ChatGPT, select the installed plugin with `@`.
For Codex, check for an existing skill folder, then copy the `skills/<name>` folder
you need into your project's `.agents/skills/`. Invoke it with `$<name>` or `/skills`.
Expected path: `.agents/skills/<name>/SKILL.md`. If the skill is missing, check its
folder path and whether it is disabled or shares a name with another skill, then restart.

Example: `$engineering Fix read_records dropping its final record without a trailing newline.`
Expect a focused fix and a regression check, with a record of which checks ran.

Each folder works on its own. Keep application code and data in the consuming project.
File validation does not measure assistant effectiveness; test installation and behavior
in the target assistant separately.

Package-source SHA-256: {digest}
This hash covers `plugin.json`, `LICENSE`, `assets/icon.png`, and skill files.
The generated guide and build tools are not included in that hash.

## Skills

"""
    files = {path.relative_to(root).as_posix(): path.read_bytes() for path in package_inputs(root)}
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        guide += f"- [{path.parent.name}]({path.relative_to(root).as_posix()})\n"
    files["README.md"] = (guide + "\nMIT license: see LICENSE.\n").encode("utf-8")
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
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        content = package_bytes(ROOT)
        manifest = read_json(ROOT / "plugin.json")
        args.output.mkdir(parents=True, exist_ok=True)
        path = args.output / f"{manifest['name']}-{manifest['version']}.zip"
        path.write_bytes(content)
        digest = hashlib.sha256(content).hexdigest()
        path.with_suffix(".zip.sha256").write_text(f"{digest}  {path.name}\n", encoding="utf-8", newline="\n")
    except (ValueError, OSError) as error:
        parser.exit(1, f"Packaging failed: {error}\n")
    print(f"Built {path}\nZIP SHA-256: {digest}")


if __name__ == "__main__":
    main()

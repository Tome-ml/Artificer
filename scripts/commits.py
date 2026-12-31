"""Check commit messages without changing the index or working files."""

import argparse
import re
import shlex
import stat
import subprocess
import sys
from pathlib import Path

LIMIT = 72
PREFIX = re.compile(
    r"(?:feat|fix|build|chore|ci|docs?|perf|refactor|revert|style|tests?|release)"
    r"(?:\([^()\n]+\))?!?:", re.IGNORECASE
)
DECORATION = re.compile(
    r"[\x00-\x1f\x7f\u200b-\u200f\u2028-\u202e\u2066-\u2069\ufeff"
    r"\u2300-\u23ff\u2500-\u27bf\u2b00-\u2bff\u3030\u3297\u3299\ufe0f"
    r"\U0001f000-\U0001faff]|^[-*•>]+\s"
)
TRAILER = re.compile(r"[\w-]+:[ \t]+\S.*")
GENERATED = re.compile(r'(?:Merge (?:branch|pull request|remote-tracking branch|tag) |'
                       r'Revert ".+"$|(?:fixup|squash|amend)! \S)')


def violations(subject):
    if not subject.strip():
        yield "provide a subject"
        return
    if len(subject) > LIMIT:
        yield f"rewrite the subject within {LIMIT} characters"
    if subject.strip() != subject:
        yield "remove surrounding whitespace"
    if subject.endswith((".", "!", "?", ":", ";", ",", "…", "。", "！", "？")):
        yield "omit terminal punctuation"
    if PREFIX.match(subject):
        yield "omit the Conventional Commit prefix"
    if DECORATION.search(subject):
        yield "remove control characters, emoji or decoration"
    if re.fullmatch(r"#\d+", subject):
        yield "describe the change instead of giving only an issue number"


def check(message, label, *, proposed=False, template=False):
    lines = message.replace("\r\n", "\n").split("\n")
    subject = lines[0]
    errors = list(violations(subject))
    if proposed and (any(lines[1:]) or len(lines) > 2):
        errors.append("submit one subject line")
    if not proposed and not GENERATED.match(subject):
        for line in lines[1:]:
            if not line.strip() or template and line.startswith("#"):
                continue
            if not TRAILER.fullmatch(line):
                errors.append("use one subject line plus any required trailers")
                break
    for error in errors:
        print(f"{label}: {error} ({len(subject)} characters): {subject!r}", file=sys.stderr)
    return not errors


def git(*args):
    result = subprocess.run(["git", "--no-replace-objects", *args], capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "Git command failed")
    return result.stdout.decode("utf-8")


def resolve(revision):
    return git("rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}").strip()


def history(head, base=None):
    tip = resolve(head)
    if base is None:
        return [tip]
    start = resolve(base)
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise ValueError("Fetch full history before checking a range")
    return git("rev-list", "--reverse", f"{start}..{tip}").splitlines()


def hook(install):
    if git("rev-parse", "--is-inside-work-tree").strip() != "true":
        raise ValueError("Run from inside the target Git working tree")
    config = subprocess.run(["git", "config", "--get", "core.hooksPath"], capture_output=True)
    if config.returncode != 1:
        raise ValueError("Inspect core.hooksPath. Add the file check to the existing hook manually.")
    directory = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").rstrip("\n"))
    hooks = directory / "hooks"
    path = hooks / "commit-msg"
    if install:
        hooks.mkdir(exist_ok=True)
    if hooks.is_symlink() or (getattr(hooks.lstat(), "st_file_attributes", 0)
                              & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError(f"Inspect linked hooks directory {hooks}. No changes made.")

    python = shlex.quote(Path(sys.executable).as_posix())
    script = shlex.quote(Path(__file__).resolve().as_posix())
    content = (f'#!/bin/sh\nexec {python} -I {script} file "$1"\n').encode()
    if path.is_symlink() or path.exists():
        if path.is_symlink() or not path.is_file() or path.read_bytes() != content:
            raise ValueError(f"Preserved {path}. Inspect it and compose checks manually.")
        if install:
            if not path.stat().st_mode & stat.S_IXUSR and sys.platform != "win32":
                raise ValueError(f"Restore execute permission on {path}")
            print(f"Already installed at {path}")
        else:
            path.unlink()
            print(f"Removed {path}")
        return
    if not install:
        raise ValueError(f"No hook at {path}")
    stream = path.open("xb")
    try:
        with stream:
            stream.write(content)
        path.chmod(0o755)
    except OSError:
        path.unlink()
        raise
    print(f"Installed {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("subject").add_argument("text")
    modes.add_parser("file").add_argument("path", type=Path)
    modes.add_parser("commit").add_argument("head")
    span = modes.add_parser("range", help="Check commits reachable from HEAD excluding BASE")
    span.add_argument("base")
    span.add_argument("head")
    modes.add_parser("install", help="Install a repository-local commit-msg hook")
    modes.add_parser("remove", help="Remove the matching hook from this repository")
    args = parser.parse_args()
    try:
        if args.mode in {"install", "remove"}:
            hook(args.mode == "install")
            return 0
        if args.mode == "subject":
            return int(not check(args.text, "subject", proposed=True))
        if args.mode == "file":
            return int(not check(args.path.read_bytes().decode(), args.path, template=True))
        commits = history(args.head, getattr(args, "base", None))
        valid = True
        for sha in commits:
            message = git("show", "-s", "--format=%B", "--encoding=UTF-8", sha)
            if not check(message, sha[:12]):
                valid = False
        print(f"Checked {len(commits)} commit(s). Review accuracy and scope against the diff.")
        return int(not valid)
    except (OSError, ValueError) as error:
        parser.exit(2, f"Commit check blocked: {error}\n")


if __name__ == "__main__":
    sys.exit(main())

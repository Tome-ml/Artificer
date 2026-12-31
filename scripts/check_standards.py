"""Check project hygiene and prose. External tools run only when explicitly requested."""

import ast
import fnmatch
import io
import re
import shutil
import subprocess
import sys
import tokenize
from pathlib import Path

from check_prose import prose
from checks import Finding, command, documents, run
from validate import invalid_links

CPP = {".c", ".h", ".hpp", ".cc", ".cpp"}
TOOLS = {
    "ruff": ({".py", ".pyi"}, ("ruff.toml", ".ruff.toml"), ("check", "--no-cache", "--no-fix")),
    "clang-format": (CPP, (".clang-format", "_clang-format"), ("--dry-run", "--Werror")),
    "clang-tidy": (CPP, (".clang-tidy",), None),
    "biome": ({".js", ".jsx", ".ts", ".tsx", ".json", ".jsonc"}, ("biome.json", "biome.jsonc"),
              ("check",)),
    "stylua": ({".lua"}, (".stylua.toml", "stylua.toml"), ("--check",)),
    "rustfmt": ({".rs"}, ("rustfmt.toml", ".rustfmt.toml"),
                ("--check", "--config", "skip_children=true")),
    "clippy": ({".rs"}, ("clippy.toml", ".clippy.toml", "Cargo.toml"), None),
    "psscriptanalyzer": ({".ps1"}, ("PSScriptAnalyzerSettings.psd1",), None),
    "markdownlint": ({".md"}, (".markdownlint.json", ".markdownlint.yaml",
                               ".markdownlint.yml"), ()),
}


def editor_sections(name, content, findings):
    sections = []
    settings = {}
    preamble = settings
    for number, line in enumerate(content.splitlines(), 1):
        line = line.strip()
        if not line or line[0] in "#;":
            continue
        if line.startswith("[") and line.endswith("]"):
            pattern = line[1:-1]
            settings = {}
            sections.append((pattern, settings))
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip().lower(), value.strip().lower()
        if not sep or not key or not value or key in settings:
            findings.append(Finding(name, number, 1, "CONFIG001", "error",
                                    "Fix invalid or duplicate EditorConfig property"))
        settings[key] = value
    return preamble.get("root") == "true", sections


def applies(pattern, path):
    group = re.search(r"\{([^{}]+)\}", pattern)
    if group:
        return any(applies(pattern[:group.start()] + choice + pattern[group.end():], path)
                   for choice in group[1].split(","))
    if "/" not in pattern:
        return fnmatch.fnmatchcase(path.name, pattern)
    parts = pattern.lstrip("/").split("/")
    if "**" in parts:
        prefix, _, suffix = pattern.partition("**/")
        if suffix:
            return any(applies(prefix + "*/" * i + suffix, path) for i in range(len(path.parts)))
    return len(parts) == len(path.parts) and all(
        fnmatch.fnmatchcase(value, glob) for value, glob in zip(path.parts, parts)
    )


def settings_for(path, editors):
    settings = {}
    for parent in reversed(path.parents):
        root, sections = editors.get(parent, (False, ()))
        if root:
            settings.clear()
        for pattern, values in sections:
            if applies(pattern, path.relative_to(parent)):
                settings.update(values)
    return {k: v for k, v in settings.items() if v != "unset"}


def hygiene(name, content, settings):
    path = Path(name)
    suffix = path.suffix.lower()
    markdown = suffix in {".md", ".markdown"}
    charset = settings.get("charset")
    if charset == "utf-8" and content.startswith("\ufeff"):
        yield Finding(name, 1, 1, "TEXT001", "error", "Remove the UTF-8 byte order mark")
    if charset == "utf-8-bom" and content and not content.startswith("\ufeff"):
        yield Finding(name, 1, 1, "TEXT001", "error", "Expected a UTF-8 byte order mark")
    if content and not content.endswith(("\n", "\r")) and settings.get(
            "insert_final_newline") != "false":
        yield Finding(name, len(content.splitlines()), 1, "TEXT002", "error",
                      "Add a final newline")
    ending = {"crlf": "\r\n", "lf": "\n", "cr": "\r"}.get(settings.get("end_of_line"))
    trim = settings.get("trim_trailing_whitespace", "false" if markdown else "true")
    two_spaces = suffix in {".yml", ".yaml", ".cmake"} or path.name == "CMakeLists.txt"
    code = two_spaces or suffix in CPP | {".py", ".pyi"}
    style = settings.get("indent_style", "space" if code else "")
    size = settings.get("indent_size", "2" if two_spaces else "4")
    limit = settings.get("max_line_length", "100")
    for number, line in enumerate(content.splitlines(keepends=True), 1):
        text = line.rstrip("\r\n")
        if ending and text != line and line[len(text):] != ending:
            yield Finding(name, number, len(text) + 1, "TEXT003", "error",
                          f"Use {settings['end_of_line'].upper()} line endings")
        if trim == "true" and text != text.rstrip(" \t") and not (markdown and text.endswith("  ")):
            yield Finding(name, number, len(text.rstrip(" \t")) + 1, "TEXT004", "error",
                          "Remove trailing whitespace")
        if style == "space" and text.lstrip(" ").startswith("\t") and not markdown:
            yield Finding(name, number, 1, "STYLE001", "review", "Check tab indentation")
        if code and limit.isdecimal() and len(text) > int(limit) and "http" not in text:
            yield Finding(name, number, int(limit) + 1, "STYLE004", "review",
                          f"Check the {limit}-column target")
        if code and suffix not in {".py", ".pyi"} and style == "space" and size.isdecimal():
            indent = len(text) - len(text.lstrip(" "))
            if 0 < indent < int(size) and text.strip() and not text.strip().startswith("*"):
                yield Finding(name, number, 1, "STYLE002", "review",
                              f"Check {size}-space block indentation")
    if suffix in {".py", ".pyi"}:
        try:
            tree = ast.parse(content.lstrip("\ufeff"))
        except SyntaxError:
            return  # Prose extraction reports the parse failure
        if style == "space" and size.isdecimal():
            levels = [0]
            for token in tokenize.generate_tokens(io.StringIO(content).readline):
                if token.type == tokenize.INDENT:
                    width = len(token.string.expandtabs())
                    if width - levels[-1] != int(size):
                        yield Finding(name, token.start[0], 1, "STYLE002", "review",
                                      f"Check {size}-space block indentation")
                    levels.append(width)
                elif token.type == tokenize.DEDENT:
                    levels.pop()
        for node in tree.body:
            if (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and re.search(r"^_[a-z].*[A-Z]", node.name) and not node.decorator_list):
                yield Finding(name, node.lineno, node.col_offset + 1, "STYLE003", "review",
                              "Check snake_case for this private Python function", node.name)


def external(tool, root, names, required):
    suffixes, _, options = TOOLS[tool]
    targets = [name for name in names if Path(name).suffix.lower() in suffixes]
    if not targets:
        return "inapplicable"
    if options is None:
        return "unsupported"
    executable = shutil.which(tool)
    if not executable:
        return "missing required" if required else "missing optional"
    if Path(executable).resolve().is_relative_to(root):
        return "unsupported"
    if tool == "markdownlint" and any(root.glob(".markdownlint*.*js")):
        return "unsupported"
    commands = [options]
    if tool == "ruff":
        commands.append(("format", "--check", "--no-cache"))
    failed = False
    for flags in commands:
        for start in range(0, len(targets), 50):
            batch = [f"./{name}" for name in targets[start:start + 50]]
            try:
                result = subprocess.run([executable, *flags, *batch], cwd=root,
                                        capture_output=True, timeout=60, check=False)
            except (OSError, subprocess.SubprocessError):
                return "execution failure"
            if result.returncode == 1:
                diagnostic = (result.stderr or b"").lower()
                if any(marker in diagnostic for marker in (
                        b"unknown option", b"unknown argument", b"unrecognized option",
                        b"error reading", b"invalid configuration", b"failed to load")):
                    return "execution failure"
                failed = True
            elif result.returncode:
                return "execution failure"
    return "violations" if failed else "passed"


def check(target, findings, tools, args):
    root = target if target.is_dir() else target.parent
    sources = dict(documents(target, findings, hygiene=True))
    editors = {Path(name).parent: editor_sections(name, data, findings)
               for name, data in sources.items() if Path(name).name == ".editorconfig"}
    for name, data in sources.items():
        path = Path(name)
        findings.extend(hygiene(name, data, settings_for(path, editors)))
        findings.extend(prose(name, data))
        if path.suffix.lower() in {".md", ".markdown"}:
            for line, link in invalid_links(root / name, root, directories=True):
                findings.append(Finding(name, line, 1, "LINK001", "error",
                                        "Check the local target and its spelling", link))
    for tool, (suffixes, configs, _) in TOOLS.items():
        if tool in args.tool or tool in args.require:
            status = external(tool, root, sorted(sources), tool in args.require)
            tools[tool] = status
            if status == "violations":
                findings.append(Finding(".", 1, 1, "TOOL001", "error",
                                        f"Run {tool} in check mode for details"))
            elif status in {"execution failure", "missing required"} or (
                    status == "unsupported" and tool in args.require):
                findings.append(Finding(".", 1, 1, "TOOL002", "blocked", f"{tool}: {status}"))
        elif any(Path(name).suffix in suffixes for name in sources) and (
                any(config in sources for config in configs)
                or (tool == "ruff" and "[tool.ruff" in sources.get("pyproject.toml", ""))):
            tools[tool] = "configured, not run"
    return len(sources)


if __name__ == "__main__":
    parser = command(__doc__)
    parser.add_argument("--tool", choices=TOOLS, action="append", default=[],
                        help="Run a trusted, installed tool if available")
    parser.add_argument("--require", choices=TOOLS, action="append", default=[],
                        help="Block on an unavailable applicable tool")
    sys.exit(run(parser.parse_args(), check))

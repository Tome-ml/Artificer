"""Find likely editorial defects in documentation and selected source text."""

import ast
import io
import json
import re
import sys
import tokenize
from pathlib import Path

from checks import Finding, command, documents, run
from markdown_it import MarkdownIt

MARKDOWN = MarkdownIt("commonmark").enable("table")
WORD = r"[a-zA-Z]+(?:-[a-zA-Z]+)?"
TRIPLE = re.compile(
    rf"\b({WORD}),\s+({WORD}),?\s+(?:and|or)\s+({WORD})\b"
)
ACTION = r"(?:reduce|improve|increase|simplify|build|design|test|deploy|create|maintain)"
REPEATED = re.compile(
    r"\b(to|we|it|they|you|this|our)\s+[^.,!?;]{1,50},\s+\1\s+[^.,!?;]{1,50},?"
    r"\s+(?:and\s+)?\1\s+\w+|"
    r"\b(it|we|they|you|this|our|the \w+)\s+[^.!?]{1,50}[.!?]\s+\2\s+[^.!?]{1,50}"
    r"[.!?]\s+\2\s+[^.!?]{1,50}[.!?]|"
    rf"\b{ACTION}\s+{WORD}[,.]\s+{ACTION}\s+{WORD}[,.]?\s+(?:and\s+)?{ACTION}\s+{WORD}\b",
    re.IGNORECASE
)
RHETORICAL = {
    "fast", "reliable", "scalable", "simple", "clean", "efficient", "robust", "flexible",
    "intuitive", "powerful", "clear", "clarity", "consistency", "readability", "quality",
    "simplicity", "performance", "reliability", "maintainability", "design", "implement",
    "maintain", "build", "test", "deploy", "develop", "learn", "adapt", "evolve", "improve",
    "reduce",
}
PHRASES = [
    ("PROSE002", "error", "State the claim directly", re.compile(
        r"\b(?:it['’]s|it is|this is) not (?:just |about )?[^.!?\n]{1,90}"
        r"(?:[.,]\s+(?:it['’]s|it is|this is)|\s+but (?:also|rather))\b", re.IGNORECASE)),
    ("PROSE003", "error", "Replace the stock phrase with a specific fact", re.compile(
        r"\b(?:let['’]s dive in(?:to)?|in today['’]s (?:rapidly |ever[- ])?evolving "
        r"(?:world|landscape)|a game[- ]changer|seamlessly integrates|"
        r"at its core,|here['’]s the thing\b|a robust and comprehensive solution)", re.IGNORECASE)),
    ("PROSE004", "review", "Check the emphasis or redundant introduction", re.compile(
        r"\w\s*—\s*\w|\b(?:it is important to note that|in conclusion,|to sum up,|more than just "
        r"|powerful and flexible|next-generation|cutting-edge|robust and scalable|"
        r"designed to empower|unlock the potential|revolutionize|comprehensive solution)\b",
        re.IGNORECASE)),
]
LITERAL = re.compile(
    r'(\x60+).*?\1|https?://\S+|!?\[([^\]\n]*)\]\([^\n)]*\)|<[^>\n]+>|'
    r'"[^"\n]*"|“[^”]*”|‘[^’]*’|(?<!\w)\'[^\'\n]+\'(?!\w)|'
    r'\$[^$\n]+\$|(?<!\S)\S*[\\/]\S*|\b\w*[_\d]\w*\b'
)
COMMENTS = {
    "//": {".cpp", ".cc", ".c", ".cs", ".h", ".hpp", ".ts", ".tsx", ".js", ".jsx", ".rs"},
    "--": {".lua", ".sql"},
    "#": {".ps1", ".sh", ".gd", ".cmake", ".yaml", ".yml", ".toml"},
}
METADATA = re.compile(
    r'"(?:description|shortDescription|longDescription)"\s*:\s*("(?:\\.|[^"\\])*")'
)


def markdown(content):
    lines = content.splitlines(keepends=True)
    for block in MARKDOWN.parse(content):
        if block.type != "inline" or not block.map:
            continue
        start, end = block.map
        if lines[start].lstrip().startswith((">", "$ ", "PS> ", "    ")):
            continue
        yield start + 1, 1, "".join(lines[start:end])


def python_text(content):
    tree = ast.parse(content)
    lines = content.splitlines()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if ast.get_docstring(node, clean=False) is None:
                continue
            value = node.body[0].value
        elif isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.args:
            value = node.exc.args[0]
            if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
                continue
        else:
            continue
        line = lines[value.lineno - 1]
        start = len(line.encode()[:value.col_offset].decode())
        quote = re.match(r"""[uUrR]*('''|\"\"\"|'|\")""", line[start:])
        if quote:
            yield value.lineno, start + quote.end() + 1, value.value
    for token in tokenize.generate_tokens(io.StringIO(content).readline):
        if token.type == tokenize.COMMENT:
            yield token.start[0], token.start[1] + 2, token.string[1:]


def passages(path, content):
    ext = path.suffix.lower()
    if path.name == "SKILL.md" and content.startswith("---\n"):
        lines = content.splitlines(keepends=True)
        if len(lines) >= 4 and lines[2].startswith("description: "):
            description = json.loads(lines[2][13:])
            if not isinstance(description, str):
                raise ValueError("Expected a quoted skill description")
            yield 3, 15, description
            content = "\n" * 4 + "".join(lines[4:])
    if ext in {".md", ".markdown"} or path.name.lower() == "readme":
        yield from markdown(content)
    elif ext in {".py", ".pyi"}:
        yield from python_text(content)
    elif path.name == "plugin.json":
        json.loads(content)
        for match in METADATA.finditer(content):
            start = match.start(1) + 1
            yield content.count("\n", 0, start) + 1, start - content.rfind("\n", 0, start), (
                json.loads(match[1]))
    else:
        for marker, suffixes in COMMENTS.items():
            if ext in suffixes or (marker == "#" and path.name == "CMakeLists.txt"):
                for number, line in enumerate(content.splitlines(), 1):
                    if line.lstrip().startswith(marker):
                        start = line.index(marker) + len(marker)
                        yield number, start + 1, line[start:]


def mask(match):
    if match[2]:
        label = " " * (match.start(2) - match.start()) + match[2]
        return label.ljust(len(match[0]))
    return re.sub(r"[^\n]", " ", match[0])


def issues(text):
    text = LITERAL.sub(mask, text)
    for match in TRIPLE.finditer(text):
        words = match.groups()
        if any(word.isupper() or any(c.isupper() for c in word[1:]) for word in words):
            continue
        stems = [word.lower().removesuffix("s") for word in words]
        strong = all(word in RHETORICAL for word in stems)
        if not strong and text[:match.start()].rstrip().endswith(","):
            continue  # The match can be the tail of a longer enumeration
        yield match, "PROSE001", "error" if strong else "review", "Possible rhetorical triad"
    for match in REPEATED.finditer(text):
        yield match, "PROSE001", "review", "Check repeated parallel phrasing"
    for rule, severity, message, pattern in PHRASES:
        for match in pattern.finditer(text):
            yield match, rule, severity, message


def prose(name, content):
    path = Path(name)
    content = content.replace("\r\n", "\n").lstrip("\ufeff")
    try:
        for number, column, text in passages(path, content):
            if text.strip().startswith(("SPDX-", "Copyright ", "Licensed under")):
                continue
            for match, rule, severity, message in issues(text):
                start = match.start()
                offset = text.count("\n", 0, start)
                col = start - text.rfind("\n", 0, start) if offset else column + start
                excerpt = " ".join(match[0].split())[:100]
                yield Finding(name, number + offset, col, rule, severity, message, excerpt)
    except (SyntaxError, tokenize.TokenError, ValueError) as error:
        yield Finding(name, getattr(error, "lineno", 1) or 1, 1, "PROSE005", "blocked",
                      "Cannot extract prose. Check syntax and the Python version.")


def check(target, findings, tools, args):
    count = 0
    extensions = {".md", ".markdown", ".py", ".pyi"}.union(*COMMENTS.values())
    for name, content in documents(target, findings):
        path = Path(name)
        if (path.suffix.lower() not in extensions and path.name.lower() != "readme"
                and path.name not in {"CMakeLists.txt", "plugin.json"}):
            continue
        findings.extend(prose(name, content))
        count += 1
    return count


if __name__ == "__main__":
    sys.exit(run(command(__doc__).parse_args(), check))

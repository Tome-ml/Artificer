"""Check Markdown references and the interfaces documented in Artificer's guides."""

import ast
import re
import shlex
from html.parser import HTMLParser
from pathlib import Path, PureWindowsPath
from urllib.parse import parse_qs, unquote, urlsplit

from markdown_it import MarkdownIt

MARKDOWN = MarkdownIt("commonmark").enable("table")
# Retain file URLs so validation can reject local machine paths
MARKDOWN.validateLink = lambda target: True


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and key in {"src", "href"}:
                self.links.append(value)
            if value and (key == "id" or tag == "a" and key == "name"):
                self.anchors.add(value)


def references(path):
    links = []
    html = References()
    headings = set()
    line = 1
    tokens = MARKDOWN.parse(path.read_text(encoding="utf-8"))
    for index, block in enumerate(tokens):
        if block.map:
            line = block.map[0] + 1
        if block.type == "heading_open":
            title = "".join(t.content for t in tokens[index + 1].children
                            if t.type in {"text", "code_inline"})
            slug = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            unique = slug
            offset = 0
            while unique in headings:
                offset += 1
                unique = f"{slug}-{offset}"
            headings.add(unique)
        for token in block.children or [block]:
            if token.type in {"html_block", "html_inline"}:
                html.feed(token.content)
                links.extend((line, link) for link in html.links)
                html.links.clear()
            target = token.attrGet("href") or token.attrGet("src")
            if target:
                links.append((line, target))
    return links, headings | html.anchors


def invalid_links(path, boundary, *, directories=False):
    boundary = boundary.resolve()
    links, anchors = references(path)
    known = {path.resolve(): anchors}
    for line, target in links:
        parts = urlsplit(target)
        if parts.scheme == "file" or len(parts.scheme) == 1:
            yield line, target
            continue
        if parts.scheme or parts.netloc:
            continue
        local = unquote(parts.path) or path.name
        if PureWindowsPath(local).anchor:
            yield line, target
            continue
        current = path.parent
        for component in Path(local).parts:
            if not current.is_dir() or (component != ".." and
                    component not in (entry.name for entry in current.iterdir())):
                break
            current = (current / component).resolve()
            if not current.is_relative_to(boundary):
                break
        else:
            if directories and current.is_dir() and not parts.fragment:
                continue
            if current.is_file():
                if not parts.fragment or current.suffix.lower() not in {".md", ".markdown"}:
                    continue
                if current not in known:
                    known[current] = references(current)[1]
                if unquote(parts.fragment) in known[current]:
                    continue
        yield line, target


def check_links(path, boundary):
    for line, target in invalid_links(path, boundary, directories=True):
        raise ValueError(f"{path}:{line}: invalid local link {target!r}. Use a relative path "
                         "with matching case and an existing heading.")


def check_command(root, line):
    if not line.startswith(("python scripts/", "python -I scripts/")):
        return
    script, *args = shlex.split(line.removeprefix("python ").removeprefix("-I "))
    path = root / script
    if (not re.fullmatch(r"scripts/[\w-]+\.py", script) or not path.is_file()
            or not path.resolve().is_relative_to(root)):
        raise ValueError(f"Unknown documented script {script}")
    # Inspect literal argparse declarations without importing or running documented programs
    options = {"--help"}
    commands = set()
    sources = [path]
    if script in {"scripts/check_prose.py", "scripts/check_standards.py"}:
        sources.append(root / "scripts/checks.py")
    for node in (n for source in sources for n in ast.walk(ast.parse(source.read_bytes()))):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if node.func.attr in {"add_argument", "add_parser"}:
            names = commands if node.func.attr == "add_parser" else options
            names.update(arg.value for arg in node.args if isinstance(arg, ast.Constant))
    if commands and args and args[0] not in commands | options:
        raise ValueError(f"Unknown documented command {args[0]} for {script}")
    for arg in args:
        if arg.startswith("--") and arg.split("=")[0] not in options:
            raise ValueError(f"Unknown documented option {arg} for {script}")


def check_badges(blocks, version):
    repo = "Tome-ml/Artificer"
    style = {"color": ["111111"], "style": ["flat-square"], "labelColor": ["555555"]}
    required = {
        "Latest release": (f"/github/v/release/{repo}", "releases/latest",
                           {**style, "label": ["version"]}),
        "CI": (f"/github/actions/workflow/status/{repo}/ci.yml", "actions/workflows/ci.yml",
               {**style, "label": ["CI"], "branch": ["main"]}),
    }
    seen = set()
    for block in blocks:
        if block.type != "inline":
            continue
        text = "".join(t.content for t in block.children if t.type in {"text", "code_inline"})
        current = re.match(r"(?i)^(?:current (?:artificer )?version|artificer version)"
                           r"\s*(?::|is)\s*v?(\d+\.\d+\.\d+(?:[-+][\w.-]+)?)", text)
        if current and current[1] != version:
            raise ValueError("README.md: current version disagrees with plugin.json")
        destination = None
        for token in block.children:
            if token.type == "link_open":
                destination = token.attrGet("href")
                workflow = f"https://github.com/{repo}/actions/workflows/"
                if destination.startswith(workflow) and destination != workflow + "ci.yml":
                    raise ValueError("README.md: stale workflow link")
            elif token.type == "link_close":
                destination = None
            elif token.type == "image":
                source = urlsplit(token.attrGet("src"))
                query = parse_qs(source.query, keep_blank_values=True)
                path = unquote(source.path)
                if (path.startswith(("/badge/", "/static/")) and (
                        re.match(r"(?i)/badge/(?:version|artificer(?:[ _]version)?)-v?\d", path)
                        or query.get("label") in (["version"], ["Artificer"])
                        or token.content.casefold() in {"version", "artificer version"})):
                    raise ValueError("README.md: use the dynamic Artificer release badge")
                for label, (endpoint, link, params) in required.items():
                    if token.content != label and path != endpoint:
                        continue
                    if (label in seen or source.scheme != "https"
                            or source.netloc != "img.shields.io" or source.path != endpoint
                            or source.fragment or query != params
                            or destination != f"https://github.com/{repo}/{link}"):
                        raise ValueError(f"README.md: check the {label} badge and its link")
                    seen.add(label)
    if seen != required.keys():
        raise ValueError(f"README.md: missing linked badges for {sorted(required.keys() - seen)}")


def check_guide(path, root, skills, version):
    content = path.read_text(encoding="utf-8")
    blocks = MARKDOWN.parse(content)
    for block in blocks:
        if block.type == "fence" and block.info in {"powershell", "sh", "bash", "text"}:
            for line in block.content.splitlines():
                if block.info == "text" and line.startswith("$"):
                    name = line.split()[0][1:]
                    if name not in skills:
                        raise ValueError(f"{path}: unknown skill {name}")
                if block.info != "text":
                    check_command(root, line)
        for token in block.children or ():
            if token.type == "code_inline":
                check_command(root, token.content)
    if path != root / "README.md":
        return
    check_badges(blocks, version)
    links = {target for _, target in references(path)[0]}
    workflow = root / ".github/workflows/ci.yml"
    if not workflow.is_file():
        raise ValueError("Missing ci.yml for the README badge")
    for name in skills:
        if f"skills/{name}/SKILL.md" not in links:
            raise ValueError(f"README.md: missing skill link for {name}")
    for example in re.findall(r"^Copy-Item -LiteralPath '([^']+)'", content, re.MULTILINE):
        if example.replace("\\", "/") not in {f"./skills/{name}" for name in skills}:
            raise ValueError(f"README.md: invalid skill installation path {example}")
    for destination in re.findall(r"^\$folder = Join-Path \$project '([^']+)'", content,
                                  re.MULTILINE):
        if destination.replace("\\", "/") != ".agents/skills":
            raise ValueError(f"README.md: invalid skill installation directory {destination}")

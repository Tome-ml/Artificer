import io
import json
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
import check_prose
import check_standards
from checks import run


class ProseChecks(unittest.TestCase):
    def issues(self, text, name="README.md"):
        return list(check_prose.prose(name, text))

    def test_triads(self):
        for phrase in ("Fast, reliable, and scalable.", "Simple, clean and efficient.",
                       "Design, implement, and maintain the application.",
                       "Improve clarity, consistency, and readability.",
                       "Characters learn, adapt, and evolve."):
            with self.subTest(phrase=phrase):
                issue, = self.issues(phrase)
                self.assertEqual((issue.rule, issue.severity), ("PROSE001", "review"))

    def test_context_changes_the_editorial_decision(self):
        for passage in ("The pipeline stages are build, test and deploy.",
                        "We read A. We read B. We read C.",
                        "It is not a copy. It is a borrowed view.",
                        "The driver seamlessly integrates with the editor."):
            with self.subTest(passage=passage):
                issue, = self.issues(passage)
                self.assertEqual(issue.severity, "review")
        self.assertFalse(self.issues("Record load, build, test and deploy."))
        self.assertFalse(self.issues("Check output, full scope, permissions and test timing."))
        issue, = self.issues("For data, use CSV. Fast, reliable and scalable.")
        self.assertEqual(issue.rule, "PROSE001")
        self.assertFalse(self.issues("Use `build`, `test` and `deploy`."))

    def test_parallel_and_ambiguous_language(self):
        for phrase in ("It learns. It adapts.\nIt evolves.",
                       "Reduce complexity, improve performance, and increase reliability.",
                       "To build the app, to fix the code, and to write the docs.",
                       "We ship updates, we fix defects, and we test updates.",
                       "The fields are width, height and depth."):
            self.assertIn("review", [i.severity for i in self.issues(phrase)])
        self.assertEqual(self.issues("It is not just an app. It is a revolution.")[0].rule,
                         "PROSE002")
        self.assertEqual(self.issues("Let's dive into the details.")[0].rule, "PROSE003")
        self.assertFalse(self.issues("The engine has a core library. Use a reliable queue."))
        self.assertFalse(self.issues("Record width, height, depth and weight."))
        self.assertFalse(self.issues("The result can be true or false."))

    def test_examples_links_and_source_positions(self):
        self.assertEqual(self.issues("A powerful and flexible library.")[0].severity, "review")
        self.assertFalse(self.issues("Use `next-generation` as the literal key."))
        content = (
            '“Fast, reliable, and scalable.”\n\n> Fast, reliable and scalable.\n\n'
            '~~~text\nFast, reliable and scalable.\n~~~\n\n'
            '\x60Fast, reliable and scalable.\x60\n\n'
            'Use CSV, JSON and XML. See https://example.org/read.\n\n'
            'Use [Fast, reliable and scalable](https://example.org).\n'
        )
        issue, = self.issues(content)
        self.assertEqual((issue.line, issue.column), (13, 6))
        self.assertFalse(self.issues("The limit is 1, 2 or 3. See $a, b, and c$."))

    def test_metadata_and_source(self):
        phrase = "Fast, reliable and scalable."
        code = f'def read():\n    """{phrase}"""\n    return "{phrase}"  # {phrase}\n'
        first, second = self.issues(code, "reader.py")
        self.assertEqual((first.line, first.column, second.line), (2, 8, 3))
        self.assertEqual(len(self.issues(f'// {phrase}\nconst s = "{phrase}";', "a.ts")), 1)
        skill = f'---\nname: demo\ndescription: "{phrase}"\n---\n\n{phrase}'
        self.assertEqual([i.line for i in self.issues(skill, "SKILL.md")], [3, 6])
        metadata = json.dumps({"name": phrase, "description": phrase})
        self.assertEqual(len(self.issues(metadata, "plugin.json")), 1)
        self.assertFalse(self.issues(metadata, "scenarios.json"))
        self.assertEqual(self.issues(skill.replace(f'"{phrase}"', "null"), "SKILL.md")[0].rule,
                         "PROSE005")
        self.assertEqual(self.issues("def example(", "a.py")[0].severity, "blocked")


class StandardsChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="project files ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
        return path

    def check(self, target=None, tools=(), require=(), module=check_standards):
        args = Namespace(target=target or self.root, json=True, tool=tools, require=require)
        output = io.StringIO()
        with redirect_stdout(output):
            code = run(args, module.check)
        return code, json.loads(output.getvalue())

    def test_editorconfig_and_preserved_whitespace(self):
        self.write(".editorconfig", "root=true\n[*]\nend_of_line=lf\n"
                   "[{*.yaml,*.yml}]\nindent_size=2\n"
                   "[mod/enabled.txt]\ninsert_final_newline=false\n")
        self.write("mod/enabled.txt", "enabled")
        self.write("README.md", "line  \nbreak\n")
        self.write("one file.yml", "key:\n  name: x\n")
        self.assertEqual(self.check()[0], 0)
        path = self.write("a.py", "x = 1  \r\ny = 2")
        before = path.read_bytes()
        code, report = self.check()
        self.assertEqual(code, 1)
        self.assertEqual({f["rule"] for f in report["findings"]}, {"TEXT002", "TEXT003", "TEXT004"})
        self.assertEqual(self.check()[1], report)
        self.assertEqual(path.read_bytes(), before)

    def test_malformed_files_and_local_links(self):
        self.write(".editorconfig", "[*]\nindent_size=2\nindent_size=4\n")
        self.write("bad.py", "").write_bytes(b"\xff")
        self.write("README.md", "[test](docs)\n\n[bad](missing.md)\n")
        self.write("docs/guide.md", "Fast, reliable and scalable.\n")
        code, result = self.check()
        self.assertEqual(code, 1)
        self.assertCountEqual([i["rule"] for i in result["findings"]],
                              ["CONFIG001", "TEXT001", "LINK001", "PROSE001"])
        self.assertEqual(self.check(self.root / "missing")[0], 2)
        self.assertEqual(self.check(self.root / "bad.py", module=check_prose)[0], 1)

    def test_prose_notices_do_not_force_edits(self):
        path = self.write("guide.md", "The stages are build, test and deploy.\n")
        code, result = self.check(path, module=check_prose)
        self.assertEqual(code, 0)
        self.assertEqual(result["findings"][0]["severity"], "review")
        path.write_bytes(b"Use the literal `\\0`.\n")
        self.assertEqual(self.check(path, module=check_prose)[0], 0)
        path.write_bytes(b"Guide\nBad\0data\n")
        code, result = self.check(path, module=check_prose)
        self.assertEqual(code, 1)
        issue, = result["findings"]
        self.assertEqual((issue["rule"], issue["line"], issue["column"]), ("PROSE006", 2, 4))

    def test_nested_editor_root_and_table_links(self):
        self.write(".editorconfig", "[*]\r\nend_of_line=crlf\r\n")
        self.write("module/.editorconfig", "root=true\r\n[*.ps1]\r\ncharset=utf-8-bom\r\n")
        self.write("module/README.md", "| File |\n| --- |\n| [test](missing) |\n")
        self.write("module/test.ps1", "Get-Location\n")
        code, report = self.check()
        self.assertEqual(code, 1)
        self.assertCountEqual([(i["rule"], i["line"]) for i in report["findings"]],
                              [("LINK001", 3), ("TEXT001", 1)])

    def test_non_git_exclusions_and_advice(self):
        for name in ["build/notes.md", ".venv/demo.py", "node_modules/a.ts", "third_party/lib.py"]:
            self.write(name, "bad ")
        self.write("app.py", "def _getCount():\n  return 1\n")
        code, report = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(report["files"], 1)
        self.assertEqual({f["rule"] for f in report["findings"]}, {"STYLE002", "STYLE003"})

    def test_anchor_resolution_ignores_examples(self):
        self.write("guide/usage.md", "## Use `fetch`!\n\n## Use fetch\n\n<a id='local'></a>\n")
        self.write("README.md", "[dir](guide/)\n[good](guide/usage.md#use-fetch-1)\n"
                   "[named](guide/usage.md#local)\n[bad](guide/usage.md#missing)\n"
                   "~~~markdown\n[ignored](#absent)\n~~~\n")
        code, report = self.check()
        self.assertEqual(code, 1)
        issue, = report["findings"]
        self.assertEqual(issue["excerpt"], "guide/usage.md#missing")

    def test_git_inventory(self):
        (self.root / ".git").mkdir()
        self.write("ignored.py", "bad ")
        self.write("src/a b.py", "pass\n")
        self.write("__pycache__/artifact.pyc", "generated")
        self.write("__pycache__/local.pyc", "local")
        with patch("checks.subprocess.check_output", return_value=(
                b"H src/a b.py\0H src/a b.py\0H __pycache__/artifact.pyc\0"
                b"? __pycache__/local.pyc\0")) as git:
            code, report = self.check()
        self.assertIn("--exclude-standard", git.call_args.args[0])
        self.assertEqual((code, report["files"]), (1, 1))
        issue, = report["findings"]
        self.assertEqual(issue["rule"], "PATH002")
        self.assertEqual(issue["path"], "__pycache__/artifact.pyc")

    def test_links_cannot_expand_scope(self):
        self.write("a.md", "Local.\n")
        with tempfile.TemporaryDirectory() as other:
            (Path(other) / "private.md").write_text("bad ", encoding="utf-8")
            try:
                (self.root / "external").symlink_to(other, target_is_directory=True)
                (self.root / "cycle").symlink_to(self.root, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"Directory symlinks unavailable: {error}")
            self.assertEqual(self.check()[1]["files"], 1)

    @patch("check_standards.shutil.which", return_value=None)
    def test_tools_are_opt_in_and_required_only_when_applicable(self, which):
        self.write("a.py", "pass\n")
        self.write("ruff.toml", "line-length = 88\n")
        self.assertEqual(self.check()[1]["tools"]["ruff"], "configured, not run")
        which.assert_not_called()
        code, report = self.check(tools=["ruff"], require=["clang-format"])
        self.assertEqual(code, 0)
        self.assertEqual(report["tools"], {"ruff": "missing optional",
                                          "clang-format": "inapplicable"})
        self.assertEqual(self.check(require=["ruff"])[0], 2)
        self.write("test.rs", "fn main() {}\n")
        self.assertEqual(self.check(require=["clippy"])[0], 2)

    @patch("check_standards.shutil.which", return_value=str(SOURCE / "ruff"))
    @patch("check_standards.subprocess.run")
    def test_read_only_commands_and_tool_failures(self, process, _):
        self.write("space here.py", "pass\n")
        for status in (0, 1, 2):
            process.return_value = subprocess.CompletedProcess([], status)
            self.assertEqual(self.check(require=["ruff"])[0], status)
        for call in process.call_args_list:
            self.assertIn("./space here.py", call.args[0])
            self.assertIn("--no-cache", call.args[0])
            self.assertNotIn("--fix", call.args[0])
        process.return_value = subprocess.CompletedProcess([], 1, b"", b"Unknown option")
        self.assertEqual(self.check(tools=["ruff"])[0], 2)
        process.side_effect = subprocess.TimeoutExpired("ruff", 60)
        self.assertEqual(self.check(tools=["ruff"])[0], 2)

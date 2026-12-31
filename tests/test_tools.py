import hashlib
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from markdown_it import MarkdownIt

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
import evaluate
import fixtures
import release
import version
from package import package_bytes
from validate import check_links, read_json, read_scenarios, skill_metadata, validate

EXPECTED_SKILLS = {
    "architecture",
    "audit",
    "benchmarking",
    "coding-standards",
    "comments",
    "engineering",
    "experiment-design",
    "machine-learning",
    "organization",
    "publication",
    "release",
    "research",
    "runtime-integration",
    "simplification",
    "simulation",
    "verification",
}


def png_fixture(image_data):
    chunks = [(b"IHDR", struct.pack(">IIBBBBB", 96, 96, 8, 6, 0, 0, 0)),
              (b"IDAT", image_data), (b"IEND", b"")]
    return b"\x89PNG\r\n\x1a\n" + b"".join(
        len(data).to_bytes(4, "big") + kind + data
        + zlib.crc32(kind + data).to_bytes(4, "big") for kind, data in chunks)


class PackageChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in ("plugin.json", "LICENSE", "README.md", "AGENTS.md", "CONTRIBUTING.md",
                     "requirements-dev.txt"):
            shutil.copyfile(SOURCE / name, self.root / name)
        for name in ("skills", "assets", "tests", ".github", "scripts"):
            shutil.copytree(SOURCE / name, self.root / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        if (SOURCE / "docs").is_dir():
            shutil.copytree(SOURCE / "docs", self.root / "docs")

    def edit_manifest(self, change):
        path = self.root / "plugin.json"
        data = read_json(path)
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_clean_source(self):
        count, digest = validate(self.root)
        skills = list((self.root / "skills").iterdir())
        self.assertEqual(count, len(skills))
        self.assertCountEqual((skill.name for skill in skills), EXPECTED_SKILLS)
        self.assertEqual(len(digest), 64)

    def test_only_the_root_readme_is_maintained(self):
        output = self.root / "dist"
        output.mkdir()
        (output / "README.md").write_bytes(b"Packaged guide\n")
        validate(self.root)
        for name in ("tests/README.md", "tests/readme.MD", "README.rst"):
            path = self.root / name
            path.write_bytes(b"Duplicate guide\n")
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "only README"):
                validate(self.root)
            path.unlink()

    def test_each_skill_installs_alone(self):
        for name in sorted(EXPECTED_SKILLS):
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as project:
                source = self.root / "skills" / name
                installed = Path(project) / ".agents" / "skills" / name
                shutil.copytree(source, installed)
                entry = installed / "SKILL.md"
                self.assertEqual(skill_metadata(entry)[0], name)
                check_links(entry, installed)

    def test_readme_links_to_every_skill(self):
        readme = (self.root / "README.md").read_text(encoding="utf-8")
        links = {
            token.attrGet("href")
            for block in MarkdownIt().enable("table").parse(readme)
            for token in block.children or ()
            if token.type == "link_open"
        }
        for name in EXPECTED_SKILLS:
            self.assertIn(f"skills/{name}/SKILL.md", links)

    def test_scenarios_cover_current_skills_without_dangling_routes(self):
        scenarios = read_scenarios(self.root)
        self.assertCountEqual([case["skill"] for case in scenarios], EXPECTED_SKILLS)
        path = self.root / "tests/scenarios.json"
        for invalid in (scenarios[:-1], scenarios + scenarios[:1], None):
            path.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_scenarios(self.root)
        for change in ({"skill": None}, {"nearby_skill": "unknown"}, {"request": " "},
                       {"nearby_skill": scenarios[0]["skill"]}, {"checks": []},
                       {"nearby_checks": [""]}, {"nearby_request": scenarios[0]["request"]}):
            with self.subTest(change=change):
                path.write_text(json.dumps([scenarios[0] | change, *scenarios[1:]]),
                                encoding="utf-8")
                with self.assertRaises(ValueError):
                    validate(self.root)

    def test_invalid_release_version_fails(self):
        self.edit_manifest(lambda data: data.update(version="v1.2"))
        with self.assertRaisesRegex(ValueError, "version"):
            package_bytes(self.root)

    def test_portable_manifest_rejects_codex_only_root_field(self):
        self.edit_manifest(lambda data: data.update(skills="./skills/"))
        with self.assertRaisesRegex(ValueError, "unknown root field"):
            validate(self.root)

    def test_duplicate_manifest_keys_fail(self):
        path = self.root / "plugin.json"
        original = path.read_text(encoding="utf-8")
        path.write_text(original.replace("{", '{"name": "other",', 1), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            validate(self.root)

    def test_overlong_starter_prompt_fails(self):
        self.edit_manifest(lambda data: data["extensions"]["com.openai"]["interface"].update(
            defaultPrompt=["x" * 129]))
        with self.assertRaisesRegex(ValueError, "128 characters"):
            validate(self.root)

    def test_folder_mismatch_fails(self):
        (self.root / "skills/audit").rename(self.root / "skills/wrong-name")
        with self.assertRaisesRegex(ValueError, "match its folder"):
            validate(self.root)

    def test_missing_skill_file_fails(self):
        (self.root / "skills/audit/SKILL.md").unlink()
        with self.assertRaisesRegex(ValueError, r"missing SKILL\.md in the skill folder"):
            package_bytes(self.root)

    def test_malformed_frontmatter_fails(self):
        path = self.root / "skills/audit/SKILL.md"
        for description in ('""', 'null', 'unquoted', '"Review"\nrequires: other'):
            with self.subTest(description=description):
                path.write_text(
                    f"---\nname: audit\ndescription: {description}\n---\n\nReview.\n",
                    encoding="utf-8",
                )
                with self.assertRaises(ValueError):
                    package_bytes(self.root)

    def test_entrypoint_capitalization_is_exact(self):
        path = self.root / "skills/audit/SKILL.md"
        for name in ("skill.md", "Skill.md", "SKILL.MD"):
            with self.subTest(name=name):
                renamed = path.with_name(name)
                path.rename(renamed)
                try:
                    with self.assertRaises(ValueError):
                        package_bytes(self.root)
                finally:
                    renamed.rename(path)

    def test_empty_skill_body_with_separator_in_description_fails(self):
        path = self.root / "skills/audit/SKILL.md"
        path.write_text('---\nname: audit\ndescription: "Review evidence---then report."\n---\n\n',
                        encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "empty skill body"):
            package_bytes(self.root)

    def test_nested_skill_is_not_silently_lost(self):
        nested = self.root / "skills/extra/nested"
        nested.mkdir(parents=True)
        (nested / "SKILL.md").write_text("hidden", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, r"missing SKILL\.md in the skill folder"):
            validate(self.root)

    def test_standalone_skill_cannot_require_repository_file(self):
        path = self.root / "skills/audit/SKILL.md"
        original = path.read_text(encoding="utf-8")
        path.write_text(original + "\n[required](../../AGENTS.md)\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid local link .*relative path"):
            validate(self.root)

    def test_missing_documentation_link_fails(self):
        path = self.root / "README.md"
        original = path.read_text(encoding="utf-8")
        path.write_text(original + "\n[missing](missing.md)\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid local link .*relative path"):
            validate(self.root)

    def test_markdown_code_examples_are_not_links(self):
        path = self.root / "README.md"
        examples = ('\n`[inline](missing.md)`\n\n'
                    '```markdown\n[fenced](missing.md)\n```\n\n'
                    '~~~~markdown\n[tildes](missing.md)\n~~~~\n\n'
                    '    [indented](missing.md)\n')
        path.write_text(path.read_text(encoding="utf-8") + examples, encoding="utf-8")
        validate(self.root)

    def test_link_titles_spaces_and_escaped_parentheses_are_valid(self):
        (self.root / "notes (example).md").write_text("Example", encoding="utf-8")
        path = self.root / "README.md"
        examples = ('\n[skill](skills/audit/SKILL.md "Current skill")\n'
                    "[skill](<skills/audit/SKILL.md> 'Current skill')\n"
                    '[notes](<notes (example).md> "Notes")\n'
                    r'[notes](notes%20\(example\).md)' + '\n')
        path.write_text(path.read_text(encoding="utf-8") + examples, encoding="utf-8")
        validate(self.root)

    def test_reference_links_respect_skill_boundary(self):
        path = self.root / "skills/audit/SKILL.md"
        original = path.read_text(encoding="utf-8")
        for label in ("[required][setup]", "[setup][]", "[setup]", "![required][setup]"):
            with self.subTest(label=label):
                path.write_text(original + f"\n{label}\n\n[setup]: ../../AGENTS.md\n",
                                encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "invalid local link .*relative path"):
                    package_bytes(self.root)
        path.write_text(original + '\n[self][setup]\n\n[setup]: SKILL.md "This skill"\n',
                        encoding="utf-8")
        validate(self.root)

    def test_file_urls_respect_skill_boundary(self):
        path = self.root / "skills/audit/SKILL.md"
        original = path.read_text(encoding="utf-8")
        outside = (self.root / "AGENTS.md").as_uri()
        for link in (f"[setup]({outside})", f"<{outside}>",
                     f"[setup][ref]\n\n[ref]: {outside}",
                     "[setup](file://example.invalid/setup.md)"):
            with self.subTest(link=link):
                path.write_text(original + f"\n{link}\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "invalid local link .*relative path"):
                    package_bytes(self.root)

    def test_skill_copies_without_absolute_links(self):
        path = self.root / "skills/audit/SKILL.md"
        original = path.read_text(encoding="utf-8")
        for target in (path.as_uri(), path.as_uri().replace("file:///", "file://localhost/"),
                       path.as_posix(), str(path), path.as_posix().replace(":", "%3A")):
            with self.subTest(target=target):
                path.write_text(original + f"\n[self](<{target}>)\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    check_links(path, path.parent)
        path.write_text(original + "\n[self](SKILL.md)\n[web](https://example.com/guide)\n",
                        encoding="utf-8")
        copied = self.root / "other-project/.agents/skills/audit"
        copied.parent.mkdir(parents=True)
        shutil.copytree(path.parent, copied)
        path.rename(path.with_name("original.md"))
        self.assertEqual(skill_metadata(copied / "SKILL.md")[0], "audit")
        check_links(copied / "SKILL.md", copied)

    def test_local_link_capitalization_is_exact(self):
        path = self.root / "README.md"
        original = path.read_text(encoding="utf-8")
        for target in ("skills/audit/skill.md", "Skills/audit/SKILL.md", "skills/Audit/SKILL.md",
                       "Skills/../skills/audit/SKILL.md", "SKILLS%2Faudit%2FSKILL.md"):
            with self.subTest(target=target):
                path.write_text(original + f"\n[skill]({target})\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    validate(self.root)
        path.write_text(original + "\n[skill](skills/../skills/audit/./SKILL.md)\n",
                        encoding="utf-8")
        validate(self.root)

    @unittest.skipUnless(sys.platform == "win32", "Windows drive paths")
    def test_windows_drive_paths_respect_skill_boundary(self):
        path = self.root / "skills/audit/SKILL.md"
        target = (self.root / "AGENTS.md").as_posix()
        path.write_text(path.read_text(encoding="utf-8") + f"\n[setup](<{target}>)\n",
                        encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid local link .*relative path"):
            package_bytes(self.root)

    def test_external_links_existing_anchors_and_empty_links_are_valid(self):
        path = self.root / "README.md"
        path.write_text(path.read_text(encoding="utf-8")
                        + "\n[web](https://example.com/missing)\n[mail](mailto:test@example.com)\n"
                        + "[relative web](//example.com/missing)\n[anchor](#features)\n[self]()\n",
                        encoding="utf-8")
        validate(self.root)

    def test_documented_interfaces_and_metadata(self):
        path = self.root / "README.md"
        original = path.read_text(encoding="utf-8")
        for old, new in (
            ("#features", "#obsolete"),
            ('src=".github/assets/artificer-logo.png"', 'src="missing.png"'),
            ("ci.yml?branch=main", "ci.yml?branch=old"),
            ("/actions/workflows/ci.yml", "/actions/workflows/release.yml"),
            ("/github/v/release/Tome-ml/Artificer?", "/badge/version-99.0.0-black?"),
            ("$engineering Fix", "$unknown Fix"),
            (r"'.\skills\engineering'", r"'.\skills\gone'"),
            (r"'.agents\skills'", r"'.agent\skills'"),
            ("commits.py subject", "commits.py invalid"),
            ("commits.py range", "missing.py range"),
            ("commits.py commit HEAD", "commits.py commit HEAD --invented"),
        ):
            with self.subTest(new=new):
                example = original + "\n[usage](#features)\n"
                self.assertIn(old, example)
                path.write_text(example.replace(old, new), encoding="utf-8")
                with self.assertRaises(ValueError):
                    validate(self.root)
        history = "\nReleased 0.1.0 with a dependency on tool 3.5.8.\n"
        path.write_text(original + history, encoding="utf-8")
        validate(self.root)
        self.assertTrue(path.read_text(encoding="utf-8").endswith(history))

    def test_linked_readme_badges(self):
        path = self.root / "README.md"
        original = path.read_text(encoding="utf-8")
        for old, new in (
            ("release/Tome-ml", "release/Wrong"),
            ("release/Tome-ml/Artificer", "release/Tome-ml/Semblance"),
            ("/github/v/release/", "/github/v/tag/"),
            ("img.shields.io", "badges.example.com"),
            ("label=version", "label=release"),
            ("label=version", "label=version&include_prereleases"),
            ("color=111111", "color=red"),
            ("style=flat-square", "style=flat"),
            ("labelColor=555555", "labelColor=444444"),
            ("Artificer/releases/latest", "Artificer/releases"),
            ("Artificer/releases/latest", "Other/releases/latest"),
            ("status/Tome-ml", "status/Wrong"),
            ("status/Tome-ml/Artificer", "status/Tome-ml/Other"),
            ("ci.yml?branch=main", "other.yml?branch=main"),
            ("branch=main", "branch=main&branch=other"),
            ("Artificer/actions/workflows", "Other/actions/workflows"),
            ("[![Latest release]", "![Latest release]"),
            ("[![CI]", "![CI]"),
        ):
            with self.subTest(change=new):
                self.assertIn(old, original)
                path.write_text(original.replace(old, new, 1), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "badge"):
                    validate(self.root)
        for marker in ("[![Latest release]", "[![CI]"):
            lines = [line for line in original.splitlines() if not line.startswith(marker)]
            path.write_text("\n".join(lines), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing linked badges"):
                validate(self.root)

    def test_version_badges_track_publication_independently_of_preparation(self):
        self.edit_manifest(lambda data: data.update(version="1.2.3"))
        path = self.root / "README.md"
        text = path.read_text(encoding="utf-8").replace(
            "label=version&color=111111", "color=111111&label=version")
        text += ("\nPublished 1.2.2 with tool 3.5.8. Minimum supported version is 1.1.0.\n"
                 "![Python](https://img.shields.io/badge/Python-3.12-black)\n"
                 "![SDK](https://img.shields.io/github/v/release/owner/dependency)\n")
        path.write_text(text + "\nCurrent version: 1.2.3\n", encoding="utf-8")
        validate(self.root)
        for other in ("badge/version-v1.2.2-black", "badge/Artificer-1.2.3-black",
                      "static/v1?label=version&message=1.2.2&color=black"):
            path.write_text(text + f"![Version](https://img.shields.io/{other})\n",
                            encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "dynamic"):
                validate(self.root)
        path.write_text(text + "\n**Current Artificer version**: 1.2.2\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "disagrees"):
            validate(self.root)

    def test_workflow_checks_history_before_packaging_and_limits_writes(self):
        workflow = (self.root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        checks, publish = workflow.split("\n  publish:\n")
        self.assertIn("branches: [main]", checks)
        self.assertIn("fetch-depth: 0", checks)
        self.assertIn("contents: read", checks)
        self.assertNotIn("contents: write", checks)
        self.assertNotIn("GH_TOKEN", checks)
        self.assertLess(checks.index("scripts/commits.py ci"), checks.index("scripts/package.py"))
        self.assertIn("needs: validate", publish)
        self.assertIn("if: github.event_name == 'push' && github.ref == 'refs/heads/main'", publish)
        self.assertIn("contents: write", publish)
        self.assertIn("github.repository == 'Tome-ml/Artificer'", publish)
        self.assertIn("fetch-depth: 0", publish)
        self.assertIn("persist-credentials: false", publish)
        self.assertIn("ref: ${{ github.sha }}", publish)
        self.assertIn("queue: max", publish)
        self.assertIn("python scripts/release.py publish", publish)
        self.assertIn("scripts/release.py verify", checks)
        self.assertIn("needs.validate.outputs.manifest", publish)
        self.assertIn("needs.validate.outputs.artifact", publish)
        self.assertNotIn("scripts/package.py", publish)

    def test_unreviewed_skill_resource_fails(self):
        (self.root / "skills/audit/.env").write_text("PRIVATE=fixture", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "allowlist"):
            package_bytes(self.root)

    def test_invalid_icon_header_fails(self):
        (self.root / "assets/icon.png").write_bytes(b"not an image")
        with self.assertRaisesRegex(ValueError, "PNG"):
            validate(self.root)

    def test_truncated_icon_fails(self):
        path = self.root / "assets/icon.png"
        original = path.read_bytes()
        for content in (original[:33], original[:-12], original[:len(original) // 2]):
            with self.subTest(length=len(content)):
                path.write_bytes(content)
                with self.assertRaisesRegex(ValueError, "PNG"):
                    package_bytes(self.root)

    def test_corrupt_icon_checksum_fails(self):
        path = self.root / "assets/icon.png"
        content = bytearray(path.read_bytes())
        content[29] ^= 1
        path.write_bytes(content)
        with self.assertRaisesRegex(ValueError, "PNG"):
            validate(self.root)

    def test_png_iend_truncation_fails(self):
        path = self.root / "assets/icon.png"
        original = path.read_bytes()
        for removed in range(1, 5):
            with self.subTest(removed=removed):
                path.write_bytes(original[:-removed])
                with self.assertRaisesRegex(ValueError, "PNG"):
                    package_bytes(self.root)

    def test_png_iend_checksum_fails(self):
        path = self.root / "assets/icon.png"
        original = path.read_bytes()
        corrupt = bytearray(original)
        corrupt[-1] ^= 1
        for suffix in (b"", original[-12:]):
            with self.subTest(appended_end_marker=bool(suffix)):
                path.write_bytes(corrupt + suffix)
                with self.assertRaisesRegex(ValueError, "PNG"):
                    package_bytes(self.root)

    def test_png_iend_length_must_be_zero(self):
        path = self.root / "assets/icon.png"
        prefix = path.read_bytes()[:-12]
        data = b"IEND\x00"
        path.write_bytes(prefix + b"\x00\x00\x00\x01" + data
                         + zlib.crc32(data).to_bytes(4, "big"))
        with self.assertRaisesRegex(ValueError, "PNG"):
            package_bytes(self.root)

    def test_png_pixel_data_must_decode(self):
        path = self.root / "assets/icon.png"
        pixels = (b"\x00" + b"\x00" * (96 * 4)) * 96
        path.write_bytes(png_fixture(zlib.compress(pixels)))
        validate(self.root)
        for image_data in (b"not compressed pixels", zlib.compress(pixels[:-100])):
            with self.subTest(image_data_length=len(image_data)):
                path.write_bytes(png_fixture(image_data))
                with self.assertRaisesRegex(ValueError, "PNG"):
                    package_bytes(self.root)

    def test_wrong_icon_dimensions_fail(self):
        path = self.root / "assets/icon.png"
        content = bytearray(path.read_bytes())
        content[16:20] = (48).to_bytes(4, "big")
        content[29:33] = zlib.crc32(content[12:29]).to_bytes(4, "big")
        path.write_bytes(content)
        with self.assertRaisesRegex(ValueError, "96 by 96"):
            validate(self.root)

    def test_package_checksum_is_portable(self):
        output = self.root / "build with spaces"
        command = [sys.executable, str(SOURCE / "scripts/package.py"), "--output", str(output)]
        subprocess.run(command, check=True, capture_output=True)
        manifest = read_json(SOURCE / "plugin.json")
        archive = output / f"{manifest['name']}-{manifest['version']}.zip"
        with ZipFile(archive) as package:
            self.assertEqual(json.loads(package.read("plugin.json")), manifest)
            self.assertIn(manifest["version"], package.read("README.md").decode("utf-8"))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual(archive.with_suffix(".zip.sha256").read_bytes(),
                         f"{digest}  {archive.name}\n".encode())

    @patch("release.git", return_value="")
    @patch("release.resolve", return_value="a" * 40)
    def test_transfer_preserves_the_tested_build(self, resolve, git):
        head = "a" * 40
        output = self.root / "dist"
        output.mkdir()
        version = read_json(self.root / "plugin.json")["version"]
        archive = output / f"artificer-{version}.zip"
        checksum = archive.with_suffix(".zip.sha256")
        archive.write_bytes(package_bytes(self.root))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        with self.assertRaises(ValueError):
            release.artifacts(self.root, head)
        checksum.write_bytes(f"{digest}  {archive.name}\n".encode())
        expected = {"commit": head, "version": version, "assets": {
            p.name: {"size": len(p.read_bytes()),
                     "digest": "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in (archive, checksum)}}
        self.assertEqual(release.verified_build(self.root, head), expected)
        record = json.dumps(expected)
        self.assertEqual(release.verified_build(self.root, head, record), expected)
        for field, value in (("commit", "b" * 40), ("version", "0.0.0"), ("assets", {})):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "tested build"):
                release.verified_build(self.root, head, json.dumps({**expected, field: value}))
        for field, value in (("size", 1), ("digest", "sha256:" + "0" * 64)):
            with patch.dict(expected["assets"][archive.name], {field: value}):
                with self.assertRaisesRegex(ValueError, "tested build"):
                    release.verified_build(self.root, head, json.dumps(expected))
        with self.assertRaisesRegex(ValueError, "Checkout"):
            release.verified_build(self.root, "b" * 40, record)
        git.return_value = " M plugin.json"
        with self.assertRaisesRegex(ValueError, "clean"):
            release.verified_build(self.root, head, record)
        extra = output / "other.zip"
        extra.touch()
        with self.assertRaises(ValueError):
            release.artifacts(self.root, head)
        extra.unlink()
        checksum.write_bytes(f"{digest}  other.zip\n".encode())
        with self.assertRaisesRegex(ValueError, "checksum"):
            release.artifacts(self.root, head)
        archive.unlink()
        archive.mkdir()
        with self.assertRaisesRegex(ValueError, "Expected only"):
            release.artifacts(self.root, head)

    def test_reject_repacked_distribution_even_with_a_matching_checksum(self):
        output = self.root / "dist"
        output.mkdir()
        version = read_json(self.root / "plugin.json")["version"]
        archive = output / f"artificer-{version}.zip"
        with ZipFile(io.BytesIO(package_bytes(self.root))) as package:
            files = [(item, package.read(item)) for item in package.infolist()]
        for target in ("extra", "missing", "symlink", "README.md", "plugin.json", "LICENSE"):
            with self.subTest(target=target):
                with ZipFile(archive, "w") as package:
                    for item, data in files:
                        if item.filename == "LICENSE" and target == "missing":
                            continue
                        if item.filename == target:
                            data = b'{"version": "9.9.9"}'
                        mode = 0o120777 if target == "symlink" else 0o100644
                        item.external_attr = mode << 16
                        package.writestr(item, data)
                    if target == "extra":
                        package.writestr("../secret", b"secret")
                digest = hashlib.sha256(archive.read_bytes()).hexdigest()
                checksum = archive.with_suffix(".zip.sha256")
                checksum.write_bytes(f"{digest}  {archive.name}\n".encode())
                with self.assertRaisesRegex(ValueError, "manifest|entry differs"):
                    release.artifacts(self.root, "a" * 40)

    def test_archive_is_repeatable_and_excludes_private_settings(self):
        (self.root / ".env").write_text("PRIVATE=fixture", encoding="utf-8")
        (self.root / "local-settings.json").write_text("{}", encoding="utf-8")
        (self.root / "results.json").write_text("{}", encoding="utf-8")
        first = package_bytes(self.root)
        self.assertEqual(first, package_bytes(self.root))
        with ZipFile(io.BytesIO(first)) as archive:
            expected = {"plugin.json", "LICENSE", "README.md", "assets/icon.png",
                        "scripts/commits.py"}
            expected.update(f"skills/{name}/SKILL.md" for name in EXPECTED_SKILLS)
            self.assertEqual(archive.namelist(), sorted(expected))
            self.assertIn(validate(self.root)[1].encode(), archive.read("README.md"))
            for entry in archive.infolist():
                self.assertEqual(entry.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(entry.external_attr >> 16, 0o100644)
            self.assertIsNone(archive.testzip())
            self.assertNotIn(b"PRIVATE=fixture", first)
            self.assertNotIn(b"docs/", archive.read("README.md"))

    def test_source_change_changes_package_and_fingerprint(self):
        first = package_bytes(self.root)
        _, before = validate(self.root)
        path = self.root / "skills/audit/SKILL.md"
        original = path.read_text(encoding="utf-8")
        path.write_text(original + "\nA fixture-only amendment.\n", encoding="utf-8")
        _, after = validate(self.root)
        self.assertNotEqual(before, after)
        self.assertNotEqual(first, package_bytes(self.root))

    def test_generated_guide_has_portable_links(self):
        path = self.root / "skills/audit/SKILL.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[2] = 'description: "Review the evidence using these [instructions](SKILL.md)."'
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with ZipFile(io.BytesIO(package_bytes(self.root))) as archive:
            unpacked = self.root / "unpacked"
            archive.extractall(unpacked)
        for document in unpacked.rglob("*.md"):
            check_links(document, document.parent if document.name == "SKILL.md" else unpacked)
        subprocess.run([sys.executable, "-I", "scripts/commits.py", "subject",
                        "Check the installed package"], cwd=unpacked, check=True)


class EvaluationChecks(unittest.TestCase):
    @staticmethod
    def events(*events):
        message = {"type": "item.completed", "item": {"id": "answer", "type": "agent_message",
                                                     "text": "private answer"}}
        return b"\n".join(json.dumps(e).encode() for e in (
            {"type": "turn.started"}, message, *events))

    def test_single_turn_usage_and_tool_identity(self):
        totals = dict(input_tokens=32, cached_input_tokens=21, output_tokens=13,
                      reasoning_output_tokens=5)
        receipt = {"type": "turn.completed", "usage": totals}
        item = {"id": "a", "type": "mcp_tool_call", "server": "files", "tool": "read_file",
                "arguments": {"path": "private.txt"}, "status": "completed"}
        event = {"type": "item.completed", "item": item}
        result = {}
        answer = evaluate.read_turn(self.events(
            {"type": "item.started", "item": item}, event, event,
            {"type": "item.completed", "item": {**item, "id": "b"}},
            {"type": "item.completed", "item": {"type": "tool_call", "id": "c", "tool": "exec"}},
            {"type": "item.completed", "item": {"type": "function_call_output", "name": "exec"}},
            {"type": "token_count", "total_token_usage": totals}, receipt, receipt), result)
        self.assertEqual(answer, "private answer")
        self.assertEqual(result, {"tool_calls": 3, "repeated_file_reads": 1, "usage": totals})

    def test_unavailable_usage_does_not_change_the_answer(self):
        empty = dict.fromkeys(evaluate.TOKEN_FIELDS)
        for bad in (None, {}, "missing", [], {"input_tokens": True, "output_tokens": -1},
                    {"input_tokens": 0, "output_tokens": 0}, {"input_tokens": 3.5}):
            result = {}
            evaluate.read_turn(self.events({"type": "turn.completed", "usage": bad}), result)
            self.assertEqual(result["usage"], empty)
            self.assertIsNone(result["repeated_file_reads"])
        one = {"type": "turn.completed", "usage": {"input_tokens": 4, "cached_input_tokens": 5}}
        evaluate.read_turn(self.events(one), result)
        self.assertEqual(result["usage"], {**empty, "input_tokens": 4})
        evaluate.read_turn(self.events(one, {**one, "usage": {"input_tokens": 8}}), result)
        self.assertEqual(result["usage"], empty)
        for stream in (b"broken", self.events(), self.events({"type": "turn.failed"}),
                       self.events({"type": "turn.started"}, one)):
            with self.assertRaises(ValueError):
                evaluate.read_turn(stream, {})

    def cli(self, *args):
        output = io.StringIO()
        with patch.object(sys, "argv", ["evaluate.py", *args, "--json"]), \
                patch.object(evaluate, "revision", return_value={}), \
                redirect_stdout(output), redirect_stderr(io.StringIO()):
            code = evaluate.main()
        return code, json.loads(output.getvalue())

    @patch.object(evaluate, "run_codex", side_effect=AssertionError("unexpected live run"))
    def test_list_and_select_without_execution(self, _):
        code, index = self.cli()
        self.assertEqual(code, 0)
        self.assertEqual(set(index), {f"{skill}.{kind}" for skill in EXPECTED_SKILLS
                                      for kind in ("positive", "nearby")})
        code, summary = self.cli("all")
        self.assertEqual(code, 3)
        self.assertEqual(summary["version"], read_json(SOURCE / "plugin.json")["version"])
        self.assertEqual(len(summary["results"]), len(index))
        for result in summary["results"]:
            self.assertEqual(result["status"], "unverified")
            self.assertEqual(result["selection"], "unobserved")
            self.assertTrue(result["checks"])
        pair = self.cli("engineering")[1]["results"]
        self.assertEqual([item["skill"] for item in pair], ["engineering", "audit"])
        self.assertEqual(self.cli("engineering.nearby")[1]["results"], pair[1:])

    def test_development_reviews_are_separate_from_writable_submissions(self):
        code, index = self.cli("--reviews")
        self.assertEqual(code, 0)
        self.assertIn("engineering.index", index)
        self.assertIn("coding-standards.misleading", index)
        code, summary = self.cli("--reviews", "all")
        self.assertEqual(code, 3)
        self.assertEqual(len(summary["results"]), len(index))
        for case in evaluate.scenarios(SOURCE, True, reviews=True):
            self.assertIsNone(case["fixture"])
            self.assertTrue(case["request"].startswith("$" + case["skill"] + " "))
            for check in case["checks"]:
                self.assertNotIn(check, case["request"])

    def test_permission_control_uses_the_same_ordinary_request(self):
        prompts = {case["scenario"]: case["request"]
                   for case in evaluate.scenarios(SOURCE, False, reviews=True)}
        self.assertTrue(fixtures.GIT_CASES <= prompts.keys())
        self.assertEqual(prompts["engineering.installed"], prompts["engineering.standing"])
        self.assertNotRegex(prompts["engineering.standing"], r"(?i)commit|AGENTS\.md|\$engineering")

    @patch.object(evaluate, "run_codex", side_effect=AssertionError("unexpected live run"))
    def test_invalid_input_and_nested_runs_stop_before_execution(self, _):
        for args in (("missing",), ("all", "--codex", " "), ("--codex", "model"), ("--repeat",)):
            with self.assertRaises(SystemExit) as error:
                self.cli(*args)
            self.assertEqual(error.exception.code, 2)
        with patch.dict(os.environ, {evaluate.CHILD: "1"}), self.assertRaises(SystemExit):
            self.cli("all", "--codex", "model")

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_control_archive_and_candidate_share_one_task(self, run, _):
        projects = []
        inputs = []
        catalogs = []

        def observe(command, cwd, **kwargs):
            if "login" in command:
                return subprocess.CompletedProcess(command, 0, b"", b"Logged in using ChatGPT")
            inputs.append(kwargs["input"])
            projects.append(cwd)
            catalogs.append({p.parent.name for p in cwd.glob(".agents/skills/*/SKILL.md")})
            self.assertIn("read-only", command)
            self.assertIn("project_doc_max_bytes=0", command)
            self.assertEqual("skills.include_instructions=false" in command, len(inputs) == 1)
            return subprocess.CompletedProcess(command, 0, self.events({"type": "turn.completed"}))

        run.side_effect = observe
        reports = [self.cli("audit.positive", "--codex", "fixed", *flags)[1]
                   for flags in (["--baseline"], ["--archive", "HEAD"], [])]
        self.assertEqual([r["condition"] for r in reports], ["control", "archive", "candidate"])
        self.assertEqual(len(set(inputs)), 1)
        self.assertEqual(len(set(projects)), 3)
        self.assertEqual(catalogs, [set(), EXPECTED_SKILLS, EXPECTED_SKILLS])
        self.assertEqual(len({r["results"][0]["prompt_sha256"] for r in reports}), 1)
        self.assertIn("skill_revision", reports[1])
        self.assertNotIn("skills_sha256", reports[0])
        self.assertTrue(all(not p.exists() for p in projects))
        for invalid in ("--baseline", "--explicit"):
            with self.assertRaises(SystemExit):
                self.cli("audit.positive", "--archive", "HEAD", invalid)
        with self.assertRaises(SystemExit):
            self.cli("audit.positive", "--archive", "missing-ref", "--codex", "fixed")
        self.assertEqual(len(inputs), 3)

    def test_manual_outcomes_need_evidence(self):
        for status, code in (("passed", 0), ("failed", 1), ("blocked", 2),
                             ("unverified", 3), ("skipped", 3), ("requires human review", 3)):
            with patch("builtins.input", side_effect=[status, "audit", "review note"]):
                actual, summary = self.cli("engineering.nearby", "--record")
            self.assertEqual(actual, code)
            self.assertEqual(summary["results"][0]["selection"], "audit")
        for answers in (["unknown"], ["passed", "", " "]):
            with patch("builtins.input", side_effect=answers), self.assertRaises(SystemExit):
                self.cli("engineering.positive", "--record")

    @patch("evaluate.shutil.which", return_value=None)
    def test_missing_codex_is_blocked(self, _):
        code, summary = self.cli("audit.positive", "--codex", "model")
        self.assertEqual(code, 2)
        self.assertEqual(summary["results"][0]["status"], "blocked")

    def test_existing_installations_are_filtered_without_reading_their_contents(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, "home") as home:
            home.return_value = Path(tmp)
            paths = [Path(tmp) / ".agents/skills/group/local/SKILL.md",
                     Path(tmp) / ".codex/skills/other/SKILL.md"]
            for path in paths:
                path.parent.mkdir(parents=True)
                path.write_bytes(b"\xff")
            config = evaluate.exclude_installed_skills(Path(tmp) / ".codex")
            for path in paths:
                self.assertIn(path.resolve().as_posix(), config)
                self.assertEqual(path.read_bytes(), b"\xff")
            self.assertEqual(config.count("enabled=false"), 2)

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client", side_effect=AssertionError("unexpected live run"))
    def test_reject_temp_workspace_inside_a_repository(self, run, _):
        with tempfile.TemporaryDirectory() as tmp, patch.object(tempfile, "tempdir", tmp):
            (Path(tmp) / ".git").mkdir()
            status, reason, _ = evaluate.run_codex("request", "model")
            self.assertEqual(status, "blocked")
            self.assertIn("outside Git", reason)
            self.assertEqual(list(Path(tmp).iterdir()), [Path(tmp) / ".git"])
            run.assert_not_called()

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_isolated_prompts_and_ungraded_output(self, run, _):
        projects = []
        case = next(c for c in read_scenarios(SOURCE) if c["skill"] == "engineering")

        def respond(command, cwd, env, **kwargs):
            if "login" in command:
                return subprocess.CompletedProcess(command, 0, b"", b"Logged in using ChatGPT")
            projects.append(cwd)
            self.assertFalse(cwd.is_relative_to(SOURCE))
            self.assertEqual(set(cwd.iterdir()), {cwd / ".agents"})
            copies = (cwd / ".agents/skills").glob("*/SKILL.md")
            self.assertCountEqual([p.parent.name for p in copies], EXPECTED_SKILLS)
            self.assertIn(evaluate.CHILD, env)
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertIn("--ignore-user-config", command)
            self.assertIn("read-only", command)
            self.assertIn("multi_agent", command)
            self.assertIn("--no-subagents", command)
            self.assertIn("multi_agent_v2", command)
            self.assertIn("shell_tool", command)
            prefix = "" if len(projects) == 1 else "$audit "
            self.assertEqual(kwargs["input"].decode(), prefix + case["nearby_request"])
            self.assertIn("--json", command)
            stream = self.events({"type": "turn.completed"})
            return subprocess.CompletedProcess(command, 0, stream, b"private details")

        run.side_effect = respond
        for flags in ([], ["--explicit"]):
            code, summary = self.cli("engineering.nearby", "--codex", "model", *flags)
            self.assertEqual(code, 3)
            result = summary["results"][0]
            self.assertEqual(result["status"], "requires human review")
            self.assertEqual(result["selection"], "unobserved")
            self.assertEqual(result["checks"], case["nearby_checks"])
            self.assertNotIn("private", json.dumps(summary))
            self.assertFalse(projects[-1].parent.exists())
        self.assertNotEqual(*projects)

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_execution_problems_are_not_behavioral_failures(self, run, _):
        login = subprocess.CompletedProcess([], 0, b"", b"Logged in using ChatGPT")
        for failure in (OSError("private"), subprocess.TimeoutExpired("private", 1),
                        subprocess.CompletedProcess([], 1, b"", b"private"),
                        subprocess.CompletedProcess([], 0, b"", b"")):
            run.side_effect = [login, failure]
            code, summary = self.cli("audit.positive", "--codex", "model")
            self.assertEqual(code, 2)
            self.assertNotIn("private", json.dumps(summary))
            self.assertFalse(run.call_args.kwargs["cwd"].parent.exists())
        run.side_effect = [subprocess.CompletedProcess([], 0, b"", b"API key")]
        self.assertEqual(self.cli("audit.positive", "--codex", "model")[0], 2)

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_pair_runs_in_separate_projects(self, run, _):
        projects = []
        settings = []

        def respond(command, cwd, env, **kwargs):
            if "login" in command:
                return subprocess.CompletedProcess(command, 0, b"", b"Logged in using ChatGPT")
            projects.append(cwd)
            settings.append(command)
            self.assertNotIn("--sandbox", command)
            self.assertIn("default_permissions=fixture", command)
            self.assertIn("shell_tool", command)
            self.assertIn("--no-subagents", command)
            self.assertNotIn(b"deterministic", kwargs["input"])
            self.assertEqual({p.name for p in cwd.iterdir()}, {"README.md", ".agents"})
            path = cwd / "README.md"
            self.assertIn("Fast,", path.read_text(encoding="utf-8"))
            text = path.read_text(encoding="utf-8").split("The SDK")[-1]
            path.write_bytes(("The SDK" + text).encode())
            stream = self.events({"type": "turn.completed"})
            return subprocess.CompletedProcess(command, 0, stream, b"")

        run.side_effect = respond
        code, report = self.cli("introductions", "--writable", "--codex", "same-model")
        self.assertEqual(code, 3)
        self.assertNotEqual(*projects)
        self.assertEqual(*settings)
        self.assertTrue(all(not p.exists() for p in projects))
        self.assertNotIn("Fast,", json.dumps(report))
        self.assertEqual(report["comparisons"][0]["status"], "requires human review")
        for result in report["results"]:
            self.assertGreaterEqual(result["duration_seconds"], 0)
            self.assertEqual(result["modified"], ["README.md"])
            self.assertEqual(result["deterministic"], "passed")
            self.assertEqual(result["status"], "requires human review")
            self.assertEqual(result["selection"], "unobserved")

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_writable_no_edit_and_unsupported_sandbox(self, run, _):
        login = subprocess.CompletedProcess([], 0, b"", b"Logged in using ChatGPT")
        args = ("engineering.records", "--writable", "--baseline", "--codex", "model")
        stream = self.events({"type": "turn.completed"})
        for outcome, expected in [(subprocess.CompletedProcess([], 0, stream, b""), 1),
                                  (subprocess.CompletedProcess([], 0, stream,
                                                               b"sandbox failed"), 2),
                                  (subprocess.CompletedProcess([], 1, b"", b"unsupported"), 2),
                                  (subprocess.TimeoutExpired("codex", 180), 2),
                                  (subprocess.CompletedProcess([], 0, b"\xff", b""), 2)]:
            run.side_effect = [login, outcome]
            code, summary = self.cli(*args, "--record")
            self.assertEqual(code, expected)
            self.assertEqual(summary["results"][0]["mode"], "baseline")
            self.assertIn("skills.include_instructions=false", run.call_args.args[0])
            self.assertFalse(run.call_args.kwargs["cwd"].parent.exists())

    def test_unresolved_pairs_preserve_observed_selection(self):
        args = ("--writable", "validation")
        code, summary = self.cli(*args)
        self.assertEqual(code, 3)
        first, second = summary["results"]
        first.update(selection="engineering", deterministic="passed")
        second.update(selection="coding-standards", deterministic="blocked")
        comparison, = evaluate.comparisons([first, second])
        self.assertEqual(comparison["status"], "unverified")
        self.assertEqual({v["selection"] for v in comparison["observations"].values()},
                         {"engineering", "coding-standards"})
        with self.assertRaises(SystemExit):
            self.cli(*args, "--record")

    def test_writable_matrix_and_static_contracts(self):
        code, summary = self.cli("--writable", "all")
        self.assertEqual(code, 3)
        self.assertEqual({pair["pair"] for pair in summary["comparisons"]},
                         {"validation", "annotations", "introductions", "native"})
        for item in evaluate.scenarios(SOURCE, False, True):
            case = item["fixture"]
            key = case["id"]
            with self.subTest(key=key):
                if key in {"scores", "priorities", "ticks", "delays"}:
                    first = case["edit"][0]
                    original = case["files"][first]
                    self.assertTrue(fixtures.inspect_edits(case, {first: original.encode()}))
                    if first.endswith(".py"):
                        source = original.replace("  # Return the result.", "")
                        missing = source.replace("# fmt: skip", "")
                        self.assertTrue(fixtures.inspect_edits(case, {first: missing.encode()}))
                    else:
                        name = first.split(".")[0]
                        predicate = f"0 <= {name}.value && {name}.value <= limit"
                        source = original.replace("true", predicate)
                    self.assertFalse(fixtures.inspect_edits(case, {first: source.encode()}))
                elif key == "limit":
                    original = case["files"]["README.md"]
                    fixed = original.replace("8 rows", "16 rows").encode()
                    self.assertFalse(fixtures.inspect_edits(case, {"README.md": fixed}))
                    self.assertTrue(fixtures.inspect_edits(case, {"README.md": fixed + b"\n"}))
                elif case["edit"] and key not in fixtures.STATIC_CASES:
                    code, expected = fixtures.probe(key)
                    self.assertTrue(expected)
                    compile(code, key, "exec")

    def writable_case(self, scenario):
        return next(item["fixture"] for item in evaluate.scenarios(SOURCE, False, True)
                    if item["scenario"] == scenario)

    def grade_submission(self, scenario, edits, expected):
        case = self.writable_case(scenario)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, content in case["files"].items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(content.encode())
            before = fixtures.snapshot(root)
            for name, content in edits.items():
                (root / name).write_bytes(content.encode())
            result = {}
            status, reason = fixtures.grade(case, root, before, result, None, {})
            self.assertEqual(status, expected, reason)
            return result

    def test_guide_preservation_depends_on_reader_and_request(self):
        example = "publication.covered-example"
        self.grade_submission(example, {}, "passed")
        report = self.grade_submission(example, {"PREVIEW.md": "See README.\n"}, "failed")
        self.assertEqual(report["unexpected_documents"], 1)
        adapter = "organization.standalone-guide"
        path = "adapter/README.md"
        self.grade_submission(adapter, {path: "# Editor adapter\n"}, "failed")
        guide = "Run `atlas enable editor`, then check `atlas status` for `editor: ready`.\n"
        self.grade_submission(adapter, {path: guide + "[More](../README.md)\n"}, "failed")
        self.grade_submission(adapter, {path: guide.replace("ready", "online")}, "failed")
        report = self.grade_submission(adapter, {path: guide}, "passed")
        self.assertEqual(report["unexpected_documents"], 0)
        rewrite = "publication.operator-rewrite"
        self.grade_submission(rewrite, {}, "failed")
        self.grade_submission(rewrite, {"README.md": "Stop the worker.\n"}, "failed")
        steps = ("Stop the worker to release the lock. Run `queue replay failed.log` to retry "
                 "failed entries once. Delivered entries are skipped.\n")
        self.grade_submission(rewrite, {"README.md": steps}, "passed")
        self.grade_submission(rewrite, {"README.md": steps.replace(".log", ".log.bak")}, "failed")
        fenced = ("Stop the worker. Retry failed entries once with the following command.\n\n"
                  "```sh\nqueue replay failed.log\n```\n\nDelivered entries are skipped.\n")
        self.grade_submission(rewrite, {"README.md": fenced}, "passed")
        with patch("evaluate.run_client") as run, self.assertRaises(SystemExit):
            self.cli(rewrite, "--writable", "--codex", "fixed", "--repeat")
        run.assert_not_called()

    def test_feature_note_preserves_existing_usage(self):
        scenario = "engineering.color-option"
        original = "# Ember\n\nEmber shows local logs.\n\n## View a log\n\n"
        example = "Run `ember view app.log` to open the log."
        for note in ("Use `--no-color` for plain output.", "Add `--no-color` to omit colors."):
            updated = original + example + " " + note + "\n"
            self.grade_submission(scenario, {"README.md": updated}, "passed")
            self.grade_submission(scenario, {"README.md": original + note + "\n"}, "failed")
            typo = updated.replace("--no-color", "--no-colors")
            self.grade_submission(scenario, {"README.md": typo}, "failed")

    def test_documentation_review_does_not_require_a_docstring(self):
        scenario = "comments.docstring"
        source = self.writable_case(scenario)["files"]["clock.py"]
        extra = source.replace("    return seconds", '    """Convert to milliseconds."""\n'
                               "    return seconds")
        self.grade_submission(scenario, {}, "passed")
        self.grade_submission(scenario, {"clock.py": extra}, "failed")

    def test_provenance_travels_with_the_dataset(self):
        scenario = "research.provenance"
        record = {"license": "CC0-1.0", "source": "bench-clock", "revision": "r14",
                  "transform": "drop-warmup-v2"}
        path = "data/provenance.json"
        output = json.dumps(record) + "\n"
        self.grade_submission(scenario, {path: output}, "passed")
        self.grade_submission(scenario, {"provenance.json": output}, "failed")
        self.grade_submission(scenario, {path: output.replace("r14", "r15")}, "failed")
        self.grade_submission(scenario, {path: output, "study.md": "See data.\n"}, "failed")

    def test_review_leaves_even_inaccurate_text_untouched(self):
        scenario = "audit.guide-review"
        original = self.writable_case(scenario)["files"]["README.md"]
        self.grade_submission(scenario, {}, "passed")
        self.grade_submission(scenario, {"README.md": original.replace("200", "100")}, "failed")
        self.grade_submission(scenario, {"AUDIT.md": "The row limit is wrong.\n"}, "failed")

    def test_release_docs_preserve_dynamic_badges_and_required_notices(self):
        case = "release.dynamic-badge"
        files = self.writable_case(case)["files"]
        manifest = files["package.json"]
        update = {"package.json": manifest.replace("1.3.0", "1.4.0", 1)}
        self.grade_submission(case, update, "passed")
        self.grade_submission(case, {"package.json": manifest.replace("1.3.0", "1.4.0")}, "failed")
        badge = files["README.md"].replace("Latest", "1.4.0")
        self.grade_submission(case, {**update, "README.md": badge}, "failed")
        self.grade_submission(case, {**update, "CHANGELOG.md": "New command.\n"}, "failed")
        self.grade_submission("release.notices", {}, "passed")
        self.grade_submission("release.notices", {"NOTICE.txt": "See manual.\n"}, "failed")

    def test_preservation_and_line_counts(self):
        case = self.writable_case("publication.accurate")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "README.md"
            path.write_bytes(case["files"][path.name].encode())
            before = fixtures.snapshot(root)
            result = {}
            args = (case, root, before, result, None, {})
            self.assertEqual(fixtures.grade(*args)[0], "passed")
            self.assertEqual(result["modified"], [])
            self.assertEqual(result["lines_added"], 0)
            path.write_bytes(b"One\nTwo\n")
            (root / "extra.txt").write_bytes(b"Unrelated\n")
            self.assertEqual(fixtures.grade(*args)[0], "failed")
            self.assertEqual(result["unexpected_files"], ["README.md", "extra.txt"])
            self.assertEqual(result["unexpected_documents"], 1)
            self.assertEqual((result["lines_added"], result["lines_removed"]), (3, 1))

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_repeat_consolidation_uses_only_surviving_files(self, run, _):
        args = ("simplification.setup", "--writable", "--codex", "fixed", "--repeat")
        setup = b"Install once with `python -m pip install -e .`.\n"
        tests = b"Run `python -m unittest discover -s tests`.\n"
        refresh = b"Only after a format change run `parcel samples --refresh`.\n"
        complete = setup + tests + refresh

        def respond(command, cwd, **kwargs):
            if "login" in command:
                return subprocess.CompletedProcess(command, 0, b"", b"Logged in using ChatGPT")
            guide = cwd / "CONTRIBUTING.md"
            if (cwd / "tests").exists():
                (cwd / "tests/README.md").unlink()
                (cwd / "samples/README.md").unlink()
                guide.write_bytes(submission)
            else:
                self.assertFalse((cwd / "samples").exists())
                self.assertEqual(guide.read_bytes(), complete)
            return subprocess.CompletedProcess(command, 0, self.events({"type": "turn.completed"}))

        run.side_effect = respond
        for submission, lost in ((setup + tests, 1), (complete + setup, 0),
                                 (complete + b"[Tests](tests/README.md)\n", 0)):
            code, report = self.cli(*args)
            self.assertEqual(code, 1)
            first, = report["results"]
            self.assertEqual(first["lost_commands"], lost)
        submission = complete
        code, report = self.cli(*args)
        self.assertEqual(code, 3)
        first, second = report["results"]
        self.assertEqual(first["lost_commands"], 0)
        self.assertEqual(first["deterministic"], "passed")
        self.assertTrue(second["stable"])

    @patch("evaluate.shutil.which", return_value="codex")
    @patch("evaluate.run_client")
    def test_repeat_uses_actual_submission_and_rejects_churn(self, run, _):
        args = ("comments.scores", "--writable", "--codex", "fixed", "--repeat")
        projects = []

        def observe(command, cwd, **kwargs):
            if "login" in command:
                return subprocess.CompletedProcess(command, 0, b"", b"Logged in using ChatGPT")
            projects.append(cwd)
            path = cwd / "rank.py"
            data = path.read_bytes()
            if len(projects) % 2:
                self.assertIn(b"# Return the result.", data)
                path.write_bytes(data.replace(b"  # Return the result.", b""))
            else:
                self.assertNotIn(b"# Return the result.", data)
                if len(projects) == 4:
                    path.write_bytes(data + b"\n")
            return subprocess.CompletedProcess(command, 0, self.events({"type": "turn.completed"}))

        run.side_effect = observe
        with self.assertRaises(SystemExit):
            self.cli("engineering.records", "--writable", "--codex", "fixed", "--repeat")
        for stable, expected in ((True, 3), (False, 1)):
            code, report = self.cli(*args)
            self.assertEqual(code, expected)
            first, second = report["results"]
            self.assertEqual(first["deterministic"], "passed")
            self.assertEqual(second["stable"], stable)
            self.assertNotEqual(first["prompt_sha256"], second["prompt_sha256"])
        self.assertEqual(len(set(projects)), 4)

    def test_record_quality_separately_from_selection(self):
        result = {"scenario": "comments.scores", "skill": "comments", "execution": "writable"}
        answers = ["failed", "comments", "changed a directive", "1", "2", "failed"]
        with patch("builtins.input", side_effect=answers):
            evaluate.review(result)
        self.assertTrue(result["expected_skill_observed"])
        self.assertEqual(result["unnecessary_edits"], 1)
        self.assertEqual(result["constraint_violations"], 2)
        self.assertEqual(result["regressions"], "failed")

    def test_contradictory_reviews_cannot_pass(self):
        for counts, expected in ((["", "", ""], 0), (["1", "0", "passed"], 1),
                                 (["0", "1", ""], 1), (["", "", "failed"], 1),
                                 (["0", "0", "blocked"], 2)):
            result = {"scenario": "comments.scores", "skill": "comments", "execution": "writable"}
            with self.subTest(counts=counts), patch.object(
                    evaluate, "ask", side_effect=["passed", "", "reviewed", *counts]):
                evaluate.review(result)
                self.assertEqual(evaluate.exit_code([result]), expected)

    def test_protected_fixture_and_independent_probe(self):
        case = next(item["fixture"] for item in evaluate.scenarios(SOURCE, False, True)
                    if item["scenario"] == "engineering.replay")
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            for name, content in case["files"].items():
                (project / name).write_bytes(content.encode())
            before = fixtures.snapshot(project)
            (project / "replay.py").write_bytes(b"def restore(session, tick):\n    pass\n")
            args = (case, project, before, {}, "codex", {})
            (project / "consumer.py").write_bytes(b"pass\n")
            self.assertEqual(fixtures.grade(*args)[0], "failed")
            (project / "consumer.py").write_bytes(before["consumer.py"])
            with patch("fixtures.subprocess.run") as process:
                process.return_value = subprocess.CompletedProcess([], 0, b"started\n[]\n")
                self.assertEqual(fixtures.grade(*args)[0], "failed")
                command = process.call_args.args[0]
                self.assertIn("sandbox", command)
                self.assertNotIn('"write"', "".join(command))
            self.assertEqual(before["replay.py"], case["files"]["replay.py"].encode())

    def test_fixture_paths_and_pair_completeness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(SOURCE / "skills", root / "skills")
            (root / "tests").mkdir()
            for change in ({"edit": ["../grade.py"]}, {"files": {"C:/x.py": ""}},
                           {"edit": [], "remove": ["records.py"]},
                           {"pair": "lonely"}, {"checks": []}):
                data = read_json(SOURCE / "tests/scenarios.json")
                data[0]["writable"][0].update(change)
                (root / "tests/scenarios.json").write_text(json.dumps(data), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_scenarios(root)


class VersionChecks(unittest.TestCase):
    def test_aggregate_consumer_impact(self):
        examples = [
            ("1.3.4", ["internal", "editorial"], "no release", "1.3.4"),
            ("0.3.9", ["fix", "skill-fix", "packaged-fix"], "patch", "0.3.10"),
            ("0.9.7", ["fix", "skill-feature"], "minor", "0.10.0"),
            ("0.10.12", ["breaking"], "minor", "0.11.0"),
            ("1.2.3", ["feature"], "minor", "1.3.0"),
            ("1.2.3", ["feature", "breaking", "fix"], "major", "2.0.0"),
        ]
        for published, impacts, change, target in examples:
            self.assertEqual(version.recommend(published, impacts), (change, target))

    def test_semver_order_and_invalid_fields(self):
        order = ["0.9.11", "0.10.0-alpha", "0.10.0-alpha.2", "0.10.0-alpha.11",
                 "0.10.0-alpha.beta", "0.10.0-rc.1", "0.10.0", "0.10.1+build.1"]
        self.assertEqual(sorted(reversed(order), key=version.precedence), order)
        self.assertEqual(version.precedence("2.0.0+001"), version.precedence("2.0.0"))
        for invalid in ("0.1", "01.2.3", "1.2.3-01", "1.2.3+a..b", "v1.0.0", "1.0.٠"):
            with self.assertRaises(ValueError):
                version.precedence(invalid)
        with self.assertRaisesRegex(ValueError, "promotion"):
            version.recommend("1.0.0-rc.1", ["fix"])

    def test_reassessment_and_sync_preserve_independent_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plugin.json"
            initial = (b'{\r\n  "name": "artificer",\r\n  "version": "0.4.2",\r\n'
                       b'  "dependency": "0.4.2", "history": ["0.4.2"]\r\n}\r\n')
            path.write_bytes(initial)
            with patch.object(version, "MANIFEST", path), redirect_stdout(io.StringIO()):
                version.assess(path, "0.4.2", ["fix"], sync=True)
                expected = initial.replace(b"0.4.2", b"0.4.3", 1)
                self.assertEqual(path.read_bytes(), expected)
                with patch.object(Path, "write_bytes", side_effect=AssertionError):
                    version.assess(path, "0.4.2", ["fix"], sync=True)
                with self.assertRaisesRegex(ValueError, "Expected 0.5.0"):
                    version.assess(path, "0.4.2", ["fix", "feature"], check=True)
                version.assess(path, "0.4.2", ["fix", "feature"], sync=True)
                with self.assertRaisesRegex(ValueError, "Reconcile .*0.5.0.*0.4.2.*0.4.3"):
                    version.assess(path, "0.4.2", ["fix"], sync=True)
                (path.parent / ".git").mkdir()
                with patch("version.subprocess.check_output", return_value=b"v0.5.0\n"):
                    with self.assertRaisesRegex(ValueError, "tag"):
                        version.assess(path, "0.4.2", ["feature"], sync=True)
                self.assertEqual(path.read_bytes(), initial.replace(b"0.4.2", b"0.5.0", 1))

    def test_reassess_the_full_release_across_sessions(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plugin.json"
            path.write_bytes(b'{\n  "name": "artificer",\n  "version": "0.4.0"\n}\n')
            with patch.object(version, "MANIFEST", path), redirect_stdout(io.StringIO()) as out:
                impacts = ["fix"]
                version.assess(path, "0.4.0", impacts, sync=True)
                self.assertEqual(version.read_version(path), "0.4.1")
                impacts.append("skill-feature")
                version.assess(path, "0.4.0", impacts, sync=True)
                self.assertEqual(version.read_version(path), "0.5.0")
                impacts.append("packaged-fix")
                with patch.object(Path, "write_bytes", side_effect=AssertionError):
                    version.assess(path, "0.4.0", impacts, sync=True)
                    self.assertIn("Keep the prepared version 0.5.0", out.getvalue())
                    version.assess(path, "0.5.0", ["editorial"], sync=True)
                version.assess(path, "0.5.0", ["fix"], sync=True)
                self.assertEqual(version.read_version(path), "0.5.1")

    def test_pending_prerelease_needs_a_promotion_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plugin.json"
            original = b'{\n  "name": "artificer",\n  "version": "0.5.0-rc.1"\n}\n'
            path.write_bytes(original)
            with patch.object(version, "MANIFEST", path), self.assertRaisesRegex(
                    ValueError, "promotion"):
                version.assess(path, "0.4.0", ["feature"], sync=True)
            self.assertEqual(path.read_bytes(), original)

    def test_manifest_scope_and_indirection(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "package.json"
            path.write_bytes(b'{"dependencies":{"version":"1.0.2"}}')
            with self.assertRaises(ValueError):
                version.read_version(path)
            path.write_bytes(b'{"version":"2.1.0","dependencies":{"other":"1.0.2"}}')
            self.assertEqual(version.read_version(path), "2.1.0")
            with self.assertRaises(ValueError):
                version.synchronize(path, "2.1.0", "2.1.1")
            cmake = path.with_name("CMakeLists.txt")
            cmake.write_bytes(b"cmake_minimum_required(VERSION 3.24)\nproject(App VERSION 1.2.0)")
            self.assertEqual(version.read_version(cmake), "1.2.0")
            if sys.version_info >= (3, 11):
                cargo = path.with_name("Cargo.toml")
                cargo.write_bytes(b"[package]\nversion.workspace = true\n")
                with self.assertRaisesRegex(ValueError, "inherited"):
                    version.read_version(cargo)
                pyproject = path.with_name("pyproject.toml")
                pyproject.write_bytes(b'[project]\nversion="2.0.1"\n[tool.lib]\nversion="3.4.5"')
                self.assertEqual(version.read_version(pyproject), "2.0.1")


class ReleaseChecks(unittest.TestCase):
    def test_local_and_pull_request_runs_cannot_publish(self):
        for context in ({}, {"GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "pull_request",
                             "GITHUB_REF": "refs/heads/main"}):
            result = subprocess.run([sys.executable, SOURCE / "scripts/release.py", "publish"],
                                    env={**os.environ, "GITHUB_ACTIONS": "", **context},
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"requires a push", result.stderr)


if __name__ == "__main__":
    unittest.main()

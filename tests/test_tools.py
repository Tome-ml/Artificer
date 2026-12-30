import hashlib
import io
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from zipfile import ZipFile

from markdown_it import MarkdownIt

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
from package import package_bytes
from validate import check_links, read_json, skill_metadata, validate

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
        for name in ("plugin.json", "LICENSE", "README.md", "AGENTS.md"):
            shutil.copyfile(SOURCE / name, self.root / name)
        for name in ("skills", "assets", "tests", ".github"):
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
        scenarios = read_json(self.root / "tests/scenarios.json")
        names = {path.parent.name for path in (self.root / "skills").glob("*/SKILL.md")}
        self.assertEqual({case["skill"] for case in scenarios}, names)
        self.assertEqual(len(scenarios), len(names))
        for case in scenarios:
            self.assertIn(case["nearby_skill"], names)
            self.assertNotEqual(case["skill"], case["nearby_skill"])
            self.assertTrue(case["request"].strip())
            self.assertTrue(case["nearby_request"].strip())
            self.assertNotEqual(case["request"], case["nearby_request"])
            self.assertTrue(case["checks"])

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
                path.write_text(original + f"\n[self]({target})\n", encoding="utf-8")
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
        path.write_text(path.read_text(encoding="utf-8")
                        + f"\n[setup]({(self.root / 'AGENTS.md').as_posix()})\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid local link .*relative path"):
            package_bytes(self.root)

    def test_external_links_anchors_and_empty_links_are_valid(self):
        path = self.root / "README.md"
        path.write_text(path.read_text(encoding="utf-8")
                        + "\n[web](https://example.com/missing)\n[mail](mailto:test@example.com)\n"
                        + "[relative web](//example.com/missing)\n[anchor](#missing)\n[self]()\n",
                        encoding="utf-8")
        validate(self.root)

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
        output = self.root / "dist"
        subprocess.run([sys.executable, str(SOURCE / "scripts/package.py"), "--output", str(output)],
                       check=True, capture_output=True)
        manifest = read_json(SOURCE / "plugin.json")
        archive = output / f"{manifest['name']}-{manifest['version']}.zip"
        with ZipFile(archive) as package:
            self.assertEqual(json.loads(package.read("plugin.json")), manifest)
            self.assertIn(manifest["version"], package.read("README.md").decode("utf-8"))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual(archive.with_suffix(".zip.sha256").read_bytes(),
                         f"{digest}  {archive.name}\n".encode("utf-8"))

    def test_archive_is_repeatable_and_excludes_private_settings(self):
        (self.root / ".env").write_text("PRIVATE=fixture", encoding="utf-8")
        (self.root / "local-settings.json").write_text("{}", encoding="utf-8")
        first = package_bytes(self.root)
        self.assertEqual(first, package_bytes(self.root))
        with ZipFile(io.BytesIO(first)) as archive:
            expected = {"plugin.json", "LICENSE", "README.md", "assets/icon.png"}
            expected.update(f"skills/{name}/SKILL.md" for name in EXPECTED_SKILLS)
            self.assertCountEqual(archive.namelist(), expected)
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


if __name__ == "__main__":
    unittest.main()

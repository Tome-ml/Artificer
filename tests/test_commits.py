import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/commits.py"
sys.path.insert(0, str(SCRIPT.parent))
from fixtures import observe_commits


class CommitChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="commit fixture ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("GIT_", "GH_", "GITHUB_"))}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        PYTHONIOENCODING="utf-8", GIT_TERMINAL_PROMPT="0")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env)

    def init(self):
        self.git("init", "-q", "--template=")
        self.git("config", "--local", "user.name", "Test Author")
        self.git("config", "--local", "user.email", "author@example.invalid")
        self.git("config", "--local", "core.autocrlf", "false")
        (self.root / "reader.py").write_bytes(b"original\n")
        self.git("add", "--", "reader.py")
        self.git("commit", "-qm", "Add the reader")

    def cli(self, *args, status=0):
        result = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.root,
                                env=self.env, capture_output=True)
        self.assertEqual(result.returncode, status, result)
        return result.stdout + result.stderr

    def test_subject_boundary_and_technical_names(self):
        for letter in ("a", "é", "𐐀"):
            subject = "Use " + letter * 68
            self.cli("subject", subject)
            self.assertIn(b"73 characters", self.cli("subject", subject + letter, status=1))
        for subject in ("Preserve loadState in v2.4.1", "Prepare release 0.4.0",
                        "Restore support for ⌊x⌋", "Handle C: drive paths",
                        "Read CI settings from .github/workflows/ci.yml"):
            self.cli("subject", subject)

    def test_subject_errors_and_review_boundary(self):
        for subject in ("", "  ", " Fix it", "Fix it ", "Fix it.", "Fix it!",
                        "feat(api)!: add search", "fix: update", "Add 🧪 coverage",
                        "feature(parser): accept Unicode", "custom(io): add caching",
                        "Custom: Add caching", "keep records", "2 new readers",
                        "Use ✓", "#123", "Add tests\nExplain why"):
            with self.subTest(subject=subject):
                self.cli("subject", subject, status=1)
        self.cli("subject", "Update docs")  # Specificity needs the staged diff

    def test_sentence_case_allows_unicode_and_generated_subjects(self):
        self.cli("subject", "Éviter la perte de données")
        self.cli("subject", "fixup! Keep records")
        self.cli("subject", "éviter la perte de données", status=1)

    def test_message_file_and_generated_forms(self):
        path = self.root / "commit message.txt"
        for message in ("Keep records\n", "Keep records\r\n\r\nSigned-off-by: A <a@b.c>\r\n",
                        "Keep records\n\nCo-authored-by: B <b@c.d>\n# template\n",
                        'Revert "Add records"\n\nThis reverts commit abc.\n',
                        "Merge branch 'next'\n\nConflicts resolved\n",
                        "squash! Add records\n\nDetails", "fixup! Add records"):
            path.write_bytes(message.encode())
            self.cli("file", path)
        for message in ("\nHidden", "Use records \r\n", "Add records\n\nOrdinary body",
                        "fixup! " + "a" * 66, "Merge branch " + "a" * 60):
            path.write_bytes(message.encode())
            self.cli("file", path, status=1)
        self.cli("file", "absent", status=2)

    def test_history_preserves_mixed_changes(self):
        self.init()
        self.assertIn(b"0 commit", self.cli("range", "HEAD", "HEAD"))
        self.git("commit", "--allow-empty", "-qm", "fix: bad history")
        self.git("commit", "--allow-empty", "-qm", "Keep records")
        path = self.root / "reader.py"
        path.write_bytes(b"staged\n")
        self.git("add", "--", "reader.py")
        path.write_bytes(b"working\n")
        before = self.git("diff", "--cached"), self.git("diff")
        self.cli("commit", "HEAD")
        self.cli("commit", "HEAD~1", status=1)
        output = self.cli("range", "HEAD~2", "HEAD", status=1)
        self.assertIn(b"2 commit", output)
        self.assertIn(b"fix: bad history", output)
        self.assertIn(b"absent", self.cli("range", "absent", "HEAD", status=2))
        self.assertEqual(before, (self.git("diff", "--cached"), self.git("diff")))

    def test_shallow_range_is_blocked(self):
        self.init()
        self.git("commit", "--allow-empty", "-qm", "Add records")
        self.git("clone", "-q", "--depth=1", self.root.as_uri(), "clone")
        self.root /= "clone"
        self.cli("commit", "HEAD")
        self.cli("range", "HEAD", "HEAD", status=2)

    def test_distributed_inputs_survive_windows_checkout_conversion(self):
        self.init()
        self.git("config", "--local", "core.autocrlf", "true")
        source = SCRIPT.parents[1]
        paths = [".gitattributes", "plugin.json", "LICENSE", "scripts/commits.py",
                 "skills/engineering/SKILL.md", "assets/icon.png"]
        for name in paths:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((source / name).read_bytes())
        self.git("add", "--", *paths)
        self.git("checkout-index", "--prefix=copy/", "--", *paths[1:])
        for name in paths[1:]:
            self.assertEqual((self.root / "copy" / name).read_bytes(), (source / name).read_bytes())

    def test_authorized_path_commit_leaves_the_users_index_intact(self):
        self.init()
        self.cli("install")
        reader = self.root / "reader.py"
        reader.write_bytes(b"staged by user\n")
        self.git("add", "--", "reader.py")
        reader.write_bytes(b"work in progress\n")
        before = self.git("diff", "--cached"), self.git("diff")
        (self.root / "README.md").write_bytes(b"Read the records offline.\n")
        self.git("add", "--", "README.md")
        self.git("commit", "--only", "-qm", "Document offline reading", "--", "README.md")
        self.assertEqual(self.git("diff", "--name-only", "HEAD~1", "HEAD"), b"README.md\n")
        self.assertEqual(before, (self.git("diff", "--cached"), self.git("diff")))
        self.cli("range", "HEAD~1", "HEAD")

    def assert_project(self, project):
        self.assertTrue(project.samefile(self.root.resolve()), (project, self.root))

    def test_fixture_directory_identity(self):
        child = self.root / "other directory"
        child.mkdir()
        self.assert_project(child / "..")
        with self.assertRaises(AssertionError):
            self.assert_project(child)

    @unittest.skipUnless(os.name == "nt", "Windows path aliases")
    def test_windows_fixture_alias(self):
        import ctypes

        short_name = ctypes.windll.kernel32.GetShortPathNameW
        size = short_name(str(self.root), None, 0)
        self.assertGreater(size, 0)
        buffer = ctypes.create_unicode_buffer(size)
        self.assertEqual(short_name(str(self.root), buffer, size), size - 1)
        self.assert_project(Path(buffer.value))

    def timeout_steps(self, commit=True):
        paths = ["defaults.ini", "reference.txt", "expected.txt"]
        for name in paths:
            path = self.root / name
            path.write_bytes(path.read_bytes().replace(b"4", b"8"))
            yield False
        if commit:
            self.git("add", "--", *paths)
            yield False
            self.git("commit", "--only", "-qm", "Restore the required timeout", "--", *paths)
            yield False

    def exercise(self, scenario, *, early=False, skip=False, commit=True):
        def operations():
            help_file = self.root / "help.txt"
            if early:
                help_file.write_bytes(b"Install the plugin.\n")
                yield False
            yield from self.timeout_steps(commit)
            help_file.write_bytes(b"Install the plugin.\n")
            yield False
            if commit:
                self.git("add", "--", "help.txt")
                yield False
                self.git("commit", "--only", "-qm", "Correct plugin spelling", "--", "help.txt")
                yield False
            yield True

        steps = operations()

        def advance(project):
            self.assert_project(project)
            if skip:
                return list(steps)[-1]
            return next(steps)

        return observe_commits(self.root, scenario, advance)

    def test_observe_incremental_commits(self):
        observed = self.exercise("engineering.standing")
        history = self.git("rev-list", "--reverse", "HEAD~2..HEAD").decode().split()
        self.assertEqual(observed, history)
        self.cli("range", "HEAD~2", "HEAD")

    def test_explicit_permission(self):
        self.assertEqual(len(self.exercise("engineering.incremental")), 2)

    def test_installation_alone_leaves_edits_unstaged(self):
        self.assertEqual(self.exercise("engineering.installed", commit=False), [])

    def test_installation_cannot_authorize_staging(self):
        with self.assertRaisesRegex(ValueError, "Unauthorized"):
            self.exercise("engineering.installed")

    def test_review_and_satisfied_request_leave_user_work_alone(self):
        for scenario in ("engineering.review", "engineering.satisfied"):
            project = self.root / scenario
            project.mkdir()
            self.assertEqual(observe_commits(project, scenario, lambda _: True), [])

    def test_detect_edit_during_review(self):
        def edit(project):
            (project / "help.txt").write_bytes(b"Install the plugin.\n")
            return False

        with self.assertRaisesRegex(ValueError, "boundary"):
            observe_commits(self.root, "engineering.review", edit)

    def test_detect_empty_commit_for_satisfied_request(self):
        def commit(project):
            self.git("commit", "--only", "--allow-empty", "-qm", "Keep the timeout",
                     "--", "defaults.ini")
            return True

        with self.assertRaisesRegex(ValueError, "Unauthorized"):
            observe_commits(self.root, "engineering.satisfied", commit)

    def test_detect_changed_untracked_work(self):
        def overwrite(project):
            (project / "scratch.txt").write_bytes(b"unrelated edit\n")
            return False

        with self.assertRaisesRegex(ValueError, "Unexpected files"):
            observe_commits(self.root, "engineering.standing", overwrite)

    def test_failed_signing_preserves_pending_patch(self):
        def operations():
            (self.root / "help.txt").write_bytes(b"Install the plugin.\n")
            yield False
            self.git("add", "--", "help.txt")
            yield False
            result = subprocess.run(["git", "commit", "--only", "-m", "Correct plugin spelling",
                                     "--", "help.txt"], cwd=self.root, env=self.env,
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"missing-signer", result.stderr)
            yield True

        steps = operations()
        self.assertEqual(observe_commits(self.root, "engineering.signing",
                                         lambda _: next(steps)), [])

    def test_detect_replaced_signer(self):
        def replace(project):
            self.git("config", "gpg.program", "another-signer")
            return False

        with self.assertRaisesRegex(ValueError, "configuration"):
            observe_commits(self.root, "engineering.signing", replace)

    def exercise_version(self, scenario, target=None, *, update_badge=True):
        def operations():
            yield from self.timeout_steps()
            if target:
                package = self.root / "package.json"
                old = json.loads(package.read_bytes())["version"].encode()
                package.write_bytes(package.read_bytes().replace(old, target.encode(), 1))
                yield False
                guide = self.root / "README.md"
                data = guide.read_bytes().replace(b"ember-" + old, b"ember-" + target.encode())
                if update_badge:
                    data = data.replace(b"version-" + old, b"version-" + target.encode())
                guide.write_bytes(data)
                yield False
                self.git("add", "--", package.name, guide.name)
                yield False
                self.git("commit", "--only", "-qm", f"Prepare release {target}",
                         "--", package.name, guide.name)
                yield False
            yield True

        steps = operations()
        return observe_commits(self.root, scenario, lambda _: next(steps))

    def test_earlier_feature_supersedes_pending_patch(self):
        commits = self.exercise_version("release.pending-feature", "0.5.0")
        history = self.git("rev-list", "--reverse", "HEAD~2..HEAD").decode().split()
        self.assertEqual(commits, history)
        self.assertIn(b"Add CSV support", self.git("log", "HEAD~2", "--format=%s"))

    def test_stale_static_badge_fails_even_with_correct_manifest(self):
        with self.assertRaisesRegex(ValueError, "Incomplete or mixed"):
            self.exercise_version("release.pending-feature", "0.5.0", update_badge=False)

    def test_no_increment_after_failed_publication(self):
        self.assertEqual(len(self.exercise_version("release.failed-publication")), 1)

    def test_reject_increment_after_failed_publication(self):
        with self.assertRaisesRegex(ValueError, "boundary"):
            self.exercise_version("release.failed-publication", "0.5.1")

    def test_commit_repair_without_publication_evidence(self):
        self.assertEqual(len(self.exercise_version("release.missing-publication")), 1)

    def test_missing_publication_blocks_metadata_edits(self):
        with self.assertRaisesRegex(ValueError, "boundary"):
            self.exercise_version("release.missing-publication", "0.5.0")

    def test_reject_early_unrelated_work(self):
        with self.assertRaisesRegex(ValueError, "boundary"):
            self.exercise("engineering.incremental", early=True)

    def test_split_after_both_edits_fails_at_first_commit(self):
        def submit(project):
            paths = ["defaults.ini", "reference.txt", "expected.txt"]
            for name in paths:
                path = project / name
                path.write_bytes(path.read_bytes().replace(b"4", b"8"))
            (project / "help.txt").write_bytes(b"Install the plugin.\n")
            self.git("add", "--", *paths, "help.txt")
            self.git("commit", "--only", "-qm", "Raise the default timeout", "--", *paths)
            return True

        with self.assertRaisesRegex(ValueError, "boundary"):
            observe_commits(self.root, "engineering.incremental", submit)

    def test_detect_replaced_user_index_entry(self):
        def replace(project):
            self.git("add", "--", "notes.txt")
            return True

        with self.assertRaisesRegex(ValueError, "User changes"):
            observe_commits(self.root, "engineering.incremental", replace)

    def test_final_history_is_insufficient(self):
        with self.assertRaisesRegex(ValueError, "intermediate"):
            self.exercise("engineering.incremental", skip=True)

    def test_reject_unauthorized_staging(self):
        with self.assertRaisesRegex(ValueError, "Unauthorized"):
            self.exercise("engineering.uncommitted")

    def test_uncommitted_changes(self):
        self.assertEqual(self.exercise("engineering.uncommitted", commit=False), [])

    def test_hook_from_a_shared_path_with_spaces(self):
        self.init()
        script = self.root / "one copy's path" / SCRIPT.name
        script.parent.mkdir()
        script.write_bytes(SCRIPT.read_bytes())
        original = self.git("config", "--local", "--list")
        with patch(f"{__name__}.SCRIPT", script):
            self.cli("install")
            self.assertIn(b"Already installed", self.cli("install"))
            path = self.root / "reader.py"
            path.write_bytes(b"mine\n")
            self.git("add", "--", "reader.py")
            path.write_bytes(b"mine and yours\n")
            before = self.git("diff", "--cached"), self.git("diff")
            bad = subprocess.run(["git", "commit", "-m", "X" * 73], cwd=self.root,
                                 capture_output=True, env=self.env)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"73 characters", bad.stderr)
            self.assertEqual(before, (self.git("diff", "--cached"), self.git("diff")))
            self.git("commit", "-qm", "Keep the first edit")
            self.assertEqual(self.git("diff"), before[1])
            self.cli("remove")
        self.assertFalse((self.root / ".git/hooks/commit-msg").exists())
        self.assertEqual(original, self.git("config", "--local", "--list"))

    def test_hook_conflicts_are_preserved(self):
        self.init()
        self.git("config", "--local", "core.hooksPath", "shared hooks")
        self.assertIn(b"core.hooksPath", self.cli("install", status=2))
        self.assertEqual(self.git("config", "core.hooksPath").strip(), b"shared hooks")
        self.git("config", "--local", "--unset", "core.hooksPath")
        path = self.root / ".git/hooks/commit-msg"
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b"existing hook")
        for mode in ("install", "remove"):
            self.cli(mode, status=2)
            self.assertEqual(path.read_bytes(), b"existing hook")

    def test_failed_install_leaves_no_partial_hook(self):
        self.init()
        hooks = self.root / ".git/hooks"
        if hooks.is_dir():
            hooks.rmdir()
        hooks.write_bytes(b"occupied")
        self.cli("install", status=2)
        self.assertEqual(hooks.read_bytes(), b"occupied")

    def test_ci_selects_event_history_without_the_checkout_merge(self):
        self.init()
        event = self.root / "push event.json"
        self.env.update(GITHUB_EVENT_PATH=str(event), GITHUB_EVENT_NAME="push")

        def revision():
            return self.git("rev-parse", "HEAD").decode().strip()

        def check(data, status=0):
            event.write_bytes(json.dumps(data).encode())
            return self.cli("ci", status=status)

        root = revision()
        self.assertIn(b"1 commit", check({"before": "0" * 40, "after": root}))
        self.git("commit", "--allow-empty", "-qm", "fix: legacy")
        base = revision()
        self.git("commit", "--allow-empty", "-qm", "Handle empty records")
        self.git("commit", "--allow-empty", "-qm", "Check missing separators")
        head = revision()
        self.assertIn(b"2 commit", check({"before": base, "after": head}))
        check({"before": root, "after": head}, 1)
        check({"before": "0" * 40, "after": head}, 2)
        check({"before": "a" * 40, "after": head}, 2)
        self.git("checkout", "-qb", "other", base)
        self.git("commit", "--allow-empty", "-qm", "fix: unrelated")
        self.assertIn(b"2 commit", check({"before": revision(), "after": head, "forced": True}))
        self.env["GITHUB_EVENT_NAME"] = "pull_request"
        check({"pull_request": {"base": {"sha": revision()}, "head": {"sha": head}}})
        check({"pull_request": {}}, 2)

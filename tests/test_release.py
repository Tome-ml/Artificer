import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
import commits
import release


class ReleaseHistory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="release history ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GH_", "GITHUB_"))}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_TERMINAL_PROMPT="0")
        environment = patch.dict(os.environ, env, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        commits.git("init", "-q", "-b", "main", "--template=")
        commits.git("config", "user.name", "Release tests")
        commits.git("config", "user.email", "release@example.invalid")

    def commit(self, message):
        commits.git("commit", "--allow-empty", "-qm", message)
        return commits.resolve("HEAD")

    def prepare(self, version):
        manifest = {"name": "artificer", "version": version}
        (self.root / "plugin.json").write_bytes(json.dumps(manifest).encode())
        commits.git("add", "--", "plugin.json")
        return self.commit("Prepare release " + version)

    def test_retry_after_failed_push_and_reject_regression(self):
        before = self.prepare("0.5.0")
        head = self.commit("Correct the fixture")
        path = self.root / "event.json"
        os.environ.update(GITHUB_ACTIONS="true", GITHUB_EVENT_NAME="push", GITHUB_JOB="publish",
                          GITHUB_REF="refs/heads/main", GITHUB_REPOSITORY=release.REPOSITORY,
                          GITHUB_EVENT_PATH=str(path), GH_TOKEN="fixture")
        event = dict(before=before, after=head, ref="refs/heads/main",
                     repository={"full_name": release.REPOSITORY})
        path.write_bytes(json.dumps(event).encode())
        release.check_push(head)
        for key, value in (("GITHUB_EVENT_NAME", "pull_request"), ("GITHUB_REF", "refs/heads/dev"),
                           ("GITHUB_REPOSITORY", "fork/Artificer"), ("GITHUB_JOB", "validate"),
                           ("GH_TOKEN", "")):
            with patch.dict(os.environ, {key: value}), self.assertRaises(ValueError):
                release.check_push(head)
        for change in (dict(after=before), dict(before="0" * 40), dict(before="a" * 40),
                       dict(ref="refs/heads/other")):
            path.write_bytes(json.dumps({**event, **change}).encode())
            with self.assertRaises(ValueError):
                release.check_push(head)
        older = self.prepare("0.4.0")
        path.write_bytes(json.dumps(dict(event, before=head, after=older)).encode())
        with self.assertRaisesRegex(ValueError, "regression"):
            release.check_push(older)

    def test_first_parent_across_pushes(self):
        base = self.commit("Add published behavior")
        self.commit("Introduce usage accounting for agent evaluations")
        self.commit("Prepare release 1.1.0")
        commits.git("switch", "-qc", "topic")
        side = self.commit("Add private implementation detail")
        commits.git("switch", "-q", "main")
        commits.git("merge", "--no-ff", "-qm",
                    "Merge pull request #8 from topic\n\nfix(ci): Correct Windows paths", "topic")
        self.commit("Add independent evaluation sessions (#9)")
        self.commit("Correct Windows paths.")
        message = ("Preserve loadState in v2.4.1\n\nResearch: Compare two cohorts\n"
                   "Breaking-Change: Remove the legacy flag\nCo-authored-by: A <a@b.c>")
        self.assertTrue(commits.check(message, "metadata"))
        self.commit(message)
        tip = self.commit("Evaluate prompt selection accuracy")
        self.assertEqual(release.release_notes(tip, "v1.1.0", ("v1.0.0", base)),
                         "## Added\n- Introduce usage accounting for agent evaluations\n"
                         "- Add independent evaluation sessions\n\n"
                         "## Changed\n- Preserve loadState in v2.4.1\n\n"
                         "## Fixed\n- Correct Windows paths\n\n"
                         "## Research\n- Compare two cohorts\n- Evaluate prompt selection accuracy"
                         "\n\n## Breaking Changes\n- Remove the legacy flag")
        with self.assertRaisesRegex(ValueError, "first-parent"):
            release.release_notes(tip, "v1.1.0", ("v1.0.0", side))

    def test_empty_ranges_and_missing_history(self):
        base = self.commit("Prepare release 1.0.0")
        self.assertEqual(release.release_notes(base, "v1.0.0"), "")
        tip = self.commit("chore: bump version to 1.0.1")
        self.assertEqual(release.release_notes(tip, "v1.0.1", ("v1.0.0", base)),
                         "[Full comparison](https://github.com/Tome-ml/Artificer/compare/"
                         "v1.0.0...v1.0.1)")
        commits.git("clone", "-q", "--depth=1", self.root.as_uri(), "clone")
        os.chdir("clone")
        with self.assertRaisesRegex(ValueError, "full history"):
            release.release_notes(tip, "v1.0.1")

    def test_historical_subjects_and_duplicates(self):
        log = ("feat(api): Export SDK (#2)\0Export sdk.\0Fix parser\0"
               "Merge pull request #3 from a\n\nFix parser (#3)\0"
               "Update research links\0test: Check the CLI\0"
               'Revert "Fix parser"\n\nThis reverts commit abc.\0'
               "revert: Restore the default\0Repair missing files\0"
               "refactor!: Export SDK\0Change defaults\n\nBREAKING CHANGE: Remove V1\0"
               "Merge branch 'main'\0style: Spaces\0Format code\0fixup! Fix parser\0"
               "Merge pull request #4 from b\0\0fix: \0Bad\x01subject")
        self.assertEqual(release.notes(log),
                         "## Changed\n- Update research links\n- Check the CLI\n"
                         '- Revert "Fix parser"\n- Revert Restore the default\n- Change defaults'
                         "\n\n## Fixed\n- Fix parser\n- Repair missing files\n\n"
                         "## Breaking Changes\n- Export SDK\n- Remove V1")

    def test_subjects_remain_data(self):
        self.assertEqual(release.notes("Add $(cmd) <img> [link](url) @team\n\n## Fake"),
                         "## Added\n" r"- Add $(cmd) &lt;img&gt; \[link\](url) &#64;team")

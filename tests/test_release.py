import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "scripts"))
import commits
import release


class GitProject(unittest.TestCase):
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


class ReleaseHistory(GitProject):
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

    def test_release_automation_and_meaningful_tooling(self):
        log = ("Bump version from 1.0.0 to 1.1.0\0Prepare Artificer release 1.1.0\0"
               "chore: release v1.1.0 [skip ci]\0Merge request !123\0"
               "Changed: Preserve HTTP (#8) [CI skip]\0Preserve HTTP.\0"
               "chore: Update build tooling\0Update SDK from 1.0.0 to 1.1.0\0"
               "Fixed: Handle C++ symbols")
        self.assertEqual(release.notes(log), "## Changed\n- Preserve HTTP\n- Update build tooling"
                         "\n- Update SDK from 1.0.0 to 1.1.0\n\n## Fixed\n- Handle C++ symbols")

    @patch("release.subprocess.check_output")
    def test_github_pagination_and_request_data(self, command):
        command.return_value = b'[[], [{"id": 23}]]'
        self.assertEqual(release.api("releases", pages=True), [{"id": 23}])
        self.assertIn("--paginate", command.call_args.args[0])
        for response in (b"[]", b"{}", b"[{}]", b"invalid"):
            command.return_value = response
            with self.assertRaises(ValueError):
                release.api("releases", pages=True)
        data = {"body": "$(cmd)\n--flag"}
        command.return_value = b'{"id": 4}'
        release.api("releases", method="POST", data=data)
        self.assertEqual(json.loads(command.call_args.kwargs["input"]), data)
        self.assertNotIn("$(cmd)", str(command.call_args.args))
        release.api("releases/4/assets", method="POST", upload=Path("dist/test.zip"))
        self.assertIn("https://uploads.github.com/repos/Tome-ml/Artificer/"
                      "releases/4/assets?name=test.zip", command.call_args.args[0])


class Publication(GitProject):
    def setUp(self):
        super().setUp()
        base = self.prepare("0.9.0")
        self.prepare("0.10.0")
        self.head = self.main = self.commit("Fix offline installation")
        self.tags = {"v0.9.0": base, "historical": base}
        self.records = [
            dict(tag_name="v0.9.0", draft=False, prerelease=False, published_at="2026-01-01",
                 target_commitish=base),
            dict(tag_name="v2.0.0-rc.1", draft=False, prerelease=True),
            dict(tag_name="v2.0.0", draft=True, prerelease=False),
        ]
        self.uploads = []
        self.writes = []
        self.fail_upload = False
        self.assets = {}
        Path("dist").mkdir()
        for suffix in (".zip", ".zip.sha256"):
            path = Path("dist") / ("artificer-0.10.0" + suffix)
            path.write_bytes(suffix.encode())
            digest = hashlib.sha256(suffix.encode()).hexdigest()
            self.assets[path.name] = dict(size=path.stat().st_size, digest="sha256:" + digest)
        self.build = dict(commit=self.head, version="0.10.0", assets=self.assets)
        mock = patch.object(release, "api", self.api)
        mock.start()
        self.addCleanup(mock.stop)

    def api(self, resource, *, method="GET", data=None, upload=None, pages=False):
        if method == "GET":
            if resource == "git/ref/heads/main":
                return {"object": {"sha": self.main}}
            if resource == "releases/7":
                return self.records[-1].copy()
            self.assertTrue(pages)
            if resource == "tags":
                return [dict(name=k, commit={"sha": v}) for k, v in self.tags.items()]
            if resource == "releases":
                return [item.copy() for item in self.records]
            self.assertEqual(resource, "releases/7/assets")
            return self.uploads.copy()
        if upload:
            self.assertEqual((method, resource), ("POST", "releases/7/assets"))
            self.assertTrue(self.records[-1]["draft"])
            if self.fail_upload and self.uploads:
                raise OSError("interrupted")
            self.writes.append(upload.name)
            item = dict(name=upload.name, state="uploaded", size=upload.stat().st_size,
                        digest="sha256:" + hashlib.sha256(upload.read_bytes()).hexdigest())
            self.uploads.append(item)
            return item
        self.writes.append(method)
        if method == "POST":
            self.assertEqual(resource, "releases")
            self.assertTrue(data["draft"])
            self.records.append(dict(data, id=7, author={"login": "github-actions[bot]"}))
        else:
            self.assertEqual((method, resource), ("PATCH", "releases/7"))
            self.assertEqual(data, {"draft": False, "make_latest": "true"})
            self.records[-1].update(draft=False, published_at="2026-01-02")
            self.tags["v0.10.0"] = self.head
        return self.records[-1].copy()

    def interrupt(self):
        self.fail_upload = True
        with self.assertRaisesRegex(OSError, "interrupted"):
            release.publish(self.build)
        self.fail_upload = False
        self.assertTrue(self.records[-1]["draft"])
        self.assertNotIn("v0.10.0", self.tags)

    def test_resume_then_keep_public_release_unchanged(self):
        self.interrupt()
        draft = self.records[-1]
        self.assertEqual(draft["name"], "v0.10.0")
        self.assertEqual(draft["target_commitish"], self.head)
        self.assertEqual(draft["body"], "## Fixed\n- Fix offline installation")
        draft["body"] = draft["body"].replace("\n", "\r\n")
        release.publish(self.build)
        self.assertFalse(draft["draft"])
        self.assertEqual(self.tags["v0.10.0"], self.head)
        release.publish(self.build)
        self.main = self.commit("Clarify installation")
        release.publish(dict(self.build, commit=self.main))
        self.assertEqual(self.writes, ["POST", *self.assets, "PATCH"])
        self.uploads.pop()
        with self.assertRaisesRegex(ValueError, "Missing"):
            release.publish(self.build)
        self.assertEqual(self.writes.count("PATCH"), 1)

    def test_initial_publication(self):
        self.records.clear()
        release.publish(self.build)
        self.assertEqual(self.writes, ["POST", *self.assets, "PATCH"])

    def test_conflicting_drafts_and_uploads(self):
        self.interrupt()
        for field, value in (("body", "edited"), ("name", "wrong"), ("author", {"login": "me"}),
                             ("target_commitish", "b" * 40), ("prerelease", True)):
            with self.subTest(field=field), patch.dict(self.records[-1], {field: value}):
                with self.assertRaises(ValueError):
                    release.publish(self.build)
        for field, value in (("name", "unknown"), ("size", 0), ("state", "starter"),
                             ("digest", "sha256:" + "0" * 64)):
            with self.subTest(field=field), patch.dict(self.uploads[0], {field: value}):
                with self.assertRaisesRegex(ValueError, "asset"):
                    release.publish(self.build)
        self.uploads.append(self.uploads[0])
        with self.assertRaisesRegex(ValueError, "asset"):
            release.publish(self.build)
        self.assertEqual(self.writes, ["POST", next(iter(self.assets))])

    def test_reject_unverified_history_and_tag_collisions(self):
        for target in ("a" * 40, self.head):
            with patch.dict(self.tags, {"v0.10.0": target}), self.assertRaises(ValueError):
                release.publish(self.build)
        with patch.dict(self.records[0], target_commitish=self.head), self.assertRaises(ValueError):
            release.publish(self.build)
        for target in ("b" * 40, self.head):
            with patch.dict(self.records[0], target_commitish=target):
                with patch.dict(self.tags, {"v0.9.0": target}), self.assertRaises(ValueError):
                    release.publish(self.build)
        self.records.append(self.records[0])
        with self.assertRaises(ValueError):
            release.publish(self.build)
        self.records.pop()
        with self.assertRaisesRegex(ValueError, "Superseded"):
            release.publish(dict(self.build, version="0.8.0"))
        self.main = self.commit("Advance main")
        with self.assertRaisesRegex(ValueError, "Stale"):
            release.publish(self.build)
        self.assertFalse(self.writes)

    def test_insufficient_permissions_and_failed_lookups(self):
        for blocked in ("tags", "releases", "git/ref/heads/main", "POST"):
            def denied(resource, **kwargs):
                if resource == blocked or kwargs.get("method") == blocked:
                    raise subprocess.CalledProcessError(1, "gh")
                return self.api(resource, **kwargs)

            with patch.object(release, "api", denied):
                with self.assertRaises(subprocess.CalledProcessError):
                    release.publish(self.build)
        self.assertFalse(self.writes)

    def test_concurrent_change_blocks_publication(self):
        self.interrupt()
        for change in ("tag", "main", "draft", "asset", "newer"):
            def race(resource, **kwargs):
                result = self.api(resource, **kwargs)
                if kwargs.get("upload"):
                    if change == "tag":
                        self.tags["v0.10.0"] = self.head
                    elif change == "main":
                        self.main = "a" * 40
                    elif change == "draft":
                        self.records[-1]["id"] = 8
                    elif change == "asset":
                        self.uploads.pop()
                    else:
                        self.tags["v1.0.0"] = self.head
                        self.records.append(dict(self.records[0], tag_name="v1.0.0",
                                                 target_commitish=self.head))
                return result

            with self.subTest(change=change), patch.dict(self.tags), patch.dict(self.records[-1]):
                with patch.object(release, "api", race), self.assertRaises(ValueError):
                    release.publish(self.build)
                self.main = self.head
                del self.uploads[1:]
        self.assertNotIn("PATCH", self.writes)

    def test_check_public_tag_and_assets_after_publication(self):
        for change in ("tag", "asset"):
            def race(resource, **kwargs):
                result = self.api(resource, **kwargs)
                if kwargs.get("method") == "PATCH":
                    if change == "tag":
                        self.tags["v0.10.0"] = "b" * 40
                    else:
                        self.uploads.pop()
                return result

            with patch.dict(self.tags), patch.object(release, "api", race):
                with self.assertRaises(ValueError):
                    release.publish(self.build)
            self.records.pop()
            self.uploads.clear()
        self.assertEqual(self.writes.count("PATCH"), 2)

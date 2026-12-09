"""Test pre-tag fences with a local Git object and simulated remote state."""

from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from release import github_release_tag as tagging


SOURCE = "a" * 40
TREE = "b" * 40
TAG = "v0.1.11"
OBJECT = "c" * 40


class GitHubReleaseTagTests(unittest.TestCase):
    def test_local_annotation_is_an_object_without_a_tag_ref(self):
        def git(root, *args):
            return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            git(root, "init", "-q")
            git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-q", "--allow-empty", "-m", "fixture")
            source = git(root, "rev-parse", "HEAD")
            annotation = tagging.tag_annotation(b"test scope", b"test signature")
            object_id = tagging.local_tag_object(root, {"source_commit": source, "tag": TAG}, annotation,
                                                  datetime(2026, 12, 1, tzinfo=timezone.utc))
            self.assertEqual(git(root, "cat-file", "-t", object_id), "tag")
            self.assertTrue(git(root, "cat-file", "-p", object_id).endswith(annotation.strip()))
            self.assertEqual(git(root, "tag", "--list"), "")
            remote = root / "test-remote.git"
            git(root, "init", "--bare", "-q", str(remote))
            proposed = git(root, "push", "--dry-run", "--porcelain", "--no-follow-tags",
                           str(remote), f"{object_id}:refs/tags/{TAG}")
            self.assertTrue(any(line.startswith("*\t") and line.endswith("\t[new tag]")
                                for line in proposed.splitlines()))
            self.assertEqual(git(remote, "tag", "--list"), "")

    def test_grant_and_supplier_fences_precede_only_one_push_and_readback(self):
        api, push = Mock(), Mock()
        scope = {"source_commit": SOURCE, "source_tree": TREE, "tag": TAG}
        grant = b"approval", b"signature"
        review = {"run_id": 71}
        ref = f"refs/tags/{TAG}"
        actual = {"ref": ref, "object": {"sha": OBJECT, "type": "tag"}}
        annotated = {"tag": TAG, "sha": OBJECT, "message": tagging.tag_annotation(*grant),
                     "object": {"type": "commit", "sha": SOURCE}}
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            evidence = root / "tag.json"
            with patch.object(tagging, "authorize", return_value="d" * 64) as authorize, \
                    patch.object(tagging, "recheck_scope") as recheck, \
                    patch.object(tagging, "local_tag_object", return_value=OBJECT) as local, \
                    patch.object(tagging, "read_tag", return_value=(actual, annotated)) as read:
                authorize.side_effect = ValueError("not authorized")
                with self.assertRaisesRegex(ValueError, "not authorized"):
                    tagging.create_tag(api, root, scope, grant, review, evidence, "app-fixture", push=push)
                local.assert_not_called()
                push.assert_not_called()
                authorize.side_effect = None
                recheck.side_effect = ValueError("supplier expired")
                with self.assertRaisesRegex(ValueError, "supplier expired"):
                    tagging.create_tag(api, root, scope, grant, review, evidence, "app-fixture", push=push)
                push.assert_not_called()
                recheck.side_effect = None
                tagging.create_tag(api, root, scope, grant, review, evidence, "app-fixture", push=push)
                push.assert_called_once_with(root, ref, OBJECT, "app-fixture")
                read.assert_called_once_with(api, TAG, OBJECT)
                self.assertEqual(json.loads(evidence.read_bytes())["status"], "tag-created-and-read-back")
                read.return_value = (dict(actual, object={"sha": "f" * 40, "type": "tag"}), annotated)
                with self.assertRaisesRegex(ValueError, "approved annotation"):
                    tagging.create_tag(api, root, scope, grant, review, evidence, "app-fixture", push=push)
                self.assertEqual(json.loads(evidence.read_bytes())["status"], "tag-push-outcome-unconfirmed")

    def test_push_never_forces_refs_or_accepts_an_existing_tag_as_new(self):
        with patch.object(tagging.subprocess, "run", return_value=Mock(returncode=0, stdout=b"=	up to date")) as git:
            with self.assertRaisesRegex(ValueError, "did not confirm a new tag"):
                tagging.push_ref(Path("."), f"refs/tags/{TAG}", OBJECT, "app-fixture")
            command = git.call_args.args[0]
            self.assertNotIn("--force", command)
            self.assertIn("--no-follow-tags", command)
            self.assertNotIn("app-fixture", " ".join(command))
            self.assertEqual(command[-1], f"{OBJECT}:refs/tags/{TAG}")

    def test_ref_readback_retries_only_temporary_absence(self):
        api = Mock()
        missing = HTTPError("https://api.github.com/", 404, "Not ready", {}, BytesIO())
        api.read.side_effect = [missing, {"ref": "ok"}, {"tag": TAG}]
        with patch.object(tagging.time, "sleep") as wait:
            self.assertEqual(tagging.read_tag(api, TAG, OBJECT), ({"ref": "ok"}, {"tag": TAG}))
            wait.assert_called_once_with(1)

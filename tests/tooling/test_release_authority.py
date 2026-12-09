import hashlib
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from tools.release import release_authority as authority
from tools.release import release_authority_probe as probe


class ProtectedGitHubReviewTest(unittest.TestCase):
    def test_exact_run_requires_explicit_owner_environment_approval(self):
        api = Mock()
        source = "a" * 40
        env = {"id": 12, "name": authority.GITHUB_PUBLICATION_ENVIRONMENT}
        rule = {"type": "required_reviewers", "prevent_self_review": False,
                "reviewers": [{"type": "User", "reviewer": {"id": 10}}]}
        owner = {"id": 10, "login": authority.REPOSITORY.split("/")[0], "type": "User"}
        run = {"id": 3, "run_attempt": 1, "event": "workflow_dispatch", "head_branch": "main", "head_sha": source,
               "path": authority.GITHUB_PUBLICATION_WORKFLOW,
               "repository": {"full_name": authority.REPOSITORY, "owner": owner},
               "head_repository": {"full_name": authority.REPOSITORY}, "actor": {"id": 10},
               "triggering_actor": {"id": 10}}
        approved = {"environments": [env], "state": "approved", "user": {"id": 10}}
        rows = {"actions/runs/3/attempts/1": run,
                f"environments/{authority.GITHUB_PUBLICATION_ENVIRONMENT}": dict(env, protection_rules=[rule]),
                "actions/runs/3/approvals": [approved]}
        api.read.side_effect = rows.__getitem__
        self.assertEqual(authority.github_publication_review(api, 3, source)["reviewer_ids"], [10])
        with self.assertRaisesRegex(ValueError, "already has a protected GitHub approval"):
            probe.probe_unreviewed(api, 3, source)
        rows["actions/runs/3/approvals"] = []
        self.assertEqual(probe.probe_unreviewed(api, 3, source), {
            "status": "rejected-before-environment-review", "run_id": 3,
            "run_attempt": 1, "source_commit": source,
        })
        with self.assertRaisesRegex(ValueError, "another workflow or source"):
            probe.probe_unreviewed(api, 3, "b" * 40)
        rows["actions/runs/3/approvals"] = [approved]
        with self.assertRaisesRegex(ValueError, "another workflow"):
            authority.github_publication_review(api, 3, source, workflow=authority.FIREBASE_PUBLICATION_WORKFLOW)
        run["path"] = authority.FIREBASE_PUBLICATION_WORKFLOW
        self.assertEqual(authority.github_publication_review(
            api, 3, source, workflow=authority.FIREBASE_PUBLICATION_WORKFLOW)["reviewer_ids"], [10])
        run["path"] = authority.GITHUB_PUBLICATION_WORKFLOW
        for history in ([], [dict(approved, user={"id": 8})],
                        [dict(approved, user={"id": 11})],
                        [dict(approved, environments=[dict(env, id=13)])],
                        [approved, dict(approved, state="rejected")]):
            with self.subTest(history=history):
                rows["actions/runs/3/approvals"] = history
                with self.assertRaises(ValueError):
                    authority.github_publication_review(api, 3, source)
        rows["actions/runs/3/approvals"] = [approved]
        rule["prevent_self_review"] = True
        with self.assertRaisesRegex(ValueError, "must require explicit review"):
            authority.github_publication_review(api, 3, source)
        rule["prevent_self_review"] = False
        rule["reviewers"].append({"type": "User", "reviewer": {"id": 11}})
        with self.assertRaisesRegex(ValueError, "only the repository owner"):
            authority.github_publication_review(api, 3, source)
        rule["reviewers"].pop()
        signing_env = {"id": 13, "name": authority.MACOS_SIGNING_ENVIRONMENT}
        rows[f"environments/{authority.MACOS_SIGNING_ENVIRONMENT}"] = dict(signing_env, protection_rules=[rule])
        run.update(path=authority.MACOS_SIGNING_WORKFLOW, event="push")
        with self.assertRaisesRegex(ValueError, "No protected GitHub approval"):
            authority.github_macos_signing_review(api, 3, source)
        rows["actions/runs/3/approvals"] = [dict(approved, environments=[signing_env])]
        self.assertEqual(authority.github_macos_signing_review(api, 3, source)["environment_id"], 13)
        run["run_attempt"] = 2
        with self.assertRaisesRegex(ValueError, "another workflow or source"):
            authority.github_macos_signing_review(api, 3, source)


@unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH release verifier unavailable")
class ReleaseAuthorityTest(unittest.TestCase):
    def test_probe_uses_the_review_and_real_signature_verifier_for_both_stages(self):
        source, tree = "a" * 40, "b" * 40
        api = Mock()
        api.read.return_value = {"sha": source, "tree": {"sha": tree}}
        review = {"run_id": 123, "run_attempt": 1, "environment_id": 9, "reviewer_ids": [10]}
        now = datetime(2026, 12, 9, 10, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            key = root / "fixture"
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
                           check=True, capture_output=True)
            (root / "allowed-signers").write_text(
                "little-leaf-release " + key.with_suffix(".pub").read_text(), encoding="ascii")
            with (patch.object(authority, "__file__", str(root / "release_authority.py")),
                  patch.object(probe, "github_publication_review", return_value=review) as authenticate):
                for stage in sorted(authority.STAGES):
                    scope = probe.probe_scope(api, source, stage)
                    self.assertEqual(scope["source_tree"], tree)
                    raw = authority.canonical({"schema": authority.SCHEMA, "repository": authority.REPOSITORY,
                                               "stage": stage, "scope": scope, "issued_at": "2026-12-09T10:00:00Z",
                                               "expires_at": "2026-12-09T11:00:00Z"})
                    signature = subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", f"little-leaf-{stage}-v1"],
                                               input=raw, capture_output=True, check=True).stdout
                    result = probe.probe(api, 123, source, stage, raw, signature, now=now)
                    self.assertEqual(result["positive_grant_sha256"], hashlib.sha256(raw).hexdigest())
                    self.assertEqual(result["protected_review"], review)
                    self.assertEqual(set(result["rejected_cases"]), {
                        "missing-signature", "wrong-source", "wrong-scope", "wrong-stage",
                        "modified-signed-payload", "at-expiry"})
                    authenticate.assert_called_with(api, 123, source)
                authenticate.side_effect = ValueError("No protected review")
                api.read.reset_mock()
                with self.assertRaisesRegex(ValueError, "No protected review"):
                    probe.probe(api, 123, source, stage, raw, signature, now=now)
                api.read.assert_not_called()

    def test_exact_scope_and_signer_are_independent_of_candidate_input(self):
        scope = {"operation": "create-unified-tag", "destinations": ["test"], "attempt": 1}
        envelope = {
            "schema": authority.SCHEMA, "repository": authority.REPOSITORY,
            "stage": "pre-tag", "scope": scope,
            "issued_at": "2026-12-09T10:00:00Z", "expires_at": "2026-12-09T11:00:00Z",
        }
        raw = authority.canonical(envelope)
        now = datetime(2026, 12, 9, 10, 30, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            key = root / "owner"
            other = root / "candidate"
            for path in (key, other):
                subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(path)],
                               check=True, capture_output=True)
            policy = root / "allowed-signers"
            policy.write_text("little-leaf-release " + key.with_suffix(".pub").read_text(),
                              encoding="ascii")

            def sign(signer, namespace, payload=raw):
                return subprocess.run(
                    ["ssh-keygen", "-Y", "sign", "-f", str(signer), "-n", namespace],
                    input=payload, capture_output=True, check=True,
                ).stdout

            genuine = sign(key, "little-leaf-pre-tag-v1")
            with patch.object(authority, "__file__", str(root / "release_authority.py")):
                def verify(candidate=genuine, payload=raw, expected=scope, at=now, stage="pre-tag"):
                    return authority.authorize(payload, candidate, expected_scope=expected, now=at, stage=stage)

                self.assertEqual(verify(), hashlib.sha256(raw).hexdigest())
                for case, change in {
                    "candidate signer": {"candidate": sign(other, "little-leaf-pre-tag-v1")},
                    "other namespace": {"candidate": sign(key, "little-leaf-publish-v1")},
                    "other operation": {"expected": dict(scope, operation="publish")},
                    "other attempt": {"expected": dict(scope, attempt=True)},
                    "other stage": {"stage": "publish"},
                    "stale": {"at": now.replace(hour=11)},
                    "duplicate": {"payload": raw.replace(b'{"expires_at"', b'{"stage":"pre-tag","expires_at"', 1)},
                }.items():
                    with self.subTest(case=case), self.assertRaises(ValueError):
                        verify(**change)
                publish_scope = {"operation": "attach", "expected_asset_id": None, "tag_object": "0" * 40}
                publish_raw = authority.canonical(dict(envelope, stage="publish", scope=publish_scope))
                published = sign(key, "little-leaf-publish-v1", publish_raw)
                self.assertEqual(verify(candidate=published, payload=publish_raw, expected=publish_scope,
                                        stage="publish"), hashlib.sha256(publish_raw).hexdigest())
                with self.assertRaisesRegex(ValueError, "invalid or untrusted"):
                    verify(candidate=sign(other, "little-leaf-publish-v1", publish_raw),
                           payload=publish_raw, expected=publish_scope, stage="publish")
                policy.unlink()
                with self.assertRaisesRegex(ValueError, "policy is unavailable"):
                    verify()

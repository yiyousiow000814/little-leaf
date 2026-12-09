import hashlib
from datetime import datetime, timezone
import unittest
from unittest.mock import Mock

from tools.release import release_authority as authority
from tools.release import release_authority_probe as probe


SOURCE = "a" * 40
TREE = "b" * 40
OWNER = {"id": 10, "login": authority.REPOSITORY.split("/")[0], "type": "User"}
NOW = datetime(2026, 12, 9, 10, 30, tzinfo=timezone.utc)


def attempt(run_id, workflow=authority.GITHUB_PUBLICATION_WORKFLOW):
    return {
        "id": run_id, "run_attempt": 1, "event": "workflow_dispatch",
        "head_branch": "main", "head_sha": SOURCE, "path": workflow,
        "repository": {"full_name": authority.REPOSITORY, "owner": OWNER},
        "head_repository": {"full_name": authority.REPOSITORY},
        "actor": OWNER, "triggering_actor": OWNER,
        "created_at": "2026-12-09T10:10:00Z", "status": "completed", "conclusion": "success",
    }


class ProtectedGitHubReviewTest(unittest.TestCase):
    def test_exact_dispatch_requires_the_authenticated_owner_but_is_not_approval(self):
        api = Mock()
        run = attempt(3)
        rows = {"actions/runs/3/attempts/1": run}
        api.read.side_effect = rows.__getitem__
        self.assertEqual(authority.github_publication_review(api, 3, SOURCE)["reviewer_ids"], [10])
        self.assertEqual(probe.probe_unreviewed(api, 3, SOURCE), {
            "status": "rejected-without-owner-approval-record", "run_id": 3,
            "run_attempt": 1, "source_commit": SOURCE,
        })
        for change in ({"head_sha": TREE}, {"run_attempt": 2}, {"head_branch": "candidate"},
                       {"actor": {"id": 9, "type": "User"}}, {"triggering_actor": {"id": 10, "type": "Bot"}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                rows["actions/runs/3/attempts/1"] = dict(run, **change)
                authority.github_publication_review(api, 3, SOURCE)

    def test_macos_signing_still_requires_real_environment_approval(self):
        api = Mock()
        env = {"id": 13, "name": authority.MACOS_SIGNING_ENVIRONMENT}
        rule = {"type": "required_reviewers", "prevent_self_review": False,
                "reviewers": [{"type": "User", "reviewer": OWNER}]}
        run = dict(attempt(3, authority.MACOS_SIGNING_WORKFLOW), event="push")
        approved = {"environments": [env], "state": "approved", "user": OWNER}
        rows = {"actions/runs/3/attempts/1": run,
                f"environments/{authority.MACOS_SIGNING_ENVIRONMENT}": dict(env, protection_rules=[rule]),
                "actions/runs/3/approvals": []}
        api.read.side_effect = rows.__getitem__
        with self.assertRaisesRegex(ValueError, "No protected GitHub approval"):
            authority.github_macos_signing_review(api, 3, SOURCE)
        rows["actions/runs/3/approvals"] = [approved]
        self.assertEqual(authority.github_macos_signing_review(api, 3, SOURCE)["environment_id"], 13)
        for history in ([dict(approved, user={"id": 11})],
                        [dict(approved, environments=[dict(env, id=99)])],
                        [approved, dict(approved, state="rejected")]):
            with self.subTest(history=history), self.assertRaises(ValueError):
                rows["actions/runs/3/approvals"] = history
                authority.github_macos_signing_review(api, 3, SOURCE)


class ReleaseAuthorityTest(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.record = attempt(9, authority.OWNER_APPROVAL_WORKFLOW)
        self.job = {"name": authority.APPROVAL_JOB, "run_id": 9, "run_attempt": 1,
                    "conclusion": "success", "completed_at": "2026-12-09T10:10:25Z"}
        self.rows = {
            f"git/commits/{SOURCE}": {"sha": SOURCE, "tree": {"sha": TREE}},
            "actions/runs/3/attempts/1": attempt(3),
            "actions/runs/9/attempts/1": self.record,
            "actions/runs/9/attempts/1/jobs": {"total_count": 1, "jobs": [self.job]},
        }
        self.api.read.side_effect = self.rows.__getitem__

    def grant(self, stage, scope):
        raw = authority.canonical({
            "schema": authority.SCHEMA, "repository": authority.REPOSITORY,
            "stage": stage, "scope": scope,
            "issued_at": "2026-12-09T10:00:00Z", "expires_at": "2026-12-09T11:00:00Z",
        })
        self.record["display_title"] = authority.APPROVAL_TITLE + hashlib.sha256(raw).hexdigest()
        return raw

    def test_probe_uses_authenticated_github_run_and_rejects_conflicts_for_both_stages(self):
        for stage in sorted(authority.STAGES):
            with self.subTest(stage=stage):
                scope = probe.probe_scope(self.api, SOURCE, stage)
                self.assertEqual(scope["source_tree"], TREE)
                raw = self.grant(stage, scope)
                result = probe.probe(self.api, 3, SOURCE, stage, raw, b"9", now=NOW)
                self.assertEqual(result["positive_grant_sha256"], hashlib.sha256(raw).hexdigest())
                self.assertEqual(result["approval_run_id"], 9)
                self.assertEqual(set(result["rejected_cases"]), {
                    "missing-approval", "dispatch-is-not-approval", "wrong-source", "wrong-scope",
                    "wrong-stage", "conflicting-digest", "at-expiry",
                })

    def test_github_record_must_match_owner_workflow_digest_job_and_time_window(self):
        scope = {"operation": "attach", "expected_asset_id": None, "tag_object": "0" * 40}
        raw = self.grant("publish", scope)

        def verify(payload=raw, reference=b"9"):
            return authority.authorize(payload, reference, stage="publish", expected_scope=scope, now=NOW, api=self.api)

        self.assertEqual(verify(), hashlib.sha256(raw).hexdigest())
        for changed in (
            {"display_title": authority.APPROVAL_TITLE + "0" * 64}, {"status": "in_progress"},
            {"conclusion": "cancelled"}, {"head_branch": "candidate"}, {"run_attempt": 2},
            {"actor": {"id": 12, "type": "User"}}, {"triggering_actor": {"id": 12, "type": "Bot"}},
            {"created_at": "2026-12-09T09:59:00Z"}, {"path": authority.GITHUB_PUBLICATION_WORKFLOW},
        ):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.rows["actions/runs/9/attempts/1"] = dict(self.record, **changed)
                verify()
        self.rows["actions/runs/9/attempts/1"] = self.record

        for changed in ({"conclusion": "skipped"}, {"run_attempt": 2}, {"run_id": 8},
                        {"name": "CI passed"}, {"completed_at": "2026-12-09T10:31:00Z"}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                self.rows["actions/runs/9/attempts/1/jobs"]["jobs"] = [dict(self.job, **changed)]
                verify()

        with self.assertRaisesRegex(ValueError, "invalid GitHub approval run reference"):
            verify(reference=b"legacy-signature")
        with self.assertRaisesRegex(ValueError, "canonical JSON"):
            verify(payload=raw.replace(b'{"expires_at"', b'{"stage":"publish","expires_at"', 1))

    def test_annotation_rechecks_github_tag_push_actor_and_approval(self):
        tag = "v0.1.11"
        object_id = "c" * 40
        scope = {"operation": "create-unified-tag", "channel": "stable", "tag": tag, "source_commit": SOURCE}
        raw = self.grant("pre-tag", scope)
        self.rows[f"git/tags/{object_id}"] = {
            "sha": object_id, "tag": tag, "object": {"type": "commit", "sha": SOURCE},
            "message": authority.tag_annotation(raw, b"9"),
        }
        push = dict(attempt(20), event="push", created_at="2026-12-09T10:20:00Z")
        self.assertEqual(authority.signed_tag_scope(self.api, object_id, tag, SOURCE, push)[0], scope)
        with self.assertRaisesRegex(ValueError, "owner request"):
            authority.signed_tag_scope(self.api, object_id, tag, SOURCE,
                                       dict(push, actor={"id": 12, "type": "User"}))

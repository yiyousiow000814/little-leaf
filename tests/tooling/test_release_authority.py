import hashlib
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.release import release_authority as authority


@unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH release verifier unavailable")
class ReleaseAuthorityTest(unittest.TestCase):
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
            policy = root / "allowed-signers-pre-tag"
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
                policy.with_name("allowed-signers-publish").write_text(
                    "little-leaf-release " + other.with_suffix(".pub").read_text(), encoding="ascii")
                publish_scope = {"operation": "attach", "expected_asset_id": None, "tag_object": "0" * 40}
                publish_raw = authority.canonical(dict(envelope, stage="publish", scope=publish_scope))
                published = sign(other, "little-leaf-publish-v1", publish_raw)
                self.assertEqual(verify(candidate=published, payload=publish_raw, expected=publish_scope,
                                        stage="publish"), hashlib.sha256(publish_raw).hexdigest())
                with self.assertRaisesRegex(ValueError, "invalid or untrusted"):
                    verify(candidate=sign(key, "little-leaf-publish-v1", publish_raw),
                           payload=publish_raw, expected=publish_scope, stage="publish")
                policy.unlink()
                with self.assertRaisesRegex(ValueError, "policy is unavailable"):
                    verify()

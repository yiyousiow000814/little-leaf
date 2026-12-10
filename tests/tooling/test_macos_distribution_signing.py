"""Test signing orchestration without contacting Apple or loading credentials."""

import base64
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from qualification import macos_arm64_smoke as smoke
from qualification import macos_distribution_signing as signing


class MacosDistributionTests(unittest.TestCase):
    def test_notary_submission_uses_one_known_id_and_distinct_final_zip(self):
        submission_id = "12345678-9abc-def0-1234-56789abcdef0"
        initial = b"synthetic-notary-submission"
        initial_hash = hashlib.sha256(initial).hexdigest()
        calls = []

        def tool(*args, **_kwargs):
            calls.append(args)
            if args[0] == "/usr/bin/ditto":
                Path(args[-1]).write_bytes(initial if Path(args[-1]).name == "notary-submission.zip" else b"stapled")
            if args[:2] == ("/usr/bin/xcrun", "notarytool"):
                operation = args[2]
                if operation == "submit":
                    self.assertNotIn("--wait", args)
                    return json.dumps({"id": submission_id})
                self.assertEqual(args[3], submission_id)
                if operation == "wait":
                    return json.dumps({"id": submission_id, "status": "Accepted"})
                if operation == "log":
                    return json.dumps({"jobId": submission_id, "status": "Accepted", "sha256": initial_hash, "issues": []})
            return ""

        with tempfile.TemporaryDirectory() as scratch, patch.object(smoke, "command", side_effect=tool), \
                patch.object(smoke, "verify_developer_id"):
            root = Path(scratch)
            keychain = root / "test.keychain-db"
            archive, evidence = smoke.notarize_archive(root / "app", root, "CERT", "TEAM", "profile",
                                                       keychain=keychain)
            self.assertEqual(archive.read_bytes(), b"stapled")
            self.assertEqual(evidence["notary_submission_sha256"], initial_hash)
            self.assertEqual(evidence["notary_submission_id"], submission_id)
            notary = [args for args in calls if args[:2] == ("/usr/bin/xcrun", "notarytool")]
            self.assertEqual([args[2] for args in notary], ["submit", "wait", "log"])
            for args in notary:
                self.assertEqual(args[args.index("--keychain") + 1], keychain)

    def test_keychain_tool_error_does_not_expose_arguments_or_output(self):
        result = Mock(returncode=1, stdout="secret appeared in diagnostics")
        with patch.object(signing.subprocess, "run", return_value=result):
            with self.assertRaisesRegex(ValueError, "^Developer ID import failed") as error:
                signing.apple_step("Developer ID import", "security", "--password", "test-password")
            self.assertNotIn("test-password", str(error.exception))
            self.assertNotIn("secret appeared in diagnostics", str(error.exception))

    def test_notary_credential_failure_closes_the_temporary_keychain(self):
        fingerprint = "A" * 40
        values = {"MACOS_DEVELOPER_ID_SHA1": fingerprint, "MACOS_DEVELOPER_TEAM_ID": "TEAM123456",
                  "MACOS_SIGNING_P12_PASSWORD": "test-password", "MACOS_NOTARY_KEY_ID": "KEY1234567",
                  "MACOS_NOTARY_ISSUER_ID": "12345678-9abc-def0-1234-56789abcdef0",
                  "MACOS_SIGNING_P12_BASE64": base64.b64encode(b"test certificate").decode(),
                  "MACOS_NOTARY_KEY_BASE64": base64.b64encode(b"test private key").decode()}

        def apple(label, *_args):
            if label == "Developer ID identity lookup":
                return f' 1) {fingerprint} "Developer ID Application: Test"'
            if label == "Temporary Apple notary authentication":
                self.assertTrue(all(name not in os.environ for name in values))
                raise ValueError("fixture: Apple refused authorization")
            return ""

        with tempfile.TemporaryDirectory() as scratch, patch.dict(os.environ, values), \
                patch.object(signing, "apple_step", side_effect=apple) as step, \
                patch.object(signing.subprocess, "run") as build:
            folder = Path(scratch)
            with self.assertRaisesRegex(ValueError, "Apple refused authorization"):
                signing.provision_and_sign(folder, folder / "output")
            self.assertEqual(step.call_args.args[0], "Temporary signing keychain cleanup")
            self.assertFalse((folder / "developer-id.p12").exists())
            build.assert_not_called()

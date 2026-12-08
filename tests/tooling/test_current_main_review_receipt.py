"""Verify both scopes reject the same unreviewed current Main raw postimage."""
import hashlib
import unittest
from unittest.mock import patch

from tests.tooling import current_main_review_receipt as receipt
from tests.tooling import test_mail_native_review as mail
from tests.tooling import test_storage_native_review as storage


class CurrentMainReceiptTests(unittest.TestCase):
    def test_both_scopes_reject_until_the_shared_pin_changes(self):
        candidate = hashlib.sha256(b"distinct synthetic Main successor").hexdigest()
        for module, hash_name, test_case, check_name in (
            (mail, "sha", mail.MailNativeReviewTests, "check_current_main_postimage"),
            (storage, "file_sha", storage.StorageNativeReviewTests, "check_current_postimages"),
        ):
            with self.subTest(scope=module.__name__):
                main = module.ROOT / "game/scripts/main.gd"
                original = getattr(module.review, hash_name)
                check = getattr(test_case(), check_name)
                def candidate_hash(path):
                    return candidate if path == main else original(path)
                with patch.object(module.review, hash_name, side_effect=candidate_hash):
                    with self.assertRaises(AssertionError):
                        check()
                    # Synthetic proof only: one explicit approval makes both consumers accept.
                    with patch.object(receipt, "CURRENT_MAIN_SHA256", candidate):
                        check()

    def test_receipt_metadata_names_an_exact_source_and_first_party_run(self):
        self.assertRegex(receipt.CURRENT_MAIN_SHA256, r"\A[0-9a-f]{64}\Z")
        self.assertRegex(receipt.ENGINE_TESTED_COMMIT, r"\A[0-9a-f]{40}\Z")
        self.assertRegex(receipt.ENGINE_RUN_URL,
                         r"\Ahttps://github[.]com/yiyousiow000814/little-leaf/actions/runs/[1-9][0-9]*\Z")

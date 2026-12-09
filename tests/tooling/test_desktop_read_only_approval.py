"""Offline boundaries for the unarmed GitHub desktop inspection entrypoint."""
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from release import github_desktop_assets as desktop
from release.unified_plan import REQUIRED


TAG = "v0.1.11"
TARGETS = tuple(desktop.TARGETS)
DIGEST = "d" * 64
RUN = 30


def selection():
    return {
        "common": {
            "schema_version": 3,
            "release_tag": TAG,
            "release_plan": {
                "release_tag": TAG, "tag_object": "a" * 40, "source_commit": "b" * 40,
                "source_tree": "c" * 40, "toolchain_sha256": DIGEST, "channel": "stable",
                "required_targets": list(REQUIRED), "desktop": {
                    "run_id": 106, "attempt": 2, "archives": {
                        target: {"artifact_id": 100 + index, "artifact_digest": "sha256:" + DIGEST}
                        for index, target in enumerate(TARGETS)
                    },
                },
            },
        },
        "common_origin": {
            "run": {"id": RUN, "run_attempt": 1, "created_at": "2026-01-03T01:00:00Z"},
            "artifact": {"id": 12, "digest": "sha256:" + DIGEST},
        },
    }


class DesktopReadOnlyApprovalBoundary(unittest.TestCase):
    def setUp(self):
        self.selection = selection()
        self.api = Mock()
        self.public = Mock(return_value=DIGEST)
        self.verified = {}

    def package(self, api, common, cutoff, target, folder):
        self.assertIs(api, self.api)
        self.assertIs(common, self.selection["common"])
        self.assertEqual(cutoff, "2026-01-03T01:00:00Z")
        return folder / "desktop.zip", {
            "target": target, "name": desktop.asset_name(TAG, target), "sha256": DIGEST,
            "bytes": 86 + TARGETS.index(target),
            "qualification": common["release_plan"]["desktop"]["archives"][target],
        }

    def inspect(self, mode, targets, *, release=77, package=None, expected=TAG):
        with patch.object(desktop, "destination", return_value=release), \
             patch.object(desktop, "qualified_archive", side_effect=package or self.package) as archives, \
             patch.object(desktop, "locate", side_effect=lambda _a, _i, r, _u: self.verified.get(r["name"])), \
             patch.object(desktop, "upload_asset", side_effect=AssertionError("write forbidden")) as upload:
            try:
                result = desktop.inspect_delivery(self.api, self.selection, mode, targets,
                                                  expected, Path("/synthetic"), readback=self.public)
            finally:
                upload.assert_not_called()
        self.assertEqual([call.args[3] for call in archives.call_args_list], list(targets))
        return result

    def test_stable_scope_authenticates_every_archive_and_defers_unknown_manifest_ids(self):
        first = self.inspect("stable-tag-inspection", TARGETS)
        second = self.inspect("stable-tag-inspection", TARGETS)
        self.assertEqual(desktop.canonical_plan(first), desktop.canonical_plan(second))
        self.assertNotEqual(desktop.canonical_plan(first), desktop.canonical_plan(
            self.inspect("stable-tag-inspection", TARGETS, release=78)))
        self.assertEqual(first["release_id"], 77)
        self.assertEqual(first["supplier_attempt"], 2)
        self.assertEqual(first["common_attempt"], 1)
        self.assertEqual(first["archives"][0]["qualification"]["artifact_id"], 100)
        self.assertEqual(first["manifest"], {"status": "pending-verified-desktop-ids", "files": []})
        self.assertEqual(first["status"], "inspected-no-publication-approval")
        self.public.assert_not_called()

    def test_single_target_cannot_expand_or_approve_manifest(self):
        plan = self.inspect("target-retry", (TARGETS[-1],))
        self.assertEqual(plan["targets"], [TARGETS[-1]])
        self.assertEqual(plan["manifest"], {"status": "not-in-scope", "files": []})
        with self.assertRaisesRegex(ValueError, "Unknown desktop inspection scope"):
            self.inspect("target-retry", TARGETS)

    def test_exact_mac_bytes_can_be_observed_but_do_not_qualify_manifest(self):
        self.verified = {desktop.asset_name(TAG, name): 20 + i for i, name in enumerate(TARGETS)}
        plan = self.inspect("stable-tag-inspection", TARGETS)
        self.assertEqual(self.public.call_count, len(TARGETS))
        mac = next(row for row in plan["archives"] if row["target"] == "macos-arm64")
        self.assertIsNone(mac["url"])
        self.assertEqual(mac["existing_asset_id"], self.verified[mac["name"]])
        self.assertEqual(mac["action"], "blocked-public-macos-qualification")
        self.assertEqual(plan["manifest"]["status"], "pending-verified-desktop-ids")
        with self.assertRaisesRegex(ValueError, "Manifest retry requires public macOS"):
            self.inspect("manifest-retry", TARGETS)

    def test_mac_attachment_stops_before_any_read_or_write_even_with_existing_bytes(self):
        upload, readback = Mock(), Mock()
        for record in (
            {"name": desktop.asset_name(TAG, "macos-arm64")},
            {"name": desktop.asset_name(TAG, "linux-x64"), "target": "macos-arm64"},
        ):
            with self.subTest(record=record), self.assertRaisesRegex(ValueError, "Public macOS qualification"):
                desktop.attach(self.api, "synthetic token", self.selection["common"]["release_plan"],
                               Path("/synthetic"), record, upload=upload, readback=readback)
        self.api.read.assert_not_called()
        upload.assert_not_called()
        readback.assert_not_called()

    def test_legacy_aggregate_cannot_be_synthesized(self):
        plan = self.selection["common"]["release_plan"]
        legacy = {target: dict(self.package(self.api, self.selection["common"], "2026-01-03T01:00:00Z",
                                            target, Path("/synthetic"))[1], status="verified")
                  for target in TARGETS}
        with self.assertRaisesRegex(ValueError, "Public macOS qualification"):
            desktop.manifest_files(plan, legacy)

    def test_preexisting_aggregate_attachment_cannot_report_verified(self):
        plan = self.selection["common"]["release_plan"]
        upload, readback = Mock(), Mock(return_value=DIGEST)
        with patch.object(desktop, "destination", return_value=77) as destination, \
                patch.object(desktop, "locate", return_value=19) as locate:
            for name in (desktop.MANIFEST, desktop.CHECKSUMS):
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, "Public macOS qualification"):
                    desktop.attach(self.api, "synthetic token", plan, Path("/synthetic"),
                                   {"name": name, "sha256": DIGEST, "bytes": 5},
                                   upload=upload, readback=readback)
        destination.assert_not_called()
        locate.assert_not_called()
        self.api.read.assert_not_called()
        upload.assert_not_called()
        readback.assert_not_called()

    def test_unqualified_mac_does_not_block_independent_windows_or_linux_readback(self):
        self.verified = {desktop.asset_name(TAG, target): 20 + i for i, target in enumerate(TARGETS)}
        for target in ("windows-x64", "linux-x64"):
            with self.subTest(target=target):
                plan = self.inspect("target-retry", (target,))
                self.assertEqual(plan["archives"][0]["action"], "verified-present")
                self.assertTrue(plan["archives"][0]["url"].endswith(desktop.asset_name(TAG, target)))
                self.assertEqual(plan["manifest"], {"status": "not-in-scope", "files": []})

    def test_last_archive_failure_public_conflict_and_tag_drift_fail_closed(self):
        def corrupt(api, common, cutoff, target, folder):
            if target == TARGETS[-1]:
                raise ValueError("archive provenance changed")
            return self.package(api, common, cutoff, target, folder)
        with self.assertRaisesRegex(ValueError, "archive provenance changed"):
            self.inspect("stable-tag-inspection", TARGETS, package=corrupt)
        self.verified[desktop.asset_name(TAG, TARGETS[0])] = 11
        self.public.return_value = "e" * 64
        with self.assertRaisesRegex(ValueError, "public asset"):
            self.inspect("target-retry", (TARGETS[0],))
        with self.assertRaisesRegex(ValueError, "Requested tag"):
            self.inspect("target-retry", (TARGETS[0],), expected="v0.1.12")

    def test_dispatch_repo_event_cannot_self_expand_or_retry_an_attempt(self):
        event = {"inputs": {"tag": TAG, "desktop_run_id": str(RUN), "desktop_target": TARGETS[0]}}
        self.assertEqual(desktop.scope("workflow_dispatch", "refs/heads/main", "1", event,
                                      RUN, TARGETS[0], TAG), ("target-retry", (TARGETS[0],)))
        for attempt, target in (("2", TARGETS[0]), ("1", TARGETS[1]), ("1", "all")):
            with self.assertRaises(ValueError):
                desktop.scope("workflow_dispatch", "refs/heads/main", attempt, event,
                              RUN, target, TAG)

    def test_attachment_has_no_default_writer_even_if_token_is_present(self):
        record = {"name": desktop.asset_name(TAG, TARGETS[0]), "bytes": 6, "sha256": DIGEST}
        with patch.object(desktop, "destination", return_value=77), \
             patch.object(desktop, "locate", return_value=None), \
             patch.object(desktop, "upload_asset", side_effect=AssertionError("write forbidden")) as upload:
            with self.assertRaisesRegex(ValueError, "Explicit approved writer"):
                desktop.attach(self.api, "synthetic token", self.selection["common"]["release_plan"],
                               Path("/synthetic"), record)
            upload.assert_not_called()

    def test_failed_attachment_retains_signed_scope_before_request(self):
        plan = self.selection["common"]["release_plan"]
        record = {"name": desktop.asset_name(TAG, TARGETS[0]), "bytes": 6, "sha256": DIGEST}
        file = Mock()
        file.stat.return_value.st_size = 6
        journal = Mock()

        def lost_response(*_):
            journal.assert_called_once_with({
                "status": "authorized-outcome-unconfirmed",
                "scope": desktop.publication_scope(plan, 77, record, {"run": RUN}),
                "publication_approval_sha256": DIGEST,
            })
            raise TimeoutError("response lost")

        with (
            patch.object(desktop, "destination", return_value=77),
            patch.object(desktop, "locate", return_value=None),
            patch.object(desktop, "digest", return_value=DIGEST),
            patch.object(desktop, "authorize", return_value=DIGEST),
            self.assertRaisesRegex(TimeoutError, "response lost"),
        ):
            desktop.attach(self.api, "synthetic token", plan, file, record, upload=lost_response, journal=journal,
                           approval=(b"fixture grant", b"fixture signature"), common_identity={"run": RUN})

    def test_attachment_records_accepted_id_before_the_public_download(self):
        plan = self.selection["common"]["release_plan"]
        record = {"name": desktop.asset_name(TAG, TARGETS[0]), "bytes": 6, "sha256": DIGEST}
        url = f"https://github.com/{desktop.REPOSITORY}/releases/download/{TAG}/{record['name']}"
        file, journal = Mock(), Mock()
        file.stat.return_value.st_size = 6
        response = {"id": 25, "state": "uploaded", "name": record["name"], "size": 6,
                    "digest": "sha256:" + DIGEST, "browser_download_url": url}

        def unavailable(*_):
            self.assertEqual(journal.call_count, 2)
            self.assertEqual(journal.call_args.args[0]["status"], "uploaded-awaiting-verification")
            self.assertEqual(journal.call_args.args[0]["accepted_asset_id"], 25)
            raise TimeoutError("download unavailable")

        with (
            patch.object(desktop, "destination", return_value=77),
            patch.object(desktop, "locate", side_effect=[None, None, 25]),
            patch.object(desktop, "digest", return_value=DIGEST),
            patch.object(desktop, "authorize", return_value=DIGEST),
            self.assertRaisesRegex(TimeoutError, "download unavailable"),
        ):
            desktop.attach(self.api, "synthetic token", plan, file, record, upload=Mock(return_value=response),
                           journal=journal, readback=unavailable, approval=(b"fixture grant", b"fixture signature"),
                           common_identity={"run": RUN})

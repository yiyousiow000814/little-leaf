"""Simulate one complete tag-to-delivery request with synthetic destinations."""

import base64
import hashlib
import json
from pathlib import Path
import stat
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
import zipfile

import yaml
from release import common_tag
from release import desktop_archive
from release import github_desktop_assets as assets
from release import delivery_summary, publish_itch, tag_web_delivery
from release.desktop_archive import NOTICE, TARGETS, TOOLCHAIN_FILES, digest, inventory, toolchain_digest, verify_receipt
from release.firebase_release_gate import REPOSITORY
from release.unified_plan import REQUIRED, WORKFLOW, desktop_artifact, select_desktop, validate_plan
from tests.tooling import test_common_tag as existing

TAG = "v0.1.11"
SOURCE = "a" * 40
TREE = "b" * 40
OBJECT = "f" * 40
CUTOFF = "2026-01-03T01:00:00Z"
SYNTHETIC_ENGINE_COPYRIGHT = b"synthetic pinned engine copyright fixture\n"


def common_fixture():
    return {
        "release_tag": TAG, "source_commit": SOURCE, "source_tree": TREE, "common_run_id": 30,
        "release_plan": {"release_tag": TAG, "tag_object": OBJECT, "source_commit": SOURCE,
                         "source_tree": TREE, "channel": "stable", "required_targets": list(REQUIRED),
                         "toolchain_sha256": "c" * 64,
                         "desktop": {"run_id": 106, "attempt": 2, "archives": {
                             target: {"artifact_id": number, "artifact_digest": "sha256:" + "d" * 64}
                             for number, target in enumerate(TARGETS, 101)}}},
    }


class TemporaryRelease:
    """In-memory GitHub Release API and public download endpoint."""

    def __init__(self):
        self.files = {}
        self.metadata = {}
        self.collections = {}

    def url(self, name):
        return f"https://github.com/{REPOSITORY}/releases/download/{TAG}/{name}"

    def read(self, path, binary=False, *, artifact_bytes=None):
        if path in self.metadata:
            data = self.metadata[path]
            if binary:
                assert len(data) == artifact_bytes
            return data
        if path == "git/ref/tags/" + TAG:
            return {"object": {"type": "tag", "sha": OBJECT}}
        if path == "git/tags/" + OBJECT:
            return {"object": {"type": "commit", "sha": SOURCE}}
        if path == "releases/tags/" + TAG:
            return {"id": 1, "tag_name": TAG, "draft": False, "prerelease": False}
        if path == "releases/1/assets?per_page=100&page=1":
            return [record for record, _ in self.files.values()]
        raise AssertionError(path)

    def pages(self, path, key):
        return self.collections[(path, key)]

    def upload(self, token, release, name, path):
        assert token == "fixture" and release == 1 and name not in self.files
        data = path.read_bytes()
        record = {"id": len(self.files) + 1, "state": "uploaded", "name": name,
                  "size": len(data), "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
                  "browser_download_url": self.url(name)}
        self.files[name] = record, data
        return record

class UnifiedDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(
            desktop_archive, "ENGINE_COPYRIGHT_SHA256", hashlib.sha256(SYNTHETIC_ENGINE_COPYRIGHT).hexdigest(),
        ))

    def test_delivery_report_keeps_independent_provider_outcomes(self):
        identity = {"tag": TAG, "tag_object": OBJECT, "source_commit": SOURCE, "common_run": 30,
                    "channel": "stable", "common_created_at": CUTOFF}
        desktop = {**identity, "targets": {"windows-x64": {"status": "accepted"},
                   "linux-x64": {"status": "failed"}, "macos-arm64": {"status": "skipped"}}}
        web = {**identity, "qualification_run": 40, "targets": {"web-itch": {"status": "unknown"},
               "web-firebase": {"status": "accepted"}}}
        with patch.object(delivery_summary, "trusted_runs", side_effect=[
                [{"id": 50, "display_title": "Little Leaf downloads 30 all"},
                 {"id": 52, "display_title": "Little Leaf downloads 30 windows-x64"}],
                [{"id": 51, "display_title": "Little Leaf Web 40 all"}]]), \
                patch.object(delivery_summary, "read_artifact", side_effect=[desktop, OSError(), web]):
            report = delivery_summary.collect(Mock(), identity)
        self.assertFalse(report["complete"])
        self.assertEqual({name: row["status"] for name, row in report["targets"].items()},
                         {"windows-x64": "accepted", "linux-x64": "failed", "macos-arm64": "skipped",
                          "web-firebase": "accepted", "web-itch": "unknown"})

    def test_itch_finishes_on_butler_acknowledgment_without_polling(self):
        current = {"uploadId": 3, "head": {"id": 20, "userVersion": "0.1.10", "state": "completed"}}
        common = dict(common_fixture(), version=TAG[1:])
        hosting = {"release": "release", "version": "version"}
        api = Mock()
        with tempfile.TemporaryDirectory() as scratch, \
                patch.dict(tag_web_delivery.os.environ, {"BUTLER_API_KEY": "fixture"}), \
                patch.object(tag_web_delivery, "verify_qualified_wrapper"), \
                patch.object(tag_web_delivery, "prior_journal", return_value=None), \
                patch.object(tag_web_delivery, "hosting_dependency", return_value=hosting), \
                patch.object(tag_web_delivery, "release_head", return_value=hosting), \
                patch.object(tag_web_delivery, "verify_tag"), \
                patch.object(tag_web_delivery, "check_common_previous"), \
                patch.object(tag_web_delivery, "butler", side_effect=[current, current]) as preflight, \
                patch.object(tag_web_delivery, "channel", side_effect=lambda status: status), \
                patch.object(publish_itch, "butler", return_value={"buildId": 21, "channel": "html5"}) as upload:
            folder = Path(scratch)
            result = tag_web_delivery.itch(api, folder, {"source_commit": SOURCE}, {}, common, Mock(), folder, 30, {})
            self.assertEqual(result, {"status": "accepted", "build_id": 21})
            self.assertEqual(json.loads((folder / "itch.json").read_bytes())["state"], "accepted")
            self.assertEqual(preflight.call_count, 2)
            upload.assert_called_once_with("push", str(folder / "itch-wrapper"), publish_itch.TARGET,
                                           "--userversion", TAG[1:], "--no-auto-wrap")

    def test_same_desktop_bytes_do_not_reupload_and_a_conflicting_asset_is_never_replaced(self):
        destination = TemporaryRelease()
        plan = common_fixture()["release_plan"]
        target = "linux-x64"
        with tempfile.TemporaryDirectory() as scratch:
            file = self.package(Path(scratch), target)
            record = {"target": target, "name": assets.asset_name(TAG, target),
                      "bytes": file.stat().st_size, "sha256": digest(file)}
            upload = Mock(wraps=destination.upload)
            options = dict(upload=upload)
            first = assets.attach(destination, "fixture", plan, file, record, **options)
            second = assets.attach(destination, "fixture", plan, file, record, **options)
            self.assertEqual(first["asset_id"], second["asset_id"])
            self.assertEqual(second["action"], "same-bytes")
            self.assertEqual(upload.call_count, 1)
            with self.assertRaisesRegex(ValueError, "conflicting"):
                assets.attach(destination, "fixture", plan, file, dict(record, sha256="0" * 64), **options)
            self.assertEqual(upload.call_count, 1)

    def test_preview_and_an_unavailable_desktop_do_not_block_other_qualified_targets(self):
        common = common_fixture()
        plan = common["release_plan"]
        plan.update(release_tag=TAG + "-pre.aaaaaaaa", channel="preview")
        plan["desktop"]["archives"].pop("macos-arm64")
        self.assertIs(validate_plan(plan), plan)
        with tempfile.TemporaryDirectory() as scratch, \
                patch.object(assets, "qualified_archive", return_value=(Path("fixture"), {"target": "linux-x64"})) as read, \
                patch.object(assets, "attach", return_value={"status": "accepted"}) as publish:
            result = assets.delivery(Mock(), common, CUTOFF, ("macos-arm64", "linux-x64"), Path(scratch), "existing")
        self.assertEqual(result["macos-arm64"]["status"], "skipped")
        self.assertEqual(result["linux-x64"]["status"], "accepted")
        self.assertEqual(read.call_args.args[3], "linux-x64")
        publish.assert_called_once()

    def test_delivery_uploads_the_original_experimental_macos_archive(self):
        remote = TemporaryRelease()
        target = desktop_archive.MACOS_TARGET
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch)
            archive = self.package(folder, target)
            receipt = {"signing": desktop_archive.MACOS_AD_HOC, "notarization": "not requested",
                       "profile": "synthetic", "startup": "passed", "cold_reopen": True,
                       "rendered_frames": [10, 20], "notice_count": 1, "inventory": inventory(archive, target)}
            record = assets.archive_record(TAG, target, archive, receipt, digest(archive), {})
            with patch.object(assets, "qualified_archive", return_value=(archive, record)), \
                    patch.object(assets, "upload_asset", side_effect=remote.upload) as upload:
                original = assets.delivery(remote, common_fixture(), CUTOFF, (target,), folder, "fixture")[target]
                retry = assets.delivery(remote, common_fixture(), CUTOFF, (target,), folder, "fixture")[target]
            self.assertEqual(original["status"], "accepted")
            self.assertTrue(original["name"].endswith("-experimental-unnotarized.zip"))
            self.assertEqual(retry["action"], "same-bytes")
            self.assertEqual(remote.files[original["name"]][1], archive.read_bytes())
            upload.assert_called_once()

    def package(self, root, target, *, copyright=SYNTHETIC_ENGINE_COPYRIGHT, linux_mode=0o755):
        archive = root / (target + ".zip")
        with zipfile.ZipFile(archive, "w") as package:
            def write(name, data, mode=0o644):
                item = zipfile.ZipInfo(name)
                item.create_system = 3
                item.external_attr = (stat.S_IFREG | mode) << 16
                package.writestr(item, data)

            executable = TARGETS[target][2]
            if target == "windows-x64":
                binary = bytearray(90)
                binary[:2] = b"MZ"
                struct.pack_into("<I", binary, 60, 64)
                binary[64:70] = b"PE\0\0\x64\x86"
                binary[88:90] = b"\x0b\x02"
            elif target == "linux-x64":
                binary = bytearray(64)
                binary[:7] = b"\x7fELF\x02\x01\x01"
                binary[16:20] = b"\x02\0\x3e\0"
            else:
                executable = "LittleLeafCafe.app/Contents/MacOS/LittleLeafCafe"
                binary = b"\xcf\xfa\xed\xfe\x0c\0\0\x01"
                contents = "LittleLeafCafe.app/Contents/"
                write(contents + "Info.plist", b"synthetic plist")
                write(contents + "Resources/LittleLeafCafe.pck", b"GDPC example")
                write(contents + "_CodeSignature/CodeResources", b"synthetic signature")
            if target != "macos-arm64":
                write("LittleLeafCafe.pck", b"GDPC fixture pack")
                write(NOTICE, b"synthetic notice")
                if copyright is not None:
                    write(desktop_archive.ENGINE_COPYRIGHT, copyright)
            write(executable, binary, linux_mode if target == "linux-x64" else 0o755)
        return archive

    def test_desktop_zip_notice_and_linux_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for target in ("windows-x64", "linux-x64"):
                with self.subTest(target=target):
                    normal = inventory(self.package(root, target), target)
                    self.assertIn(desktop_archive.ENGINE_COPYRIGHT, normal)
                    for supplied, message in ((None, "both notices"), (b"altered", "Wrong engine copyright")):
                        with self.subTest(target=target, supplied=supplied), self.assertRaisesRegex(ValueError, message):
                            inventory(self.package(root, target, copyright=supplied), target)
            for mode in (0o700, 0o644):
                with self.subTest(mode=oct(mode)), self.assertRaisesRegex(ValueError, "Unix 0755"):
                    inventory(self.package(root, "linux-x64", linux_mode=mode), "linux-x64")

    def test_mac_distribution_receipt_keeps_pre_staple_and_final_archive_identities_separate(self):
        with tempfile.TemporaryDirectory() as scratch:
            archive = self.package(Path(scratch), "macos-arm64")
            recorded = {
                "schema": "little-leaf-desktop-qualification-v1", "target": "macos-arm64",
                "source_commit": SOURCE, "source_tree": TREE, "run_id": 106, "run_attempt": 2,
                "toolchain_sha256": "c" * 64, "archive_sha256": digest(archive), "inventory": inventory(archive, "macos-arm64"),
                "profile": "synthetic", "startup": "passed", "cold_reopen": True, "notice_count": 3,
                "rendered_frames": [120, 118], "signing": "Developer ID Application",
                "notarization": "accepted and stapled", "local_gatekeeper": "passed",
                "developer_team_id": "ABC123DE45", "notary_submission_sha256": "9" * 64,
                "notary_log_sha256": "8" * 64, "notary_submission_id": "12345678-1234-1234-1234-1234567890ab",
            }
            def verify(receipt):
                return verify_receipt(archive, receipt, "macos-arm64", SOURCE, TREE, 106, 2, "c" * 64)
            self.assertEqual(verify(recorded), digest(archive))
            for changed in ({"local_gatekeeper": None}, {"notary_submission_sha256": digest(archive)}):
                with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "Complete Apple receipt"):
                    verify(dict(recorded, **changed))

    def test_desktop_manifest_requires_all_downloads_and_is_byte_stable_on_retry(self):
        plan = common_fixture()["release_plan"]
        rows = {
            target: {"target": target, "status": "accepted", "sha256": "a" * 64,
                     "name": assets.asset_name(TAG, target), "asset_id": index, "action": "uploaded",
                     "publication_approval_sha256": "c" * 64}
            for index, target in enumerate(TARGETS, 1)
        }
        rows["macos-arm64"].update(signing="Developer ID Application", notarization="accepted and stapled",
                                    distribution_label="Developer ID signed and notarized",
                                    local_gatekeeper="passed", developer_team_id="ABC123DE45",
                                    notary_submission_id="12345678-1234-1234-1234-1234567890ab",
                                    notary_submission_sha256="9" * 64, notary_log_sha256="8" * 64)
        first = assets.manifest_files(plan, rows)
        rows["windows-x64"]["action"] = "same-bytes"
        rows["windows-x64"].pop("publication_approval_sha256")
        self.assertEqual(assets.manifest_files(plan, rows), first)
        self.assertEqual(len(json.loads(first[assets.MANIFEST])["downloads"]), 3)
        mac = rows["macos-arm64"]
        mac.update(signing=desktop_archive.MACOS_AD_HOC, notarization="not requested",
                   distribution_label="Experimental, unnotarized (ad hoc signed)")
        with self.assertRaisesRegex(ValueError, "cannot carry formal"):
            assets.manifest_files(plan, rows)
        for key in assets.APPLE_EVIDENCE:
            mac.pop(key)
        with self.assertRaisesRegex(ValueError, "filename and label"):
            assets.manifest_files(plan, rows)
        mac["name"] = assets.asset_name(TAG, "macos-arm64", experimental=True)
        experimental = assets.manifest_files(plan, rows)
        self.assertIn(mac["name"].encode(), experimental[assets.CHECKSUMS])
        self.assertIn(mac["distribution_label"].encode(), experimental[assets.MANIFEST])
        rows["linux-x64"]["status"] = "uploaded"
        with self.assertRaisesRegex(ValueError, "GitHub acceptance"):
            assets.manifest_files(plan, rows)

    def test_expiration_and_job_attempt_fail_closed(self):
        target = "linux-x64"
        api = Mock()
        run = existing.run(106, SOURCE, "main", workflow=WORKFLOW)
        run["run_attempt"] = 2
        job = {"id": 11, "name": f"desktop ({target}) / package", "status": "completed", "conclusion": "success",
               "run_id": 106, "run_attempt": 2, "completed_at": "2026-01-03T00:00:00Z"}
        artifact = {"id": 20, "name": f"little-leaf-desktop-{target}-{SOURCE}-2",
                    "workflow_run": {"id": 106, "head_sha": SOURCE}, "expired": False,
                    "digest": "sha256:" + "d" * 64, "created_at": "2026-01-03T00:00:00Z",
                    "expires_at": "2099-01-03T00:00:00Z"}
        api.pages.side_effect = lambda path, key: [job] if key == "jobs" else [artifact]
        desktop_artifact(api, "attempt", run, target, CUTOFF)
        job["run_attempt"] = 1
        with self.assertRaisesRegex(ValueError, "did not qualify"):
            desktop_artifact(api, "attempt", run, target, CUTOFF)
        job["run_attempt"] = 2
        artifact["expired"] = True
        with self.assertRaisesRegex(ValueError, "Untrusted artifact"):
            desktop_artifact(api, "attempt", run, target, CUTOFF)
        artifact["expired"] = False
        artifact["expires_at"] = "2026-01-04T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "expired"):
            desktop_artifact(api, "attempt", run, target, CUTOFF)

    def test_runtime_receipt_binds_original_zip_and_platform(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = self.package(root, "linux-x64")
            lock = "c" * 64
            receipt = {"schema": "little-leaf-desktop-qualification-v1", "target": "linux-x64",
                       "source_commit": SOURCE, "source_tree": TREE, "run_id": 106, "run_attempt": 2,
                       "archive_sha256": digest(archive), "toolchain_sha256": lock,
                       "inventory": inventory(archive, "linux-x64"), "profile": "synthetic",
                       "startup": "passed", "cold_reopen": True, "rendered_frames": [20, 20], "notice_count": 1}

            def verify(record):
                return verify_receipt(archive, record, "linux-x64", SOURCE, TREE, 106, 2, lock)

            verify(receipt)
            for key, wrong in {"target": "windows-x64", "source_commit": "e" * 40, "run_attempt": 1,
                               "archive_sha256": "e" * 64, "cold_reopen": False}.items():
                with self.subTest(key=key), self.assertRaises(ValueError):
                    verify(dict(receipt, **{key: wrong}))

if __name__ == "__main__":
    unittest.main()

"""Simulate one complete tag-to-delivery request with synthetic destinations."""

import base64
from email.message import Message
import hashlib
import io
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
from release.desktop_archive import NOTICE, TARGETS, TOOLCHAIN_FILES, digest, inventory, toolchain_digest, verify_receipt
from release.firebase_release_gate import REPOSITORY
from release.unified_plan import REQUIRED, WORKFLOW, desktop_artifact, select_desktop, validate_plan
from release.verify_web_destination import FIREBASE, ITCH, observe_public_entries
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

    def download(self, url, length):
        record, data = self.files[url.rsplit("/", 1)[-1]]
        assert record["browser_download_url"] == url and len(data) == length
        return hashlib.sha256(data).hexdigest()


class UnifiedDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(
            desktop_archive, "ENGINE_COPYRIGHT_SHA256", hashlib.sha256(SYNTHETIC_ENGINE_COPYRIGHT).hexdigest(),
        ))

    def test_same_desktop_bytes_do_not_reupload_and_a_conflicting_asset_is_never_replaced(self):
        destination = TemporaryRelease()
        plan = common_fixture()["release_plan"]
        target = "linux-x64"
        with tempfile.TemporaryDirectory() as scratch:
            file = self.package(Path(scratch), target)
            record = {"target": target, "name": assets.asset_name(TAG, target),
                      "bytes": file.stat().st_size, "sha256": digest(file)}
            upload = Mock(wraps=destination.upload)
            options = dict(upload=upload, readback=destination.download)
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
                patch.object(assets, "attach", return_value={"status": "verified"}) as publish:
            result = assets.delivery(Mock(), common, CUTOFF, ("macos-arm64", "linux-x64"), Path(scratch), "existing")
        self.assertEqual(result["macos-arm64"]["status"], "blocked")
        self.assertEqual(result["linux-x64"]["status"], "verified")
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
            attach = assets.attach
            with patch.object(assets, "qualified_archive", return_value=(archive, record)), \
                    patch.object(assets, "upload_asset", side_effect=remote.upload) as upload, \
                    patch.object(assets, "attach", side_effect=lambda *args, **kwargs: attach(
                        *args, readback=remote.download, **kwargs)):
                original = assets.delivery(remote, common_fixture(), CUTOFF, (target,), folder, "fixture")[target]
                retry = assets.delivery(remote, common_fixture(), CUTOFF, (target,), folder, "fixture")[target]
            self.assertEqual(original["status"], "verified")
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

    def packet(self, root):
        local, remote = root / "packet", {}
        for surface in ("public", "public/itch", "itch-wrapper"):
            (local / surface).mkdir(parents=True, exist_ok=True)
            for filename in ("index.html", "hosting-release.json"):
                path = local / surface / filename
                path.write_text(f"synthetic {TAG} {SOURCE} {surface}/{filename}")
                if surface != "itch-wrapper":
                    remote[FIREBASE + ("" if surface == "public" else "itch/") + filename] = path.read_bytes()
        wrapper = "https://html-classic.itch.zone/html/123/index.html"
        remote[wrapper] = (local / "itch-wrapper/index.html").read_bytes()
        remote[ITCH] = f'<iframe src="{wrapper}"></iframe>'.encode()
        return local, remote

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
            target: {"target": target, "status": "verified", "sha256": "a" * 64,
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
        with self.assertRaisesRegex(ValueError, "independent readback"):
            assets.manifest_files(plan, rows)

    def test_fixed_web_readback_requires_actual_runtime_files_on_each_provider(self):
        common = dict(common_fixture(), schema_version=3)
        fixed = "itch/releases/" + TAG + "/" + SOURCE + "/"
        with tempfile.TemporaryDirectory() as directory:
            local, remote = self.packet(Path(directory))
            root = local / "public"
            (root / fixed).mkdir(parents=True)
            for name in ("index.html", "hosting-release.json"):
                data = (root / "itch" / name).read_bytes()
                (root / fixed / name).write_bytes(data)
                remote[FIREBASE + fixed + name] = data
                remote[FIREBASE + "itch/" + name] = b"previous wrapper still uses this entry"
                (root / "itch" / name).unlink()
            wrapper = "https://html-classic.itch.zone/html/123/"
            (local / "itch-wrapper/hosting-release.json").unlink()
            for name in ("index.js", "index.wasm", "index.pck", "little_leaf_firebase.js"):
                data = name.encode()
                (root / fixed / name).write_bytes(data)
                (root / name).write_bytes(data)
                (local / "itch-wrapper" / name).write_bytes(data)
                remote[FIREBASE + fixed + name] = remote[FIREBASE + name] = remote[wrapper + name] = data
            remote[FIREBASE] = remote[FIREBASE + "index.html"]
            remote[FIREBASE + fixed] = remote[FIREBASE + fixed + "index.html"]
            files = {path.relative_to(local).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in local.rglob("*") if path.is_file()}
            (local / "firebase-variant-manifest.json").write_text(json.dumps({"files": files}))
            frame = "frame-ancestors https://html-classic.itch.zone https://siowyiyou.itch.io"
            effective = {url: [("Content-Security-Policy", frame), ("Cache-Control", "no-cache")]
                         for url in (FIREBASE + fixed, FIREBASE + fixed + "index.html")}
            effective[FIREBASE] = [("Cache-Control", "max-age=3600")]
            effective[FIREBASE + "index.html"] = [("Cache-Control", "no-cache")]
            effective[FIREBASE + "hosting-release.json"] = [("Cache-Control", "no-store")]
            effective[FIREBASE + fixed + "hosting-release.json"] = [("Cache-Control", "no-store")]
            for url in (FIREBASE + "index.wasm", FIREBASE + fixed + "index.wasm"):
                effective[url] = [("Content-Type", "application/wasm")]

            def open_public(url):
                response = io.BytesIO(remote[url])
                response.status = 200
                response.geturl = lambda: url
                response.headers = Message()
                for name, value in effective.get(url, []):
                    response.headers[name] = value
                return response

            def verify(target):
                return observe_public_entries(target, local, common, fetch=lambda url, limit: remote[url],
                                              open_response=open_public)

            firebase = verify("web-firebase")
            self.assertEqual(firebase["selected_entry"], FIREBASE)
            self.assertEqual(firebase["served_assets"][FIREBASE]["headers"]["cache-control"], ["max-age=3600"])
            itch = verify("web-itch")
            self.assertEqual(itch["selected_entry"], wrapper + "index.html")
            self.assertIn(FIREBASE + fixed + "little_leaf_firebase.js", itch["served_assets"])
            moved = b'<iframe src="https://html-classic.itch.zone/html/456/index.html"></iframe>'
            responses = iter((remote[ITCH], moved))
            with self.assertRaisesRegex(ValueError, "selected iframe changed"):
                observe_public_entries("web-itch", local, common, fetch=lambda url, limit: next(responses),
                                       open_response=open_public)
            remote[wrapper + "little_leaf_firebase.js"] = b"z" * len(remote[wrapper + "little_leaf_firebase.js"])
            with self.assertRaisesRegex(ValueError, "Public payload bytes differ"):
                verify("web-itch")
            self.assertEqual(verify("web-firebase")["selected_entry"], FIREBASE)
            effective[FIREBASE + "index.html"] = [("Cache-Control", "max-age=3600")]
            with self.assertRaisesRegex(ValueError, "Firebase index.html must use no-cache"):
                verify("web-firebase")
            effective[FIREBASE + "index.html"] = [("Cache-Control", "no-cache")]
            effective[FIREBASE + "hosting-release.json"].append(("Cache-Control", "max-age=3600"))
            with self.assertRaisesRegex(ValueError, "Firebase release marker must use no-store"):
                verify("web-firebase")
            effective[FIREBASE + "hosting-release.json"] = [("Cache-Control", "no-store")]
            effective[FIREBASE + fixed].append(("X-Frame-Options", "DENY"))
            with self.assertRaisesRegex(ValueError, "frame entry header policy differs"):
                verify("web-firebase")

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

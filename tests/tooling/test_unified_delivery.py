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
from release import delivery_summary as summary
from release import desktop_archive
from release import github_desktop_assets as assets
from release import github_unified_source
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

    def test_unified_source_release_is_scoped_and_preserves_latest(self):
        destination = TemporaryRelease()
        latest = {"id": 80, "tag_name": "v0.1.10d", "draft": False, "prerelease": False}
        release = None
        notes = b"exact release notes\n"
        selection = {"common": dict(common_fixture(), schema_version=3),
                     "common_origin": {"run": {"id": 30}, "artifact": {
                         "id": 40, "digest": "sha256:" + "1" * 64}}}

        def read(path):
            if path == "releases/latest":
                return dict(latest)
            if path == "releases/tags/" + TAG:
                if release is None:
                    raise HTTPError(path, 404, "missing", {}, None)
                return dict(release)
            return destination.read(path)

        def create(tag, source, title, body):
            nonlocal release
            self.assertEqual((tag, source, body), (TAG, SOURCE, notes))
            release = {"id": 91, "tag_name": tag, "draft": False, "prerelease": False,
                       "name": title, "body": body.decode().rstrip("\n")}

        api = Mock()
        api.read.side_effect = read
        write = Mock(side_effect=create)
        journal = Mock()
        plan = github_unified_source.prepare_source_release(api, selection, notes)
        scope = plan["publication_scope"]
        self.assertEqual(scope["expected_latest"], {"id": 80, "tag": "v0.1.10d"})
        self.assertFalse(scope["make_latest"])
        with self.assertRaisesRegex(ValueError, "Signed"):
            github_unified_source.prepare_source_release(api, selection, notes, create=write)
        with patch.object(github_unified_source, "authorize", return_value="e" * 64) as authorize:
            approval = (b"grant", b"signature")
            first = github_unified_source.prepare_source_release(
                api, selection, notes, create=write, approval=approval, journal=journal)
            self.assertEqual(first["status"], "verified-created")
            self.assertTrue(first["original_create_confirmed"])
            journal.assert_called_once_with({"status": "source-create-outcome-unconfirmed", "tag": TAG,
                                             "publication_scope": scope, "publication_approval_sha256": "e" * 64})
            authorize.assert_called_once()
            self.assertEqual(authorize.call_args.kwargs["expected_scope"], scope)
            self.assertEqual(github_unified_source.prepare_source_release(
                api, selection, notes, create=write, approval=approval)["status"], "verified-existing")
            write.assert_called_once()
            with self.assertRaisesRegex(ValueError, "Existing source Release differs"):
                github_unified_source.prepare_source_release(api, selection, b"changed", create=write, approval=approval)
            release = None
            authorize.side_effect = lambda *args, **kwargs: latest.update(id=81) or "e" * 64
            with self.assertRaisesRegex(ValueError, "baseline changed"):
                github_unified_source.prepare_source_release(
                    api, selection, notes, create=write, approval=approval, journal=journal)
            write.assert_called_once()
            authorize.side_effect = None
            journal.reset_mock()

            def publish():
                return github_unified_source.prepare_source_release(
                    api, selection, notes, create=write, approval=approval, journal=journal)

            journal.side_effect = OSError("fixture receipt not writable")
            with self.assertRaisesRegex(OSError, "receipt not writable"):
                publish()
            write.assert_called_once()
            journal.reset_mock(side_effect=True)
            write.reset_mock()

            def lost_response(*args):
                journal.assert_called_once()
                self.assertEqual(journal.call_args.args[0]["status"], "source-create-outcome-unconfirmed")
                create(*args)
                raise subprocess.TimeoutExpired("gh release create", 120)

            write.side_effect = lost_response
            recovered = publish()
            self.assertEqual(recovered["status"], "verified-after-uncertain-create")
            self.assertEqual(recovered["release_id"], 91)
            self.assertFalse(recovered["original_create_confirmed"])
            write.assert_called_once()
            release = None
            write.reset_mock(side_effect=True)
            write.side_effect = subprocess.TimeoutExpired("gh release create", 120)
            journal.reset_mock()
            with self.assertRaisesRegex(ValueError, "outcome is uncertain"):
                publish()
            journal.assert_called_once()
            write.assert_called_once()

            def lost_response_with_changed_latest(*args):
                create(*args)
                latest.update(id=82)
                raise subprocess.TimeoutExpired("gh release create", 120)

            write.reset_mock()
            write.side_effect = lost_response_with_changed_latest
            with self.assertRaisesRegex(ValueError, "outcome is uncertain"):
                publish()
            write.assert_called_once()

    def test_source_review_reads_original_packages_before_release_exists(self):
        common = dict(common_fixture(), version=TAG[1:], web_manifest_sha256="a" * 64,
                      qualification={"qualification_run_id": 29, "qualification_attempt": 1,
                                     "artifact_id": 39, "artifact_digest": "sha256:" + "2" * 64,
                                     "qualified_manifest_sha256": "3" * 64})
        api = TemporaryRelease()
        selected = {"common": common, "common_origin": {
            "run": {"id": 30, "run_attempt": 1, "created_at": CUTOFF},
            "artifact": {"id": 40, "digest": "sha256:" + "1" * 64}}}
        folder = Path("fixture")

        def qualified(_api, _common, _cutoff, target, root):
            return root / "desktop.zip", {
                "target": target, "sha256": "a" * 64, "bytes": 88,
                **{key: "fixture" for key in ("developer_team_id", "notary_submission_id",
                                              "notary_submission_sha256", "notary_log_sha256")},
                "signing": assets.MACOS_DEVELOPER_ID, "notarization": "accepted and stapled",
                "local_gatekeeper": "passed"}

        with patch.object(github_unified_source, "qualified_archive", side_effect=qualified) as original:
            packet = github_unified_source.review_packages(api, selected, folder)
            self.assertEqual([call.args for call in original.call_args_list],
                             [(api, common, CUTOFF, target, folder / target) for target in TARGETS])
            self.assertEqual(set(packet["destinations"]), set(REQUIRED))
            self.assertEqual(set(packet["desktop"]), set(TARGETS))
            self.assertEqual(packet["tag_object"], OBJECT)
            self.assertEqual(packet["web"]["common_artifact_id"], 40)
            self.assertEqual(packet["web"]["supplier"]["artifact_id"], 39)
            original.side_effect = lambda *args: (folder / "desktop.zip", {"target": args[3]})
            with self.assertRaisesRegex(ValueError, "Public macOS qualification"):
                github_unified_source.review_packages(api, selected, folder)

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
                                    local_gatekeeper="passed", developer_team_id="ABC123DE45",
                                    notary_submission_id="12345678-1234-1234-1234-1234567890ab",
                                    notary_submission_sha256="9" * 64, notary_log_sha256="8" * 64)
        first = assets.manifest_files(plan, rows)
        rows["windows-x64"]["action"] = "same-bytes"
        rows["windows-x64"].pop("publication_approval_sha256")
        self.assertEqual(assets.manifest_files(plan, rows), first)
        self.assertEqual(len(json.loads(first[assets.MANIFEST])["downloads"]), 3)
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
            self.assertEqual(summary.web_readback_fingerprint(common, "web-itch", itch), itch["served_assets_sha256"])
            self.assertIsNone(summary.web_readback_fingerprint(common, "web-itch",
                                                               dict(itch, served_assets_sha256="0" * 64)))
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

    def test_unified_itch_write_fence_rechecks_provider_revisions_and_public_entry(self):
        from release import publish_itch

        status = {"target": "siowyiyou/little-leaf", "channels": [
            {"name": "html5", "uploadId": 10, "head": {"id": 11, "state": "completed", "userVersion": "0.1.10"}}
        ]}
        fixed = {"hosting_release": "release", "hosting_version": "version", "variant_artifact": 12,
                 "variant_artifact_digest": "sha256:" + "a" * 64, "variant_manifest_sha256": "b" * 64,
                 "fixed_manifest_sha256": "c" * 64}
        hosting = {"release": "release", "version": "version"}
        entry = "https://html-classic.itch.zone/html/123/index.html"
        scope = publish_itch.fixed_push_scope(fixed, common_fixture(), status, {"index.html": "e" * 64}, entry)
        with patch("release.release_authority.authorize", return_value="d" * 64) as authorize, \
                patch("release.deploy_firebase_hosting.release_head", return_value=hosting) as release_head, \
                patch.object(publish_itch, "butler", return_value=status) as butler, \
                patch.object(publish_itch, "selected_itch_entry", return_value=entry) as public_entry:
            def check():
                return publish_itch.authorize_fixed_push(None, (b"approval", b"signature"), scope, status)

            self.assertEqual(check(), "d" * 64)
            self.assertEqual(authorize.call_args.kwargs["expected_scope"]["expected_hosting"], hosting)
            self.assertEqual(authorize.call_args.kwargs["expected_scope"]["expected_itch"]["public_entry"], entry)
            release_head.reset_mock()
            butler.reset_mock()
            public_entry.return_value = "https://html-classic.itch.zone/html/456/index.html"
            with self.assertRaisesRegex(RuntimeError, "public itch entry changed"):
                check()
            with HTTPError("https://siowyiyou.itch.io/little-leaf", 404, "Not found", {}, io.BytesIO()) as error:
                public_entry.side_effect = error
                with self.assertRaises(HTTPError):
                    check()
            release_head.assert_not_called()
            butler.assert_not_called()
            public_entry.side_effect = None
            public_entry.return_value = entry
            release_head.return_value = dict(hosting, version="different")
            with self.assertRaisesRegex(RuntimeError, "revision changed"):
                check()
            release_head.return_value = hosting
            butler.return_value = {"target": status["target"], "channels": [
                dict(status["channels"][0], pending={"id": 13, "state": "processing"})
            ]}
            with self.assertRaisesRegex(RuntimeError, "revision changed"):
                check()

    def test_itch_receipt_failure_blocks_upload_or_keeps_the_known_build_id(self):
        from types import SimpleNamespace
        from release import publication_journal, publish_itch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "receipt.json"
            evidence = root / "evidence"
            evidence.mkdir()
            (evidence / "base-web-manifest.json").write_bytes(b"{}")
            origin = root / "origin.json"
            origin.write_text(json.dumps({"run": {"id": 12, "run_attempt": 1, "head_sha": SOURCE},
                                          "artifact": {"id": 13, "digest": "sha256:" + "a" * 64}}))
            args = SimpleNamespace(web=root / "itch-wrapper", firebase_variant=root, staging_origin=origin,
                                   tag=TAG, sha=SOURCE, receipt=path)
            common = dict(common_fixture(), schema_version=3, status=common_tag.STATUS, version=TAG[1:],
                          web_manifest_sha256=hashlib.sha256(b"{}").hexdigest(),
                          release_order={"kind": "main-first-parent", "repository": REPOSITORY, "anchor": SOURCE,
                                         "sequence": 1, "chain_sha256": "b" * 64})
            fixed = {"hosting_release": "release", "hosting_version": "version", "variant_artifact": 13,
                     "variant_artifact_digest": "sha256:" + "a" * 64, "variant_manifest_sha256": "c" * 64,
                     "fixed_manifest_sha256": "d" * 64}
            head = {"id": 11, "state": "completed", "userVersion": "0.1.10"}
            channel = {"name": "html5", "uploadId": 10, "head": head}
            status = {"target": "siowyiyou/little-leaf", "channels": [channel]}
            selected = dict(status, channels=[dict(channel, head=dict(head, id=14, userVersion=TAG[1:]))])
            with (
                patch.object(publish_itch.argparse.ArgumentParser, "parse_args", return_value=args),
                patch.dict(publish_itch.os.environ, {"BUTLER_API_KEY": "fixture"}, clear=True),
                patch.object(publish_itch, "verify_qualified_wrapper", return_value=({"version": TAG[1:]}, common, "c" * 64)),
                patch.object(publish_itch, "prepare_fixed_publication", return_value=(None, fixed, None, {"run_id": 19})),
                patch.object(publish_itch, "check_common_previous"),
                patch.object(publish_itch, "packet_wrapper_inventory", return_value={"index.html": "e" * 64}),
                patch.object(publish_itch, "selected_itch_entry", return_value="https://html-classic.itch.zone/html/123/index.html"),
                patch.object(publish_itch, "authorize_fixed_push", return_value="f" * 64),
                patch.object(publish_itch, "butler") as butler,
                patch.object(publication_journal.os, "fsync") as fsync,
            ):
                butler.return_value = status
                fsync.side_effect = OSError("simulated intent write failure")
                with self.assertRaisesRegex(OSError, "intent write failure"):
                    publish_itch.main()
                butler.assert_called_once_with("status", publish_itch.TARGET)
                self.assertFalse(path.exists())

                butler.reset_mock()
                butler.side_effect = [status, {"buildId": 14, "channel": "html5"}, selected]
                fsync.side_effect = [None, None, OSError("simulated completed receipt failure")]
                with self.assertRaisesRegex(OSError, "completed receipt failure"):
                    publish_itch.main()
                self.assertEqual([call.args[0] for call in butler.call_args_list], ["status", "push", "status"])
                retained = json.loads(path.read_bytes())
                self.assertEqual(retained["state"], "upload-outcome-unconfirmed")
                self.assertEqual(retained["itch_build_id"], 14)
                self.assertEqual(list(root.glob(".receipt.json-*.tmp")), [])

    def test_simulated_tag_blocks_public_mac_and_recovers_linux_exactly(self):
        common = common_fixture()
        plan = validate_plan(common["release_plan"])
        destination = TemporaryRelease()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            qualified_paths = {}
            lock = b'{"version":"synthetic"}'
            plan["toolchain_sha256"] = toolchain_digest(lock, lock)
            for path in TOOLCHAIN_FILES:
                destination.metadata[f"contents/{path}?ref={SOURCE}"] = {
                    "encoding": "base64", "content": base64.b64encode(lock).decode(),
                }
            run = existing.run(106, SOURCE, "main", workflow=WORKFLOW)
            run["run_attempt"] = 2
            attempt_path = "actions/runs/106/attempts/2"
            destination.metadata["actions/workflows/qualify-desktop.yml"] = {
                "id": 9, "path": WORKFLOW, "state": "active",
            }
            destination.metadata[attempt_path] = run
            destination.collections[attempt_path + "/jobs", "jobs"] = [
                {"id": index, "name": f"desktop ({target}) / package", "status": "completed", "conclusion": "success",
                 "run_id": 106, "run_attempt": 2, "completed_at": "2026-01-03T00:00:00Z"}
                for index, target in enumerate(TARGETS, 1)
            ]
            records = []
            for target in TARGETS:
                archive = self.package(root, target)
                record = {"target": target, "name": assets.asset_name(TAG, target),
                          "sha256": digest(archive), "bytes": archive.stat().st_size}
                receipt = {"schema": "little-leaf-desktop-qualification-v1", "target": target,
                           "source_commit": SOURCE, "source_tree": TREE, "run_id": 106, "run_attempt": 2,
                           "toolchain_sha256": plan["toolchain_sha256"], "archive_sha256": record["sha256"],
                           "inventory": inventory(archive, target), "profile": "synthetic",
                           "startup": "passed", "cold_reopen": True, "rendered_frames": [20, 20],
                           "notice_count": 1}
                if target == "macos-arm64":
                    receipt.update(signing="ad hoc verified", notarization="not requested")
                wrapper = io.BytesIO()
                with zipfile.ZipFile(wrapper, "w") as packet:
                    packet.write(archive, "desktop.zip")
                    packet.writestr("receipt.json", json.dumps(receipt))
                payload = wrapper.getvalue()
                selection = plan["desktop"]["archives"][target]
                selection["artifact_digest"] = "sha256:" + hashlib.sha256(payload).hexdigest()
                artifact_id = selection["artifact_id"]
                artifact = {"id": artifact_id, "size_in_bytes": len(payload), "digest": selection["artifact_digest"],
                            "name": f"little-leaf-desktop-{target}-{SOURCE}-2", "expired": False,
                            "workflow_run": {"id": 106, "head_sha": SOURCE},
                            "created_at": "2026-01-03T00:00:00Z", "expires_at": "2099-01-03T00:00:00Z"}
                records.append(artifact)
                destination.metadata[f"actions/artifacts/{artifact_id}"] = artifact
                destination.metadata[f"actions/artifacts/{artifact_id}/zip"] = payload
                record["qualification"] = selection
                qualified_paths[target] = archive, record
            destination.collections["actions/runs/106/artifacts", "artifacts"] = records

            def attach(api, token, plan, path, record):
                return attach_real(api, token, plan, path, record, upload=destination.upload,
                                   approval=(b"fixture", b"fixture"), readback=destination.download)

            attach_real = assets.attach
            with patch.object(assets, "attach", side_effect=attach), patch.object(assets, "authorize", return_value="a" * 64):
                first = root / "first"
                first.mkdir()
                desktop = assets.delivery(destination, common, CUTOFF, TARGETS, first, "fixture", publish_manifest=True)
                self.assertEqual(len(destination.files), 2)
                self.assertEqual(desktop["macos-arm64"]["status"], "failed")
                self.assertNotIn(assets.MANIFEST, destination.files)
                self.assertNotIn(assets.CHECKSUMS, destination.files)
                self.assertIn(assets.asset_name(TAG, "windows-x64"), destination.files)
                retry = assets.delivery(destination, common, CUTOFF, ["linux-x64"], root / "retry", "fixture")
                self.assertEqual(retry["linux-x64"]["action"], "same-bytes")
                self.assertEqual(len(destination.files), 2)
                artifact_id = plan["desktop"]["archives"]["linux-x64"]["artifact_id"]
                archive_path = f"actions/artifacts/{artifact_id}/zip"
                original_payload = destination.metadata[archive_path]
                destination.metadata[archive_path] = b"!" + original_payload[1:]
                wrong = assets.delivery(destination, common, CUTOFF, ["linux-x64"], root / "wrong-digest", "fixture")
                self.assertEqual(wrong["linux-x64"]["status"], "failed")
                self.assertEqual(len(destination.files), 2)
                destination.metadata[archive_path] = original_payload
            web = {}
            web["web-firebase"] = {"status": "uploaded-awaiting-verification"}
            web["web-itch"] = {"status": "verified", "url": ITCH, "manifest_sha256": "a" * 64}
            partial_qualification = {"qualification_run": 19, "qualification_artifact": 20}
            rendered, complete = summary.render(common, desktop, web, partial_qualification)
            self.assertFalse(complete)
            self.assertIn("Web qualification before considering any retry", rendered)
            self.assertNotIn("qualification `19:1`, artifact `20`", rendered)
            self.assertEqual(rendered.count("[Historical endpoint]"), 2)

            qualification = dict(partial_qualification, qualification_attempt=1,
                                 qualification_digest="sha256:" + "d" * 64, manifest_sha256="a" * 64)
            web["web-itch"] = dict(summary.identity(common), **qualification, target="web-itch",
                                  publication_run=61, publication_attempt=1, publication_status="completed",
                                  status="verified", url=ITCH)
            rendered, complete = summary.render(common, desktop, web, qualification)
            self.assertFalse(complete)
            self.assertIn("qualification `19:1`, artifact `20`", rendered)
            self.assertEqual(rendered.count("[Historical endpoint]"), 3)

            web["web-firebase"] = dict(summary.identity(common), **qualification, target="web-firebase",
                                      publication_run=62, publication_attempt=1, publication_status="deployed",
                                      status="verified", url=FIREBASE)
            rendered, complete = summary.render(common, desktop, web, qualification)
            self.assertFalse(complete)
            self.assertIn("no fresh, independently authenticated provider revision", rendered)
            self.assertIn("Delivery incomplete", rendered)
            self.assertEqual(rendered.count("[Historical endpoint]"), 4)
            self.assertEqual(rendered.count("| unverified |"), 5)

            archive, record = qualified_paths["linux-x64"]
            after = destination.files[record["name"]][0]
            after["digest"] = "sha256:" + "a" * 64
            with self.assertRaisesRegex(ValueError, "conflicting"):
                attach_real(destination, "fixture", plan, archive, record, upload=destination.upload, readback=destination.download)
            self.assertEqual(len(destination.files), 2)

    def test_reject_missing_unsupported_and_preview_scope(self):
        for target in REQUIRED:
            plan = common_fixture()["release_plan"]
            plan["required_targets"].remove(target)
            with self.assertRaisesRegex(ValueError, "required targets"):
                validate_plan(plan)
        plan = common_fixture()["release_plan"]
        plan["required_targets"].append("iphone-native")
        with self.assertRaisesRegex(ValueError, "required targets"):
            validate_plan(plan)
        plan = common_fixture()["release_plan"]
        plan["channel"] = "preview"
        with self.assertRaisesRegex(ValueError, "unsupported channel"):
            validate_plan(plan)

    def test_tag_object_and_source_commit_are_authenticated(self):
        api, receipt, rows, _ = existing.CommonTagTests().api_fixture()
        old_tag = receipt["release_tag"]
        tag_run = rows["actions/runs/30/attempts/1"]
        tag_run["head_branch"] = TAG
        owner = {"id": 10, "type": "User", "login": common_tag.REPOSITORY.split("/")[0]}
        tag_run["repository"]["owner"] = owner
        tag_run.update(actor=owner, triggering_actor=owner)
        rows["git/ref/tags/" + TAG] = rows.pop("git/ref/tags/" + old_tag)
        rows["git/ref/tags/" + TAG]["object"] = {"sha": OBJECT, "type": "tag"}
        rows["git/tags/" + OBJECT] = {"object": {"sha": SOURCE, "type": "commit"}}
        receipt.update(release_tag=TAG, version=TAG[1:], schema_version=3,
                       web_manifest_sha256="a" * 64, packed_startup_log_sha256="b" * 64)
        receipt["qualification"].update(tag=TAG, version=TAG[1:])
        receipt["release_plan"] = dict(common_tag.release_plan(receipt), **common_fixture()["release_plan"])
        receipt["release_plan"]["targets"] = dict.fromkeys(REQUIRED, "platform-gates-required")
        with self.assertRaisesRegex(ValueError, "annotated approved release tag"):
            common_tag.authenticate(api, receipt, 30)
        receipt["pre_tag_approval_sha256"] = "c" * 64
        with patch.object(common_tag, "authorize_tag", return_value="c" * 64):
            common_tag.authenticate(api, receipt, 30)
            artifact = {"id": 700, "digest": "sha256:" + "d" * 64, "name": f"little-leaf-common-release-{SOURCE}-1",
                        "workflow_run": {"id": 30, "head_sha": SOURCE}}
            with patch.object(common_tag, "consume", return_value={"common": receipt, "common_origin": {"artifact": artifact}}):
                snapshot, scope = common_tag.prepare_desktop_custody_common(api, 30, Path("synthetic"))
            rows["actions/artifacts/20"]["expired"] = True
            with self.assertRaisesRegex(ValueError, "archive differs or expired"):
                common_tag.authenticate(api, receipt, 30)
            api.read.reset_mock()
            with patch.object(common_tag, "authorize", side_effect=ValueError("untrusted signature")):
                with self.assertRaisesRegex(ValueError, "untrusted signature"):
                    common_tag.consume_desktop_custody_common(api, snapshot, (b"grant", b"signature"))
                api.read.assert_not_called()
            with patch.object(common_tag, "authorize") as verify_scope:
                selection = common_tag.consume_desktop_custody_common(api, snapshot, (b"grant", b"signature"))
                self.assertEqual(verify_scope.call_args.kwargs["expected_scope"], scope)
                self.assertEqual(selection["kind"], "desktop-custody-common")
                self.assertEqual(selection["common_origin"]["artifact"], artifact)
                self.assertFalse(any(call.args[0].startswith("actions/artifacts/") for call in api.read.call_args_list))
                rows["actions/runs/10/attempts/1"]["head_branch"] = "feature"
                with self.assertRaisesRegex(ValueError, "exact-main qualification differs"):
                    common_tag.consume_desktop_custody_common(api, snapshot, (b"grant", b"signature"))
                rows["actions/runs/10/attempts/1"]["head_branch"] = "main"
            rows["actions/artifacts/20"]["expired"] = False
        receipt["release_plan"]["tag_object"] = "e" * 40
        with self.assertRaisesRegex(ValueError, "immutable tag"):
            common_tag.authenticate(api, receipt, 30)
        receipt["release_plan"]["tag_object"] = OBJECT
        rows["git/tags/" + OBJECT]["object"]["sha"] = "9" * 40
        with self.assertRaisesRegex(ValueError, "source differs"):
            common_tag.authenticate(api, receipt, 30)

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

    def test_protected_macos_supplier_is_required_before_unified_tagging(self):
        target = "macos-arm64"
        api = Mock()
        run = existing.run(106, SOURCE, "main", workflow=WORKFLOW)
        signed = {"id": 11, "name": f"desktop ({target}) / package-macos-distribution", "status": "completed",
                  "conclusion": "success", "run_id": 106, "run_attempt": 1, "completed_at": "2026-01-03T00:00:00Z"}
        ordinary = dict(signed, id=12, name=f"desktop ({target}) / package", conclusion="skipped")
        artifact = {"id": 20, "name": f"little-leaf-desktop-{target}-{SOURCE}-1",
                    "workflow_run": {"id": 106, "head_sha": SOURCE}, "expired": False,
                    "digest": "sha256:" + "d" * 64, "created_at": "2026-01-03T00:00:00Z",
                    "expires_at": "2099-01-03T00:00:00Z"}
        api.pages.side_effect = lambda path, key: [ordinary, signed] if key == "jobs" else [artifact]
        review = {"run_id": 106, "run_attempt": 1, "environment_id": 42, "reviewer_ids": [65]}
        with patch("release.release_authority.github_macos_signing_review", return_value=review) as approval:
            selected = desktop_artifact(api, "attempt", run, target, CUTOFF)
            self.assertEqual(selected["macos_signing_review"], review)
            self.assertEqual(selected["qualification_job_id"], signed["id"])
            approval.assert_called_once_with(api, 106, SOURCE)
            ordinary["conclusion"] = "success"
            with self.assertRaisesRegex(ValueError, "ambiguous job"):
                desktop_artifact(api, "attempt", run, target, CUTOFF)
            signed["conclusion"] = "failed"
            with self.assertRaisesRegex(ValueError, "ambiguous job"):
                desktop_artifact(api, "attempt", run, target, CUTOFF)
        with patch("release.unified_plan.desktop_run", return_value=("attempt", run)), \
                patch("release.unified_plan.desktop_artifact", return_value={**selected, "macos_signing_review": None}):
            api.pages.side_effect = None
            api.pages.return_value = [run]
            with self.assertRaisesRegex(ValueError, "protected Developer ID macOS supplier"):
                select_desktop(api, SOURCE, CUTOFF)

    def test_ordinary_pr_events_cannot_select_any_release_writer(self):
        root = Path(__file__).resolve().parents[2]
        workflows = root / ".github/workflows"
        for name in ("github-release", "release-itch", "deploy-firebase"):
            document = yaml.safe_load((workflows / (name + ".yml")).read_bytes())
            events = document.get("on", document.get(True))
            self.assertNotIn("pull_request", events)
        qualification = yaml.safe_load((workflows / "qualify-desktop.yml").read_bytes())
        events = qualification.get("on", qualification.get(True))
        self.assertEqual(events["push"], {"branches": ["main"]})
        self.assertEqual(qualification["jobs"]["desktop"]["with"]["retain"], "${{ github.event_name == 'push' }}")
        package = yaml.safe_load((workflows / "desktop-package.yml").read_bytes())
        self.assertTrue(any(step.get("if") == "inputs.retain" and "upload-artifact@" in step.get("uses", "")
                            for step in package["jobs"]["package"]["steps"]))
        document = yaml.safe_load((workflows / "ci.yml").read_bytes())
        guard = document["jobs"]["common_tag"]["if"]
        self.assertIn("github.event_name == 'push'", guard)
        self.assertIn("github.ref_type == 'tag'", guard)
        self.assertIn("github.event.created", guard)


if __name__ == "__main__":
    unittest.main()

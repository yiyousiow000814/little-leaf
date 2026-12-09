"""Test desktop custody and recovery with fixture packets and provider doubles."""

from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zipfile

from release import cloud_storage_recovery as recovery
from release import desktop_archive as desktop
from release import desktop_retention_evidence as retention
from release.firebase_release_gate import REPOSITORY
from release.unified_plan import REQUIRED

TAG = "v0.1.11"
TARGET = "linux-x64"
SOURCE = "b" * 40
TREE = "c" * 40
TAG_OBJECT = "d" * 40
TOOLCHAIN = "3" * 64
CUTOFF = "2026-01-03T01:00:00Z"
COPYRIGHT = b"test-only synthetic official copyright fixture\n"


def digest(to_hash):
    return hashlib.sha256(to_hash).hexdigest()


def json_bytes(value):
    return json.dumps(value, sort_keys=True, allow_nan=False).encode()


class MemoryNode:
    # Allow tests to exercise the production extractor/inventory with no file I/O.
    def __init__(self, entries, path=""):
        self.entries = entries
        self.path = PurePosixPath(path)
        self.name = self.path.name
        self.handle = None

    def __truediv__(self, child):
        return type(self)(self.entries, self.path / child)

    @property
    def parent(self):
        return type(self)(self.entries, self.path.parent)

    def mkdir(self, parents=False, exist_ok=False):
        if self.path in self.entries and not exist_ok:
            raise FileExistsError(self.path)
        self.entries[self.path] = None

    def read_bytes(self):
        return self.entries[self.path]

    def write_bytes(self, raw):
        self.entries[self.path] = raw

    def open(self, mode):
        assert mode == "rb"
        return io.BytesIO(self.read_bytes())

    def stat(self):
        return SimpleNamespace(st_size=len(self.read_bytes()))

    def iterdir(self):
        return (type(self)(self.entries, path) for path in self.entries
                if path != self.path and path.parent == self.path)

    # ZipFile accepts file objects and calls seek/tell/read; this wraps the exact bytes.
    def stream(self):
        if self.handle is None:
            self.handle = self.open("rb")
        return self.handle

    def read(self, *args):
        return self.stream().read(*args)

    def seek(self, *args):
        return self.stream().seek(*args)

    def tell(self):
        return self.stream().tell()

    def seekable(self):
        return True


@contextmanager
def temporary(*_args, **_kwargs):
    yield "/isolated"


def packet(*, attempt=2, extra=False, target=TARGET):
    binary = bytearray(64)
    if target == desktop.MACOS_TARGET:
        binary[:8] = b"\xcf\xfa\xed\xfe\x0c\0\0\x01"
        app = "LittleLeaf.app/Contents/"
        executable = app + "MacOS/LittleLeafCafe"
        members = {executable: bytes(binary), app + "Resources/LittleLeafCafe.pck": b"synthetic pack",
                   app + "Info.plist": b"synthetic bundle info",
                   app + "_CodeSignature/CodeResources": b"synthetic signature fixture"}
        signing = {"signing": "ad hoc verified", "notarization": "not requested"}
    else:
        assert target == TARGET
        binary[:7] = b"\x7fELF\x02\x01\x01"
        struct.pack_into("<HH", binary, 16, 2, 0x3E)
        executable = desktop.TARGETS[TARGET][2]
        members = {executable: bytes(binary), "LittleLeafCafe.pck": b"synthetic pack",
                   desktop.NOTICE: b"synthetic notice", desktop.ENGINE_COPYRIGHT: COPYRIGHT}
        signing = {}
    held = io.BytesIO()
    with zipfile.ZipFile(held, "w") as archive:
        for name, data in members.items():
            row = zipfile.ZipInfo(name)
            row.create_system = 3
            row.external_attr = (0o100755 if name == executable else 0o100644) << 16
            archive.writestr(row, data)
    archive = held.getvalue()
    smoke = json_bytes({
        "schema": "little-leaf-desktop-qualification-v1", "target": target,
        "source_commit": SOURCE, "source_tree": TREE, "run_id": 106, "run_attempt": attempt,
        "toolchain_sha256": TOOLCHAIN, "archive_sha256": digest(archive),
        "inventory": {name: {"bytes": len(value), "sha256": digest(value)} for name, value in members.items()},
        "rendered_frames": [10, 11], "profile": "synthetic", "startup": "passed",
        "cold_reopen": True, "notice_count": 2, **signing,
    })
    outer = io.BytesIO()
    with zipfile.ZipFile(outer, "w") as result:
        result.writestr("desktop.zip", archive)
        result.writestr("receipt.json", smoke)
        if extra:
            result.writestr("unexpected.dat", b"another packet format")
    return outer.getvalue(), archive, smoke


class ReleaseReads:
    def __init__(self):
        self.calls = []
        self.release_id = 77
        self.asset = None
        self.ref_object = TAG_OBJECT

    def read(self, path):
        self.calls.append(path)
        if path == f"git/ref/tags/{TAG}":
            return {"object": {"type": "tag", "sha": self.ref_object}}
        if path == "git/tags/" + self.ref_object:
            return {"object": {"type": "commit", "sha": SOURCE}}
        if path == f"releases/tags/{TAG}":
            return {"id": self.release_id, "tag_name": TAG, "draft": False, "prerelease": False}
        if path == "releases/77/assets?per_page=100&page=1":
            return [] if self.asset is None else [dict(self.asset)]
        raise AssertionError("Unexpected non-release lookup: " + path)


class DesktopRetentionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.api = ReleaseReads()
        self.selection = {
            "common": {"schema_version": 3, "release_tag": TAG, "source_commit": SOURCE,
                       "source_tree": TREE, "common_run_id": 30,
                       "release_plan": {"release_tag": TAG, "tag_object": TAG_OBJECT, "source_commit": SOURCE,
                        "source_tree": TREE, "toolchain_sha256": TOOLCHAIN, "channel": "stable",
                        "required_targets": list(REQUIRED), "desktop": {
                            "run_id": 106, "attempt": 2, "archives": {
                                t: {"artifact_id": index, "artifact_digest": "sha256:"+"4"*64}
                                for index, t in enumerate(desktop.TARGETS, 100)}}}},
            "common_origin": {
                "run": {"id": 30, "run_attempt": 1, "created_at": CUTOFF, "head_branch": TAG,
                        "head_sha": SOURCE, "path": retention.COMMON_WORKFLOW, "event": "push",
                        "status": "completed", "conclusion": "success",
                        "repository": {"full_name": REPOSITORY}, "head_repository": {"full_name": REPOSITORY}},
                "artifact": {"id": 40, "digest": "sha256:"+"5"*64,
                             "name": "little-leaf-common-release-"+SOURCE+"-1",
                             "workflow_run": {"id": 30, "head_sha": SOURCE}},
            },
        }
        self.set_packet(*packet())
        self.public = Mock(return_value=self.proof["archive"]["sha256"])
        self.escrow = Mock(return_value=None)
        self.authority = Mock(side_effect=self.current_grant)
        self.evidence = Mock(side_effect=lambda _id, _size: json_bytes(self.proof))

    def set_packet(self, outer, inner, smoke, *, target=TARGET):
        self.outer = outer
        self.selection["common"]["release_plan"]["desktop"]["archives"][target]["artifact_digest"] = "sha256:" + digest(outer)
        _, scope = retention.scope_for(self.selection, target, 77)
        basename = "little-leaf-" + TAG + "-" + target + ".zip"
        self.url = f"https://github.com/{REPOSITORY}/releases/download/{TAG}/{basename}"
        self.proof = {
            "schema": retention.EVIDENCE, "scope": scope,
            "supplier": {"job_id": 808, "job_completed_at": "2026-01-02T20:00:00Z",
                         "packet_created_at": "2026-01-02T20:00:00Z", "packet_expires_at": "2026-02-02T20:00:00Z",
                         "packet_bytes": len(outer)},
            "archive": {"name": basename, "sha256": digest(inner), "bytes": len(inner), "receipt_sha256": digest(smoke)},
            "public_asset": None, "escrow": None,
        }

    def present(self):
        self.proof["public_asset"] = {"id": 42, "url": self.url}
        self.api.asset = {"id": 42, "state": "uploaded", "name": self.proof["archive"]["name"],
                          "size": self.proof["archive"]["bytes"], "digest": "sha256:"+self.proof["archive"]["sha256"],
                          "browser_download_url": self.url}

    def current_grant(self, scope):
        return {"schema": retention.APPROVAL, "scope": scope, "evidence_id": "approved-id.1",
                "evidence_sha256": digest(json_bytes(self.proof)), "read_public": True, "read_escrow": True}

    def verify(self, target=TARGET):
        memory = {}
        with patch.object(retention, "Path", lambda p: MemoryNode(memory, p)), \
             patch.object(retention.tempfile, "TemporaryDirectory", temporary), \
             patch.object(desktop, "ENGINE_COPYRIGHT_SHA256", digest(COPYRIGHT)):
            return retention.reconcile_desktop(
                self.api, self.selection, target, 77, "/synthetic",
                authorize=self.authority, read_evidence=self.evidence, read_public=self.public, read_escrow=self.escrow)

    def test_custody_copies_original_then_recovers_without_supplier_or_publication(self):
        supplier = self.proof["supplier"]
        outer, inner, smoke = packet()
        self.assertEqual(outer, self.outer)
        object_info = {"id": "object.1", "retained_at": "2026-01-04T20:00:00Z"}
        store_original = Mock(return_value=object_info)
        self.escrow.return_value = outer
        artifact = {"qualification_job_id": supplier["job_id"],
                    "qualification_completed_at": supplier["job_completed_at"],
                    "created_at": supplier["packet_created_at"], "expires_at": "2099-02-02T20:00:00Z",
                    "size_in_bytes": len(outer)}
        def download(_, common, cutoff, target, folder, *, original):
            receipt = Mock()
            receipt.read_bytes.return_value = smoke
            original(artifact, outer, receipt)
            return None, self.proof["archive"]

        with tempfile.TemporaryDirectory() as tmp, patch.object(retention, "qualified_archive", side_effect=download), \
                patch.object(retention, "authorize_signature", return_value="c" * 64) as signed, \
                patch.object(desktop, "ENGINE_COPYRIGHT_SHA256", digest(COPYRIGHT)):
            folder = Path(tmp)
            plan = retention.capture_original(self.api, self.selection, TARGET, 77, folder / "plan",
                                              destination_id="custody", store_original=store_original)
            store_original.assert_not_called()
            signed.assert_not_called()
            saved = retention.capture_original(self.api, self.selection, TARGET, 77, folder / "capture",
                                               destination_id="custody", approval=(b"approval", b"signature"),
                                               store_original=store_original, read_escrow=self.escrow)
            self.assertEqual(signed.call_args.kwargs["expected_scope"], json.loads(plan))
            store_original.assert_called_once_with("custody", "sha256:" + digest(outer), outer)
            with patch.object(retention, "destination", side_effect=AssertionError("unexpected public Release access")):
                private = retention.capture_original(self.api, self.selection, TARGET, None, folder / "private",
                                                       destination_id="custody")
                self.assertIsNone(json.loads(private)["packet"]["scope"]["release_id"])
                copies = {}

                def store(_destination, sha, payload):
                    self.assertEqual(sha, "sha256:" + digest(payload))
                    locator = f"object.{len(copies)}"
                    copies[locator] = payload
                    return {**object_info, "id": locator}

                protected = json.loads(retention.capture_original(
                    self.api, self.selection, TARGET, None, folder / "protected", destination_id="custody",
                    approval=(b"approval", b"signature"), store_original=store, retain_receipt=True,
                    read_escrow=lambda locator, *_: copies[locator],
                    review={"run_id": 33, "run_attempt": 1, "environment_id": 9, "reviewer_ids": [10]}))
                protected_receipt = protected["receipt"]
                self.assertEqual(json.loads(copies[protected["receipt_escrow"]["id"]]), protected_receipt)
                self.assertEqual(copies[protected_receipt["packet"]["escrow"]["id"]], outer)
                self.assertEqual(protected_receipt["protected_review"]["run_id"], 33)
                self.assertEqual(protected_receipt["operation"], signed.call_args.kwargs["expected_scope"])
            self.proof = json.loads(saved)
            archive, record = retention.restore_original(
                self.api, self.selection, TARGET, 77, folder / "restore", authorize=self.authority,
                read_evidence=self.evidence, read_escrow=self.escrow)
            self.assertEqual(archive.read_bytes(), inner)
            self.assertEqual(record["sha256"], digest(inner))
            with patch.object(retention, "attach", return_value={"status": "verified"}) as upload:
                write_grant = (b"write-approval", b"write-signature")
                result = retention.publish_restored(
                    self.api, self.selection, TARGET, 77, folder / "republish", authorize=self.authority,
                    read_evidence=self.evidence, read_escrow=self.escrow, token="test-token", upload=Mock(),
                    publication_approval=write_grant, readback=self.public)
                self.assertEqual(result["status"], "verified")
                self.assertEqual(upload.call_args.args[3].read_bytes(), inner)
                self.assertEqual(upload.call_args.kwargs["approval"], write_grant)
            self.present()
            with self.assertRaisesRegex(ValueError, "cannot replace"):
                retention.restore_original(self.api, self.selection, TARGET, 77, folder / "conflict",
                                           authorize=self.authority, read_evidence=self.evidence,
                                           read_escrow=self.escrow)
            self.assertFalse((folder / "conflict").exists())
            self.escrow.return_value = b"not the recorded original"
            with self.assertRaisesRegex(ValueError, "failed provider readback"):
                retention.capture_original(self.api, self.selection, TARGET, 77, folder / "bad-copy",
                                           destination_id="custody", approval=(b"approval", b"signature"),
                                           store_original=store_original, read_escrow=self.escrow)
        self.assertTrue(all(not path.startswith("actions/") for path in self.api.calls))

    def test_common_snapshot_custody_binds_exact_bytes_and_provider(self):
        snapshot = json_bytes({"artifact": {"created_at": "2026-01-03T00:00:00Z", "expires_at": "2099-02-03T00:00:00Z"}})
        scope = {"operation": "read-desktop-custody-common", "snapshot_sha256": digest(snapshot), "common_run_id": 30}
        stored = {"id": "common.1", "retained_at": "2026-01-04T00:00:00Z"}
        writer = Mock(return_value=stored)
        self.escrow.return_value = snapshot
        with patch.object(retention, "prepare_desktop_custody_common", return_value=(snapshot, scope)), \
                patch.object(retention, "authorize_signature", return_value="c" * 64) as signed:
            plan = retention.capture_common_snapshot(self.api, 30, Path("fixture"), destination_id="custody")
            writer.assert_not_called()
            result = retention.capture_common_snapshot(
                self.api, 30, Path("fixture"), destination_id="custody", approval=(b"grant", b"signature"),
                store_original=writer, read_escrow=self.escrow)
            self.assertEqual(json.loads(plan), signed.call_args.kwargs["expected_scope"])
            self.assertEqual(json.loads(result)["escrow"], stored)
            writer.assert_called_once_with("custody", "sha256:" + digest(snapshot), snapshot)
            self.escrow.return_value = b"another original"
            with self.assertRaisesRegex(ValueError, "failed provider readback"):
                retention.capture_common_snapshot(
                    self.api, 30, Path("fixture"), destination_id="custody", approval=(b"grant", b"signature"),
                    store_original=writer, read_escrow=self.escrow)

            plan = retention.capture_common_snapshot(self.api, 30, Path("fixture"), destination_id="custody",
                                                      retain_receipt=True)
            self.assertIs(json.loads(plan)["retain_receipt"], True)
            copies = {}

            def store(_destination, expected, payload):
                self.assertEqual(expected, "sha256:" + digest(payload))
                locator = f"object.{len(copies)}"
                copies[locator] = payload
                return {"id": locator, "retained_at": stored["retained_at"]}

            result = json.loads(retention.capture_common_snapshot(
                self.api, 30, Path("fixture"), destination_id="custody", approval=(b"grant", b"signature"),
                store_original=store, read_escrow=lambda locator, *_: copies[locator], retain_receipt=True,
                review={"run_id": 31, "run_attempt": 1, "environment_id": 9, "reviewer_ids": [10]}))
            self.assertEqual(copies[result["receipt"]["escrow"]["id"]], snapshot)
            raw_receipt = copies[result["receipt_escrow"]["id"]]
            self.assertEqual(json.loads(raw_receipt), result["receipt"])
            self.assertEqual(result["receipt_digest"], "sha256:" + digest(raw_receipt))
            self.assertEqual(result["receipt"]["protected_review"]["run_id"], 31)
            self.assertEqual(result["receipt"]["approval_sha256"], "c" * 64)
            self.assertEqual(signed.call_args.kwargs["expected_scope"], json.loads(plan))

    def test_protected_cloud_recovery_uses_exact_generations_and_independent_publication(self):
        objects = {}

        def retain(raw):
            fingerprint = digest(raw)
            pointer = {"id": f"gcs.{fingerprint}.{len(objects) + 1}",
                       "digest": "sha256:" + fingerprint, "bytes": len(raw)}
            objects[pointer["id"]] = (pointer, raw)
            return pointer

        def read(locator, fingerprint, size):
            pointer, raw = objects[locator]
            self.assertEqual((fingerprint, size), (pointer["digest"], pointer["bytes"]))
            return raw

        snapshot = retain(b"authenticated common snapshot fixture")
        destination_id = "gcs.123.2678400.approved-custody"
        expires = "2026-02-02T20:00:00Z"
        retained_at = "2026-01-04T20:00:00Z"
        self.selection["common_origin"]["artifact"].update(created_at=CUTOFF, expires_at=expires)
        review = {"run_id": 70, "run_attempt": 1, "environment_id": 12, "reviewer_ids": [23]}
        capture_grant = (b"capture approval", b"signature")
        signed_evidence = retention.custody_attestation(
            capture_grant, review, datetime(2026, 1, 4, 20, tzinfo=timezone.utc), "c" * 64)
        capture_attempt = {"id": 70, "status": "completed", "conclusion": "success", "head_sha": SOURCE,
                           "created_at": "2026-01-04T19:55:00Z", "updated_at": "2026-01-04T20:05:00Z"}
        common_scope = recovery.desktop_custody_common_scope(
            objects[snapshot["id"]][1], self.selection["common"], self.selection["common_origin"]["artifact"])
        scope = {**common_scope, "custody_destination": destination_id,
                 "operation": "retain-desktop-custody-common",
                 "retain_receipt": True, "supplier_expires_at": expires}
        common = retain(json_bytes({"operation": scope, "escrow": {"id": snapshot["id"], "retained_at": retained_at},
                                   "snapshot_bytes": snapshot["bytes"], **signed_evidence}))
        packet_ref = retain(self.outer)
        self.proof["scope"]["release_id"] = None
        self.proof["escrow"] = {"id": packet_ref["id"], "retained_at": retained_at}
        desktop_scope = {"operation": "retain-original-desktop-packet", "custody_destination": destination_id,
                         "retain_receipt": True, "packet": {**self.proof, "escrow": None}}
        desktop_ref = retain(json_bytes({"operation": desktop_scope, "packet": self.proof, **signed_evidence}))
        original_read = self.api.read
        bundle = {"release_id": 77, "common_receipt": common, "desktop_receipt": desktop_ref}
        request = recovery.read_scope(bundle, destination_id, TAG, 30, TARGET)
        store = Mock()
        store.read_escrow.side_effect = read
        read_approval, common_approval = (b"read", b"sig"), (b"common", b"sig")
        publication = (b"publish", b"sig")
        with tempfile.TemporaryDirectory() as tmp, patch.object(desktop, "ENGINE_COPYRIGHT_SHA256", digest(COPYRIGHT)), \
                patch.object(recovery, "authorize", return_value="a" * 64) as signed, \
                patch.object(retention, "authorize_signature", return_value="c" * 64) as capture_signed, \
                patch.object(retention, "github_publication_review", return_value=review) as capture_review, \
                patch("release.delivery_summary.exact_job", return_value="success"), \
                patch.object(self.api, "read", side_effect=lambda path:
                             capture_attempt if path == "actions/runs/70/attempts/1" else original_read(path)), \
                patch.object(recovery, "consume_desktop_custody_common", return_value=self.selection) as consume, \
                patch.object(recovery, "attach", return_value={"status": "verified"}) as attach:
            folder = Path(tmp)
            signed.side_effect = ValueError("Unauthorized recovery")
            with self.assertRaisesRegex(ValueError, "Unauthorized recovery"):
                recovery.recover(self.api, store, request, read_approval, common_approval, folder / "unauthorized")
            store.read_escrow.assert_not_called()
            signed.side_effect = None
            plan = recovery.recover(self.api, store, request, read_approval, common_approval, folder / "plan")
            self.assertEqual(plan["status"], "original-restored-awaiting-publication")
            self.assertEqual(plan["publication_scope"]["asset"]["sha256"], self.proof["archive"]["sha256"])
            self.assertEqual(consume.call_args.args[2], common_approval)
            self.assertEqual(signed.call_args.kwargs["expected_scope"], request)
            self.assertEqual([call.kwargs["expected_scope"] for call in capture_signed.call_args_list], [scope, desktop_scope])
            self.assertEqual(capture_signed.call_args.args, capture_grant)
            attach.assert_not_called()
            capture_review.side_effect = [review, dict(review, reviewer_ids=[24])]
            with self.assertRaisesRegex(ValueError, "no matching protected review"):
                recovery.recover(self.api, store, request, read_approval, common_approval, folder / "wrong-review")
            attach.assert_not_called()
            capture_review.side_effect = None
            result = recovery.recover(self.api, store, request, read_approval, common_approval, folder / "write",
                                      token="synthetic", publication_approval=publication)
            self.assertEqual(result["status"], "verified")
            self.assertEqual(attach.call_args.kwargs["approval"], publication)
            self.assertEqual(attach.call_args.kwargs["expected_release_id"], 77)
            self.assertEqual(attach.call_args.args[3].read_bytes(), (folder / "plan" / "desktop.zip").read_bytes())
            self.present()
            recovery.recover(self.api, store, request, read_approval, common_approval, folder / "already-current")
            self.assertIsNone(attach.call_args.kwargs["upload"])
            self.api.asset["digest"] = "sha256:" + "0" * 64
            with self.assertRaisesRegex(ValueError, "conflicting"):
                recovery.recover(self.api, store, request, read_approval, common_approval, folder / "conflict",
                                 token="synthetic", publication_approval=publication)
            self.assertEqual(attach.call_count, 2)

            report_scope = recovery.desktop_report_scope(
                destination_id, TAG, 30, common, desktop_receipts=dict.fromkeys(desktop.TARGETS, desktop_ref))
            store.inspect_escrow.return_value = {**packet_ref, "retained_at": retained_at,
                                                 "retention_expires_at": expires}
            state = recovery.observe_desktop_custody(self.api, store, self.selection, report_scope)
            self.assertEqual(set(state), {TARGET})
            self.assertEqual(state[TARGET]["capture_run"], review["run_id"])
            self.assertEqual(state[TARGET]["archive"]["sha256"], self.proof["archive"]["sha256"])
            store.inspect_escrow.assert_called_once_with(packet_ref["id"], packet_ref["digest"], packet_ref["bytes"])

    def test_original_absent_is_not_rebuilt_or_read_from_public(self):
        result = self.verify()
        self.assertEqual(result["status"], "blocked-original-unavailable")
        self.assertIsNone(result["download_url"])
        self.assertFalse(result["publication_authorized"])
        self.public.assert_not_called()
        self.escrow.assert_not_called()
        self.assertTrue(all(not p.startswith("actions/") for p in self.api.calls))

    def test_existing_exact_historical_id_is_read_only_despite_original_expiry(self):
        self.present()
        result = self.verify()
        self.assertEqual(result["status"], "verified-present-read-only")
        self.assertFalse(result["publication_authorized"])
        self.assertFalse(result["supplier_substituted"])
        self.assertEqual(result["verified_asset_id"], 42)
        self.assertEqual(result["download_url"], self.url)
        self.public.assert_called_once_with(self.url, self.proof["archive"]["bytes"])
        self.escrow.assert_not_called()

    def test_mac_readback_after_expiry_confirms_bytes_not_public_qualification(self):
        target = desktop.MACOS_TARGET
        self.set_packet(*packet(target=target), target=target)
        self.public.return_value = self.proof["archive"]["sha256"]
        self.present()
        result = self.verify(target)
        self.assertEqual(result["status"], "bytes-match-public-macos-unqualified")
        self.assertEqual(result["archive_sha256"], self.proof["archive"]["sha256"])
        self.assertIsNone(result["verified_asset_id"])
        self.assertIsNone(result["download_url"])
        self.assertFalse(result["publication_authorized"])
        self.public.assert_called_once_with(self.url, self.proof["archive"]["bytes"])
        self.escrow.assert_not_called()

    def test_missing_evidence_binds_neither_new_asset_nor_upload(self):
        self.present()
        self.proof["public_asset"] = None
        with self.assertRaisesRegex(ValueError, "exact approved public"):
            self.verify()
        self.public.assert_not_called()

    def test_changed_release_asset_and_bytes_are_not_current_proof(self):
        self.present()
        for mode in ("tag", "release", "asset_id", "bytes"):
            with self.subTest(mode=mode):
                old = deepcopy(vars(self.api))

                def change(_url, _count):
                    if mode == "tag":
                        self.api.ref_object = "e" * 40
                    if mode == "release":
                        self.api.release_id = 99
                    if mode == "asset_id":
                        self.api.asset["id"] = 99
                    return "6" * 64 if mode == "bytes" else self.proof["archive"]["sha256"]

                self.public.side_effect = change
                with self.assertRaises(ValueError):
                    self.verify()
                vars(self.api).update(old)

    def test_wrong_or_unavailable_grant_declines_before_read(self):
        self.authority.side_effect = None
        for invalid in (None, True, {"schema": retention.APPROVAL, "scope": {}},
                        dict(self.current_grant(self.proof["scope"]), scope=dict(self.proof["scope"], supplier_attempt=1))):
            self.authority.return_value = invalid
            with self.assertRaisesRegex(ValueError, "Authenticated, target-bound"):
                self.verify()
        self.evidence.assert_not_called()
        self.assertFalse(self.api.calls)

    def test_corrupt_receipt_and_ordinary_pr_supplier_do_not_read_release(self):
        raw = json_bytes(self.proof)
        self.evidence.side_effect = None
        self.evidence.return_value = raw + b"\n"
        with self.assertRaisesRegex(ValueError, "approved pin"):
            self.verify()
        self.selection["common_origin"]["run"]["event"] = "pull_request"
        with self.assertRaisesRegex(ValueError, "trusted workflow"):
            self.verify()
        self.assertFalse(self.api.calls)

    def test_approval_changes_during_read_do_not_emit_verified_result(self):
        self.present()
        grant = self.current_grant(self.proof["scope"])
        self.authority.side_effect = [grant, dict(grant, evidence_id="replacement")]
        with self.assertRaisesRegex(ValueError, "approval changed"):
            self.verify()
        self.public.assert_called_once()

    def test_preserved_original_checks_actual_outer_and_native_archive_validators(self):
        self.proof["escrow"] = {"id": "test-original-packet", "retained_at": "2026-01-02T21:00:00Z"}
        self.escrow.return_value = self.outer
        result = self.verify()
        self.assertEqual(result["status"], "retained-verified-not-uploaded")
        self.assertIsNone(result["download_url"])
        self.assertFalse(result["publication_authorized"])
        self.escrow.assert_called_once_with("test-original-packet", "sha256:"+digest(self.outer), len(self.outer))
        self.public.assert_not_called()

    def test_preserved_mac_archive_is_native_qa_only_even_after_exact_revalidation(self):
        target = desktop.MACOS_TARGET
        self.set_packet(*packet(target=target), target=target)
        self.proof["escrow"] = {"id": "test-original-packet", "retained_at": "2026-01-02T21:00:00Z"}
        self.escrow.return_value = self.outer
        result = self.verify(target)
        self.assertEqual(result["status"], "retained-native-macos-qa-only")
        self.assertEqual(result["archive_sha256"], self.proof["archive"]["sha256"])
        self.assertIsNone(result["verified_asset_id"])
        self.assertIsNone(result["download_url"])
        self.assertFalse(result["publication_authorized"])
        self.escrow.assert_called_once()
        self.public.assert_not_called()

    def test_missing_retained_bytes_stays_blocked_and_unapproved_escrow_is_not_read(self):
        self.proof["escrow"] = {"id": "test-original-packet", "retained_at": "2026-01-02T21:00:00Z"}
        self.assertEqual(self.verify()["status"], "blocked-original-unavailable")
        self.escrow.assert_called_once()
        self.escrow.reset_mock()
        self.authority.side_effect = lambda scope: dict(self.current_grant(scope), read_escrow=False)
        self.assertEqual(self.verify()["status"], "blocked-original-unavailable")
        self.escrow.assert_not_called()

    def test_wrong_preserved_byte_content_packet_inventory_and_attempt_fail(self):
        for family in ("bytes", "inventory", "attempt"):
            with self.subTest(family=family):
                self.set_packet(*packet(attempt=1 if family == "attempt" else 2, extra=family == "inventory"))
                self.proof["escrow"] = {"id": "test-original-packet", "retained_at": "2026-01-02T21:00:00Z"}
                self.escrow.return_value = self.outer if family != "bytes" else b"x" + self.outer[1:]
                with self.assertRaisesRegex(ValueError, {
                    "bytes": "Artifact ZIP digest mismatch", "inventory": "Preserved packet inventory differs",
                    "attempt": "Desktop smoke source, attempt"
                }[family]):
                    self.verify()
        self.public.assert_not_called()

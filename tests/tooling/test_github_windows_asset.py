from contextlib import redirect_stdout
from dataclasses import replace
import hashlib
import io
import json
import unittest
from unittest.mock import Mock, patch
import zipfile

from qualification import windows_retained_packet as sealed_windows
from qualification.reuse_main_ci import GitHub
from release import github_windows_asset as windows


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def archive(files, comment=b""):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as zipped:
        for name, data in files.items():
            zipped.writestr(name, data)
        zipped.comment = comment
    return output.getvalue()


class WindowsAttachmentTests(unittest.TestCase):
    def setUp(self):
        self.tag, self.commit, self.tag_object = "v1.2.3", "a" * 40, "b" * 40
        self.tree = "d" * 40
        self.commit_record = {"sha": self.commit, "tree": {"sha": self.tree}}
        self.supplier = windows.Supplier(".github/workflows/windows-qualification.yml", "Qualify Windows")
        exe = bytearray(64)
        exe[:2] = b"MZ"
        exe[60] = 64
        self.files = {"LittleLeaf.exe": bytes(exe) + b"PE\0\0\x64\x86", "LittleLeaf.pck": b"GDPCfixture"}
        self.manifest = {"platform": windows.PLATFORM, "tag": self.tag, "source_commit": self.commit,
                         "source_tree": self.tree, "files": {name: {"sha256": digest(data)[7:], "bytes": len(data)}
                                   for name, data in self.files.items()}}
        self.run = {
            "id": 21, "run_attempt": 2, "workflow_id": 7, "path": self.supplier.workflow,
            "head_sha": self.commit, "head_branch": self.tag, "event": "push",
            "repository": {"full_name": windows.REPOSITORY},
            "head_repository": {"full_name": windows.REPOSITORY},
            "status": "completed", "conclusion": "success",
        }
        self.workflow = {"id": 7, "path": self.supplier.workflow}
        self.job = {"name": self.supplier.job, "status": "completed", "conclusion": "success"}
        self.ref = {"object": {"type": "tag", "sha": self.tag_object}}
        self.ref_commit = {"object": {"type": "commit", "sha": self.commit}}
        self.release = {"id": 51, "tag_name": self.tag, "draft": False}
        self.assets = []
        self.api = GitHub("offline-read")
        mocked = patch.object(self.api, "read", side_effect=self.read)
        self.read_mock = mocked.start()
        self.addCleanup(mocked.stop)
        mocked = patch.object(windows.http.client, "HTTPSConnection")
        self.connection = mocked.start()
        self.addCleanup(mocked.stop)
        self.package()

    def package(self, change_receipt=None, change_zip=None):
        self.data = archive(dict(self.files, **{"release-manifest.json": json.dumps(self.manifest)}),
                            comment=b"original Windows qualification ZIP")
        self.asset_digest = digest(self.data)
        receipt = {
            "schema": "little-leaf-windows-qualification-v1", "platform": windows.PLATFORM,
            "tag": self.tag, "source_commit": self.commit, "run_id": 21, "run_attempt": 2,
            "zip_digest": self.asset_digest,
            "startup": {"status": "passed", "zip_digest": self.asset_digest},
            "synthetic_save_reopen": {"status": "passed", "zip_digest": self.asset_digest,
                                      "profile": "synthetic", "cold_reopen": True},
        }
        if change_receipt:
            change_receipt(receipt)
        if change_zip:
            self.data = change_zip(self.data)
        self.packet = archive({windows.PAYLOAD: self.data, windows.RECEIPT: json.dumps(receipt)})
        self.artifact = {"id": 31, "digest": digest(self.packet), "expired": False,
                         "workflow_run": {"id": 21, "head_sha": self.commit},
                         "size_in_bytes": len(self.packet)}
        self.selection = windows.Selection(self.tag, self.commit, self.tag_object, 21, 2, 31,
                                           self.artifact["digest"])

    def read(self, path, binary=False, *, artifact_bytes=None):
        if path == "actions/artifacts/31/zip":
            self.assertTrue(binary)
            self.assertEqual(artifact_bytes, self.artifact["size_in_bytes"])
            return self.packet
        return {
            f"git/ref/tags/{self.tag}": self.ref,
            f"git/tags/{self.tag_object}": self.ref_commit,
            f"git/commits/{self.commit}": self.commit_record,
            "actions/workflows/windows-qualification.yml": self.workflow,
            "actions/runs/21/attempts/2": self.run,
            "actions/runs/21/attempts/2/jobs?per_page=100&page=1": {"jobs": [self.job]},
            "actions/artifacts/31": self.artifact,
            f"releases/tags/{self.tag}": self.release,
            "releases/51/assets?per_page=100&page=1": self.assets,
        }[path]

    def approval(self):
        return windows.ApprovedRelease(self.selection, self.supplier, self.release["id"], self.asset_digest)

    def asset(self, **overrides):
        return {"id": 61, "name": self.selection.asset_name, "digest": self.asset_digest,
                "size": len(self.data), "state": "uploaded", **overrides}

    def attach(self, **kwargs):
        return windows.attach_windows(self.api, self.selection, self.supplier, **kwargs)

    def test_original_producer_zip_survives_retention_and_consumer(self):
        original = sealed_windows.PackageBytes(
            self.data, self.files["LittleLeaf.exe"], self.files["LittleLeaf.pck"])
        expected = original.fingerprints()
        changed = sealed_windows.PackageBytes(
            self.data, original.executable, original.pack + b"changed").fingerprints()
        preconditions = dict(tag=self.tag, commit=self.commit, tree=self.tree, run_id=21,
                             attempt=2, inventory=self.manifest, tag_pattern=windows.TAG)
        # Represent only a prospective artifact, never a real approval or run.
        retain = Mock(side_effect=lambda payload, receipt: archive(
            {windows.PAYLOAD: payload, windows.RECEIPT: receipt}))

        def candidate(package, evidence):
            return retain(*sealed_windows.prepare_retained_packet(package, evidence, **preconditions))

        for invalid in (None, sealed_windows.SmokeSeal(expected, expected, None),
                        sealed_windows.SmokeSeal(expected, expected, changed)):
            with self.subTest(evidence=invalid), self.assertRaisesRegex(ValueError, "changed across native checks"):
                candidate(original, invalid)
        legacy = sealed_windows.PackageBytes(
            archive(dict(self.files, **{"manifest.json": json.dumps(self.manifest)})),
            original.executable, original.pack)
        with self.assertRaisesRegex(ValueError, "Missing or duplicate bound ZIP"):
            candidate(legacy, sealed_windows.SmokeSeal(*([legacy.fingerprints()] * 3)))
        retain.assert_not_called()

        self.packet = candidate(original, sealed_windows.SmokeSeal(expected, expected, expected))
        self.assertIs(retain.call_args.args[0], original.archive)
        self.artifact.update(digest=digest(self.packet), size_in_bytes=len(self.packet))
        self.selection = replace(self.selection, artifact_digest=self.artifact["digest"])
        payload, actual_digest = windows._qualified_zip(self.api, self.selection, self.supplier)
        self.assertEqual((payload, actual_digest), (original.archive, digest(original.archive)))
        self.assertFalse(any(call.args[0].startswith("releases/") for call in self.read_mock.call_args_list))
        self.connection.assert_not_called()

    def test_cli_dry_run_uses_read_only_path(self):
        args = ["--dry-run", "--tag", self.tag, "--commit", self.commit, "--tag-object", self.tag_object,
                "--run-id", "21", "--attempt", "2", "--artifact-id", "31",
                "--artifact-digest", self.artifact["digest"], "--workflow", self.supplier.workflow,
                "--job", self.supplier.job]
        with patch.object(windows, "GitHub", return_value=self.api), redirect_stdout(io.StringIO()) as output:
            windows.main(args)
        result = json.loads(output.getvalue())
        self.assertEqual((result["action"], result["digest"]), ("would-upload", self.asset_digest))
        self.connection.assert_not_called()

    def test_same_name_and_digest_is_no_op_with_or_without_approval(self):
        self.assets = [self.asset()]
        for kwargs in ({}, {"approval": self.approval(), "write_token": "offline-write"}):
            with self.subTest(kwargs=kwargs):
                self.assertEqual(self.attach(**kwargs)["action"], "no-op")
        self.connection.assert_not_called()

    def test_asset_inventory_reads_subsequent_pages(self):
        self.assets = [self.asset(id=asset_id, name=f"other-{asset_id}") for asset_id in range(100)]
        first_page_read = self.read_mock.side_effect

        def read_next_page(path, *args, **kwargs):
            if path == "releases/51/assets?per_page=100&page=2":
                return [self.asset()]
            return first_page_read(path, *args, **kwargs)

        self.read_mock.side_effect = read_next_page
        self.assertEqual(self.attach()["action"], "no-op")
        self.connection.assert_not_called()

    def test_conflict_or_unverifiable_asset_never_mutates(self):
        for asset in (self.asset(digest="sha256:" + "0" * 64),
                      self.asset(digest=None), self.asset(state="starter")):
            with self.subTest(asset=asset):
                self.assets = [asset]
                with self.assertRaisesRegex(ValueError, "conflicting or unverifiable"):
                    self.attach(approval=self.approval(), write_token="offline-write")
        self.connection.assert_not_called()

    def test_approval_must_bind_exact_selection_release_and_zip(self):
        for approval in (None, replace(self.approval(), release_id=52),
                         replace(self.approval(), asset_digest="sha256:" + "0" * 64),
                         replace(self.approval(), selection=replace(self.selection, attempt=1)),
                         replace(self.approval(), supplier=replace(self.supplier, job="Pilot"))):
            with self.subTest(approval=approval):
                with self.assertRaisesRegex(ValueError, "[Aa]pproval"):
                    self.attach(approval=approval, write_token="offline-write")
        with self.assertRaisesRegex(ValueError, "approval"):
            self.attach(approval=self.approval())
        self.connection.assert_not_called()

    def test_approved_attachment_posts_exact_retained_zip_and_confirms(self):
        connection = self.connection.return_value
        self.response(connection, 201, self.asset())
        connection.request.side_effect = lambda *args, **kwargs: self.assets.append(self.asset())
        result = self.attach(approval=self.approval(), write_token="offline-write")
        self.assertEqual((result["action"], result["asset_id"]), ("uploaded", 61))
        self.connection.assert_called_once_with("uploads.github.com", timeout=120)
        connection.request.assert_called_once()
        self.assertEqual(connection.request.call_args.args,
                         ("POST", f"/repos/{windows.REPOSITORY}/releases/51/assets?name={self.selection.asset_name}"))
        self.assertEqual(connection.request.call_args.kwargs["body"], self.data)
        connection.close.assert_called_once()

    def test_upload_race_and_uncertain_outcomes_never_retry(self):
        for status, asset, reason in (
            (422, {}, "HTTP 422"), (502, {}, "HTTP 502"),
            (201, self.asset(digest=None), "identity or digest"),
            (201, self.asset(), "changed during verification"),
        ):
            with self.subTest(status=status, reason=reason):
                connection = self.connection.return_value
                connection.reset_mock()
                self.response(connection, status, asset)
                with self.assertRaisesRegex(ValueError, reason):
                    self.attach(approval=self.approval(), write_token="offline-write")
                connection.request.assert_called_once()

    @staticmethod
    def response(connection, status, asset):
        response = connection.getresponse.return_value
        response.status = status
        response.read.return_value = json.dumps(asset).encode()

    def test_rejects_wrong_tag_run_job_and_artifact_provenance(self):
        for metadata, field, value in (
            (self.ref["object"], "sha", "c" * 40),
            (self.ref_commit["object"], "sha", "c" * 40),
            (self.workflow, "path", ".github/workflows/pilot.yml"),
            (self.run, "head_repository", {"full_name": "fork/little-leaf"}),
            (self.run, "workflow_id", 8), (self.run, "id", 22), (self.run, "run_attempt", 1),
            (self.run, "head_sha", "c" * 40), (self.run, "head_branch", "main"),
            (self.run, "event", "workflow_dispatch"), (self.run, "conclusion", "failure"),
            (self.job, "conclusion", "skipped"), (self.artifact, "id", 32),
            (self.artifact, "expired", True), (self.artifact, "digest", "sha256:" + "0" * 64),
            (self.artifact["workflow_run"], "id", 22),
            (self.artifact["workflow_run"], "head_sha", "c" * 40),
        ):
            with self.subTest(field=field, value=value), patch.dict(metadata, {field: value}):
                with self.assertRaises(ValueError):
                    self.attach(approval=self.approval(), write_token="offline-write")
        self.connection.assert_not_called()

    def test_rejects_outer_zip_tampering_and_unretained_pilot_package(self):
        self.packet = self.packet[:-1] + b"X"
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.attach()
        self.packet = archive({"pilot-log.txt": b"passed"})
        self.artifact.update(digest=digest(self.packet), size_in_bytes=len(self.packet))
        self.selection = replace(self.selection, artifact_digest=self.artifact["digest"])
        with self.assertRaisesRegex(ValueError, "retained Windows ZIP"):
            self.attach()

    def test_rejects_receipt_for_other_source_or_incomplete_windows_checks(self):
        for patch_fields in (
            {"platform": "linux-x86_64"}, {"tag": "v1.2.4"}, {"source_commit": "c" * 40},
            {"run_id": 22}, {"run_attempt": 1}, {"startup": None}, {"synthetic_save_reopen": None},
            {"startup": {"status": "passed", "zip_digest": "sha256:" + "0" * 64}},
        ):
            with self.subTest(fields=patch_fields):
                self.package(change_receipt=lambda receipt: receipt.update(patch_fields))
                with self.assertRaisesRegex(ValueError, "receipt"):
                    self.attach()

    def test_rejects_rezipped_payload_even_with_identical_members(self):
        def rezip(data):
            with zipfile.ZipFile(io.BytesIO(data)) as original:
                return archive({name: original.read(name) for name in original.namelist()})

        self.package(change_zip=rezip)
        with self.assertRaisesRegex(ValueError, "receipt"):
            self.attach()

    def test_rejects_changed_member_and_other_platform_manifest(self):
        self.files["LittleLeaf.pck"] += b"changed"
        self.package()
        with self.assertRaisesRegex(ValueError, "inventory hash/size"):
            self.attach()
        self.manifest["files"]["LittleLeaf.pck"] = {
            "bytes": len(self.files["LittleLeaf.pck"]), "sha256": digest(self.files["LittleLeaf.pck"])[7:]}
        self.manifest["platform"] = "linux-x86_64"
        self.package()
        with self.assertRaisesRegex(ValueError, "inventory identity"):
            self.attach()

    def test_rejects_wrong_or_missing_manifest_tree_with_valid_zip_digests(self):
        for tree in (None, "e" * 40):
            with self.subTest(tree=tree):
                if tree is None:
                    self.manifest.pop("source_tree", None)
                else:
                    self.manifest["source_tree"] = tree
                self.package()
                self.read_mock.reset_mock()
                with self.assertRaisesRegex(ValueError, "inventory identity"):
                    self.attach()
                paths = [call.args[0] for call in self.read_mock.call_args_list]
                self.assertEqual(paths.count(f"git/commits/{self.commit}"), 1)
                self.assertNotIn(f"releases/tags/{self.tag}", paths)
                self.connection.assert_not_called()

    def test_refuses_missing_or_malformed_canonical_tree_before_binary(self):
        for record in (None, [], {"sha": self.commit}, {"sha": self.commit, "tree": []},
                       {"sha": self.commit, "tree": {"sha": "bad"}},
                       {"sha": "e" * 40, "tree": {"sha": self.tree}}):
            with self.subTest(record=record):
                self.commit_record = record
                self.read_mock.reset_mock()
                with self.assertRaisesRegex(ValueError, "exact tagged Git source tree"):
                    self.attach()
                paths = [call.args[0] for call in self.read_mock.call_args_list]
                self.assertEqual(paths[-2:], ["actions/artifacts/31", f"git/commits/{self.commit}"])
                self.assertEqual(paths.count(f"git/commits/{self.commit}"), 1)
                self.assertNotIn("actions/artifacts/31/zip", paths)
                self.assertNotIn(f"releases/tags/{self.tag}", paths)
                self.connection.assert_not_called()

    def test_non_tagged_producer_stops_before_tree_lookup_or_destination(self):
        self.run["head_branch"] = "main"
        with self.assertRaisesRegex(ValueError, "run, attempt, tag or source"):
            self.attach()
        paths = [call.args[0] for call in self.read_mock.call_args_list]
        for path in (f"git/commits/{self.commit}", "actions/artifacts/31",
                     "actions/artifacts/31/zip", f"releases/tags/{self.tag}"):
            self.assertNotIn(path, paths)
        self.connection.assert_not_called()

    def test_rejects_wrong_pe_architecture_even_with_matching_hashes(self):
        self.files["LittleLeaf.exe"] = self.files["LittleLeaf.exe"][:-2] + b"\x4c\x01"
        self.manifest["files"]["LittleLeaf.exe"]["sha256"] = digest(self.files["LittleLeaf.exe"])[7:]
        self.package()
        with self.assertRaisesRegex(ValueError, "Windows x86-64 PE"):
            self.attach()

    def test_rejects_tag_change_and_draft_release_before_post(self):
        with patch.dict(self.release, draft=True):
            with self.assertRaisesRegex(ValueError, "published Release"):
                self.attach(approval=self.approval(), write_token="offline-write")

        original_read = self.read_mock.side_effect
        def read_then_move_tag(path, *args, **kwargs):
            result = original_read(path, *args, **kwargs)
            if path.startswith("releases/51/assets"):
                self.ref["object"]["sha"] = "c" * 40
            return result

        self.read_mock.side_effect = read_then_move_tag
        with self.assertRaisesRegex(ValueError, "tag object"):
            self.attach(approval=self.approval(), write_token="offline-write")
        self.connection.assert_not_called()


if __name__ == "__main__":
    unittest.main()

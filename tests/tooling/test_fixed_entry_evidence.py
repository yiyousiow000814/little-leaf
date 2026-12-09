import copy
from email.message import Message
import gzip
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from release import fixed_entry_evidence as fixed


class Response(io.BytesIO):
    def __init__(self, url, body, headers, *, status=200):
        super().__init__(body)
        self.url = url
        self.status = status
        self.headers = Message()
        for name, values in headers.items():
            for value in values:
                self.headers[name] = value

    def geturl(self):
        return self.url


class Hosting:
    def __init__(self):
        self.version = "sites/little-leaf-41e5d/versions/a"
        self.release = "sites/little-leaf-41e5d/releases/a"
        self.release_read_count = 0
        self.rotate = False
        self.rows = []
        self.calls = []

    def request(self, method, path):
        self.calls.append((method, path))
        assert method == "GET"
        if "/releases?" in path:
            self.release_read_count += 1
            name = self.release + "b" if self.rotate and self.release_read_count > 1 else self.release
            return {"releases": [{"name": name, "version": {"name": self.version}}]}
        if path.startswith(self.version + "/files?"):
            if "pageToken=page2" in path:
                return {"files": self.rows[1:]}
            return {"files": self.rows[:1], "nextPageToken": "page2"}
        raise AssertionError(path)


class FixedEntryTests(unittest.TestCase):
    def setUp(self):
        self.hosting = Hosting()
        origin = fixed.ORIGIN.rstrip("/")
        self.path = "/itch/releases/v0.1.11/" + "a" * 40 + "/"
        self.identity = {
            "target": fixed.TARGET, "scope": fixed.SCOPE, "origin": origin, "path": self.path,
            "tag": "v0.1.11", "tag_object": "b" * 40, "version": "0.1.11", "source_commit": "a" * 40,
            "source_tree": "c" * 40, "common_run": 71, "common_attempt": 1,
            "common_artifact_digest": "sha256:" + "d" * 64, "source_web_manifest_sha256": "e" * 64,
            "variant_run": 73, "variant_attempt": 1, "variant_artifact": 76,
            "variant_artifact_digest": "sha256:" + "f" * 64, "variant_manifest_sha256": "1" * 64,
        }
        self.marker = {
            **{k: self.identity[k] for k in ("tag", "version", "source_commit", "source_tree")},
            "runtime_origin": origin, "runtime_path": self.path,
        }
        self.assets = {name: name.encode("ascii") for name in fixed.REQUIRED_ASSETS}
        self.assets["hosting-release.json"] = fixed.canonical(self.marker)
        records = {}
        for name, body in self.assets.items():
            headers = {key: [] for key in fixed.HEADERS}
            headers["cache-control"] = ["no-store" if name.endswith(".json") else "no-cache"]
            if name == "index.html":
                headers["content-security-policy"] = [fixed.FRAME_POLICY]
            if name.endswith(".wasm"):
                headers["content-type"] = ["application/wasm"]
            records[name] = {"sha256": fixed.digest(body), "size": len(body), "headers": headers,
                             "gzip_sha256": fixed.digest(gzip.compress(body, mtime=0))}
        alias = {k: copy.deepcopy(v) for k, v in records["index.html"].items() if k != "gzip_sha256"}
        self.packet = {"schema_version": 1, "identity": copy.deepcopy(self.identity), "files": records, "alias": alias}
        self.hosting.rows = [{"path": self.path + name, "status": "ACTIVE", "hash": rec["gzip_sha256"]}
                             for name, rec in records.items()]
        self.hosting.rows += [{"path": "/itch/index.html", "status": "ACTIVE", "hash": "9" * 64}]
        self.opened = []
        self.variants = {}

    def _reader(self, target):
        self.assertEqual(target, "web-itch-fixed")
        raw = fixed.canonical(self.packet)
        return dict(self.identity, fixed_manifest_sha256=fixed.digest(raw)), raw

    def _open(self, url):
        self.opened.append(url)
        tail = url.removeprefix(fixed.ORIGIN.rstrip("/") + self.path)
        body = self.assets[tail or "index.html"]
        rec = self.packet["files"][tail] if tail else self.packet["alias"]
        headers = rec["headers"]
        variant = self.variants.get(tail, {})
        return Response(variant.get("url", url), variant.get("body", body),
                        variant.get("headers", headers), status=variant.get("status", 200))

    def _verify(self):
        return fixed.collect_fixed_entry_evidence(read_approved_packet=self._reader,
                                                  hosting_api=self.hosting, open_response=self._open)

    def test_unwired_does_not_call_hosting_or_open_response(self):
        result = fixed.collect_fixed_entry_evidence(hosting_api=self.hosting, open_response=self._open)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(self.hosting.calls, [])
        self.assertEqual(self.opened, [])
        missing = fixed.collect_fixed_entry_evidence(read_approved_packet=lambda _: None,
                                                     hosting_api=self.hosting, open_response=self._open)
        self.assertEqual(missing["status"], "unavailable")
        self.assertEqual(self.hosting.calls, [])

    def test_reads_exact_complete_scope_and_alias(self):
        result = self._verify()
        self.assertEqual(result["status"], "observed-fixed-entry")
        self.assertEqual(result["hosting_release"], self.hosting.release)
        self.assertEqual(result["fixed_manifest_sha256"], fixed.digest(fixed.canonical(self.packet)))
        self.assertFalse(result["browser_verified"])
        self.assertFalse(result["authorization_issued"])
        self.assertEqual(self.opened[-1], fixed.ORIGIN.rstrip("/") + self.path)
        self.assertEqual(len(self.opened), len(self.assets) + 1)
        self.assertEqual([verb for verb, _ in self.hosting.calls], ["GET"] * 4)

    def test_prepared_manifest_binds_qualified_bytes_headers_and_hosting_revision(self):
        identity = self.identity
        common = {"schema_version": 3, "release_tag": identity["tag"],
                  "release_plan": {"tag_object": identity["tag_object"]},
                  "version": identity["version"], "source_commit": identity["source_commit"],
                  "source_tree": identity["source_tree"], "common_run_id": identity["common_run"],
                  "common_attempt": identity["common_attempt"],
                  "web_manifest_sha256": identity["source_web_manifest_sha256"]}
        proof = {"common": common, "common_origin": {"artifact": {"digest": identity["common_artifact_digest"]}},
                 "same_page": {"embedded_sha256": {name: rec["sha256"] for name, rec in self.packet["files"].items()}}}
        variant_manifest = {"common_tag_reuse": proof}
        raw_variant = fixed.canonical(variant_manifest)
        self.packet["identity"]["variant_manifest_sha256"] = fixed.digest(raw_variant)
        origin = {"run": {"id": identity["variant_run"], "run_attempt": identity["variant_attempt"]},
                  "artifact": {"id": identity["variant_artifact"], "digest": identity["variant_artifact_digest"]}}

        def consume(_, run, folder):
            self.assertEqual(run, identity["variant_run"])
            folder.mkdir()
            (folder/"firebase-variant-manifest.json").write_bytes(raw_variant)
            public = folder / "public" / self.path.strip("/")
            public.mkdir(parents=True)
            for name, body in self.assets.items():
                (public / name).write_bytes(body)
            return variant_manifest, origin

        with tempfile.TemporaryDirectory() as scratch, patch.object(fixed, "consume_qualified", side_effect=consume), \
                patch.object(fixed, "authorize", return_value="0" * 64) as authorize:
            variant = Path(scratch)
            wrong = copy.deepcopy(self.packet)
            wrong["files"]["index.wasm"]["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "exact qualified embedded files"):
                fixed.verify_qualified_fixed_entry(None, identity["variant_run"], variant/"wrong",
                                                   fixed.canonical(wrong), b"approval", b"signature",
                                                   self.hosting, open_response=self._open)
            self.assertEqual(self.hosting.calls, [])
            authorize.assert_not_called()
            raw, scope = fixed.prepare_qualified_fixed_entry(
                None, identity["variant_run"], variant/"planned", self.hosting, open_response=self._open)
            self.assertEqual(raw, fixed.canonical(self.packet))
            self.assertEqual(scope["expected_hosting"], {"release": self.hosting.release, "version": self.hosting.version})
            authorize.assert_not_called()
            result = fixed.verify_qualified_fixed_entry(None, identity["variant_run"], variant/"exact",
                                                       raw, b"approval", b"signature",
                                                       self.hosting, open_response=self._open)
            self.assertEqual(result["status"], "observed-fixed-entry")
            self.assertEqual(result["readback_approval_sha256"], "0" * 64)
            self.assertEqual(authorize.call_args.kwargs["expected_scope"], scope)
            self.hosting.release_read_count = 0
            self.hosting.rotate = True
            self.opened.clear()
            with self.assertRaisesRegex(ValueError, "changed before verification"):
                fixed.verify_qualified_fixed_entry(None, identity["variant_run"], variant/"changed",
                                                   raw, b"approval", b"signature",
                                                   self.hosting, open_response=self._open)
            self.assertEqual(self.opened, [])
            with self.assertRaisesRegex(ValueError, "changed during observation"):
                self.hosting.release_read_count = 0
                fixed.prepare_qualified_fixed_entry(
                    None, identity["variant_run"], variant/"stale", self.hosting, open_response=self._open)

            self.hosting.rotate = False
            self.variants["index.wasm"] = {"body": b"other.wasm"}
            with self.assertRaisesRegex(ValueError, "Public payload bytes differ"):
                fixed.prepare_qualified_fixed_entry(
                    None, identity["variant_run"], variant/"bad-bytes", self.hosting, open_response=self._open)
            self.variants.clear()
            self.variants[""] = {"headers": dict(self.packet["alias"]["headers"], **{
                "x-frame-options": ["DENY"]})}
            with self.assertRaisesRegex(ValueError, "frame entry header policy"):
                fixed.prepare_qualified_fixed_entry(
                    None, identity["variant_run"], variant/"bad-headers", self.hosting, open_response=self._open)

            origin["run"]["run_attempt"] = 2
            self.hosting.calls.clear()
            with self.assertRaisesRegex(ValueError, "first qualified Firebase supplier attempt"):
                fixed.prepare_qualified_fixed_entry(
                    None, identity["variant_run"], variant/"rerun", self.hosting, open_response=self._open)
            self.assertEqual(self.hosting.calls, [])

    def test_wrong_scope_or_variant_attempt_fails_before_network(self):
        for key, change in (("target", "web-itch"), ("variant_attempt", 8), ("source_tree", "8" * 40)):
            with self.subTest(key=key):
                orig = self.packet["identity"][key]
                self.packet["identity"][key] = change
                with self.assertRaisesRegex(ValueError, "approval and fixed manifest differ"):
                    self._verify()
                self.packet["identity"][key] = orig
        self.assertEqual(self.hosting.calls, [])

    def test_equal_unapproved_path_rejected_even_when_manifest_and_callback_match(self):
        self.identity["path"] = self.packet["identity"]["path"] = self.path + "index.html"
        with self.assertRaisesRegex(ValueError, "Exact origin, tag, source, scope, path and attempt"):
            self._verify()
        self.assertEqual(self.hosting.calls, [])

    def test_wrong_manifest_digest_or_noncanonical_bytes_refused(self):
        approval, raw = self._reader(fixed.TARGET)
        def run(packet):
            return fixed.collect_fixed_entry_evidence(read_approved_packet=lambda _: packet,
                                                     hosting_api=self.hosting, open_response=self._open)
        with self.assertRaisesRegex(ValueError, "qualified fixed manifest"):
            run((approval, raw + b" "))
        crooked = json.dumps(self.packet).encode()
        with self.assertRaisesRegex(ValueError, "canonical fixed manifest"):
            run((dict(approval, fixed_manifest_sha256=fixed.digest(crooked)), crooked))
        self.assertEqual(self.hosting.calls, [])

    def test_aggregate_cap_including_directory_alias_precedes_all_observations(self):
        # Five real, legal individual sizes. Total exactly at limit before the alias.
        self.packet["files"]["index.wasm"]["size"] = fixed.MAX_FILE
        self.packet["files"]["index.pck"]["size"] = (fixed.MAX_TOTAL_BYTES - fixed.MAX_FILE
                                                        - sum(self.packet["files"][name]["size"] for name in
                                                              ("index.html", "index.js", "hosting-release.json")))
        self.assertLessEqual(self.packet["files"]["index.pck"]["size"], fixed.MAX_FILE)
        self.assertEqual(sum(record["size"] for record in self.packet["files"].values()), fixed.MAX_TOTAL_BYTES)
        with self.assertRaisesRegex(ValueError, "aggregate decoded size limit"):
            self._verify()
        self.assertEqual(self.hosting.calls, [])
        self.assertEqual(self.opened, [])

    def test_provider_rejects_extra_asset(self):
        self.hosting.rows.append({"path": self.path + "extra.js", "status": "ACTIVE", "hash": "a" * 64})
        with self.assertRaisesRegex(ValueError, "Active fixed Hosting inventory differs"):
            self._verify()
        self.assertEqual(self.opened, [])

    def test_provider_release_switch_refused_even_when_version_unchanged(self):
        self.hosting.rotate = True
        with self.assertRaisesRegex(ValueError, "release changed during verification"):
            self._verify()

    def test_default_transport_asks_for_identity_and_refuses_redirects(self):
        with patch.object(fixed, "build_opener") as builder:
            url = fixed.ORIGIN.rstrip("/") + self.path
            fixed._public_open(url)
            handler = builder.call_args.args[0]
            with self.assertRaisesRegex(ValueError, "Unexpected public entry redirect"):
                handler.redirect_request(None, None, 302, "Found", {}, fixed.ORIGIN)
            req = builder.return_value.open.call_args.args[0]
            self.assertEqual(req.get_full_url(), url)
            self.assertEqual(req.get_header("Accept-encoding"), "identity")
            self.assertEqual(req.get_header("Cache-control"), "no-cache")

    def test_no_redirect_and_new_http_identity_signals(self):
        self.variants["index.wasm"] = {"url": fixed.ORIGIN + "itch/index.wasm"}
        with self.assertRaisesRegex(ValueError, "direct exact public"):
            self._verify()
        self.variants["index.wasm"] = {"headers": dict(self.packet["files"]["index.wasm"]["headers"],
                                                       **{"content-encoding": ["gzip"]})}
        with self.assertRaisesRegex(ValueError, "direct exact public"):
            self._verify()

    def test_same_length_mutation_and_duplicate_policy_header_refused(self):
        self.variants["index.wasm"] = {"body": b"Xndex.wasm"}
        with self.assertRaisesRegex(ValueError, "Public payload bytes differ"):
            self._verify()
        self.variants.clear()
        headers = copy.deepcopy(self.packet["alias"]["headers"])
        headers["cache-control"].append("public")
        self.variants[""] = {"headers": headers}
        with self.assertRaisesRegex(ValueError, "Public effective headers differ"):
            self._verify()

    def test_marker_wrong_identity_rejected_despite_matching_file_hashes(self):
        body = fixed.canonical(dict(self.marker, source_commit="7" * 40))
        self.assets["hosting-release.json"] = body
        record = self.packet["files"]["hosting-release.json"]
        record.update(size=len(body), sha256=fixed.digest(body),
                      gzip_sha256=fixed.digest(gzip.compress(body, mtime=0)))
        next(row for row in self.hosting.rows if row["path"].endswith("hosting-release.json"))["hash"] = record["gzip_sha256"]
        with self.assertRaisesRegex(ValueError, "Public release marker identity differs"):
            self._verify()


if __name__ == "__main__":
    unittest.main()

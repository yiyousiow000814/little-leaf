"""Cloud Storage custody protocol checks, with no network traffic."""

from datetime import datetime, timedelta, timezone
import hashlib
from io import BytesIO
import json
import unittest
from urllib.error import HTTPError
from urllib.parse import parse_qs, unquote, urlsplit

from release.cloud_storage_custody import CloudStorageCustody, PREFIX


class Response(BytesIO):
    status = 200

    def __init__(self, url, data):
        super().__init__(data)
        self.url = url

    def geturl(self):
        return self.url


class CloudStorageCustodyTests(unittest.TestCase):
    def setUp(self):
        self.payload = b"original immutable desktop packet"
        self.digest = "sha256:" + hashlib.sha256(self.payload).hexdigest()
        self.destination = "gcs.123.2678400.approved-custody"
        self.bucket = {"name": "approved-custody", "projectNumber": "123",
                       "retentionPolicy": {"isLocked": True, "retentionPeriod": "2678400"},
                       "iamConfiguration": {"publicAccessPrevention": "enforced",
                                            "uniformBucketLevelAccess": {"enabled": True}}}
        now = datetime.now(timezone.utc)
        self.object = {"bucket": "approved-custody", "name": PREFIX + self.digest[7:], "generation": "456",
                       "size": str(len(self.payload)),
                       "timeCreated": now.isoformat().replace("+00:00", "Z"),
                       "retentionExpirationTime": (now + timedelta(days=31)).isoformat().replace("+00:00", "Z")}
        self.remote_bytes = self.payload
        self.calls = []
        self.conflict = False
        self.store = CloudStorageCustody(self.destination, "test-no-network", open_response=self.open)

    def open(self, request, *, timeout):
        url = urlsplit(request.full_url)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        method = request.get_method()
        self.assertEqual(url.netloc, "storage.googleapis.com")
        self.calls.append((method, url.path, query))
        if method == "POST":
            self.assertEqual(request.data, self.payload)
            self.assertEqual(query, {"uploadType": "media", "name": self.object["name"], "ifGenerationMatch": "0"})
            if self.conflict:
                raise HTTPError(request.full_url, 412, "Existing object", {}, BytesIO())
            body = self.object
        elif url.path == "/storage/v1/b/approved-custody":
            body = self.bucket
        else:
            self.assertEqual(unquote(url.path.split("/o/", 1)[1]), self.object["name"])
            if query:
                self.assertEqual(query["generation"], "456")
                self.assertEqual(query["ifGenerationMatch"], "456")
            if query.get("alt") == "media":
                return Response(request.full_url, self.remote_bytes)
            body = self.object
        return Response(request.full_url, json.dumps(body).encode())

    def test_create_only_and_generation_pinned_readback(self):
        for existing in (False, True):
            with self.subTest(existing=existing):
                self.calls.clear()
                self.conflict = existing
                result = self.store.store_original(self.destination, self.digest, self.payload)
                self.assertEqual(result["id"], "gcs." + self.digest[7:] + ".456")
                self.assertEqual(self.store.read_escrow(result["id"], self.digest, len(self.payload)), self.payload)
                self.assertEqual([verb for verb, _, _ in self.calls].count("POST"), 1)
                self.assertTrue(all(verb in ("POST", "GET") for verb, _, _ in self.calls))

    def test_conflicting_bytes_at_existing_generation_are_refused(self):
        self.conflict = True
        stored = self.store.store_original(self.destination, self.digest, self.payload)
        self.remote_bytes = b"A" * len(self.payload)
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            self.store.read_escrow(stored["id"], self.digest, len(self.payload))

    def test_custody_inspection_checks_locked_generation_without_reading_media(self):
        locator = "gcs." + self.digest[7:] + ".456"
        inspected = self.store.inspect_escrow(locator, self.digest, len(self.payload))
        self.assertEqual(inspected["id"], locator)
        self.assertEqual(inspected["retained_at"], self.object["timeCreated"])
        self.assertEqual(inspected["retention_expires_at"], self.object["retentionExpirationTime"])
        self.assertTrue(all(verb == "GET" and query.get("alt") != "media" for verb, _, query in self.calls))

    def test_mismatched_bucket_lock_and_packet_refused_before_write(self):
        self.bucket["retentionPolicy"]["isLocked"] = False
        with self.assertRaisesRegex(ValueError, "locked private retention"):
            self.store.store_original(self.destination, self.digest, self.payload)
        self.assertEqual([verb for verb, _, _ in self.calls], ["GET"])
        self.calls.clear()
        with self.assertRaisesRegex(ValueError, "original bytes differ"):
            self.store.store_original(self.destination, self.digest, b"different bytes")
        self.assertEqual(self.calls, [])
        with self.assertRaisesRegex(ValueError, "outlast the original"):
            CloudStorageCustody("gcs.123.60.approved-custody", "test-no-network")

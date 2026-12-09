"""Create-only Cloud Storage transport for approved release custody callbacks."""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, build_opener

from .common_tag import consume
from .desktop_retention_evidence import MAX_PACKET, capture_common_snapshot, capture_original
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import TARGETS, destination
from .release_authority import GITHUB_PUBLICATION_WORKFLOW, MAX_BYTES, canonical, github_publication_review
from .unified_plan import timestamp, validate_plan
from .verify_web_destination import NoRedirect
from qualification.reuse_main_ci import GitHub

ORIGIN = "https://storage.googleapis.com"
DESTINATION = r"gcs\.([1-9][0-9]{0,19})\.([1-9][0-9]{0,9})\.([a-z0-9][a-z0-9-]{1,61}[a-z0-9])"
DIGEST = r"sha256:([0-9a-f]{64})"
GENERATION = r"[1-9][0-9]{0,19}"
PREFIX = "little-leaf/release-custody/v1/"
MAX_METADATA = 64 * 1024
SUPPLIER_RETENTION_SECONDS = 30 * 24 * 60 * 60


def destination_parts(destination_id):
    match = re.fullmatch(DESTINATION, destination_id)
    require(match is not None, "Expected a reviewed Cloud Storage project, retention period and bucket")
    project, seconds, bucket = match.groups()
    minimum = int(seconds)
    require(minimum > SUPPLIER_RETENTION_SECONDS, "Custody retention must outlast the original Actions retention")
    return project, minimum, bucket


def approval_bytes(name):
    encoded = os.environ.get(name, "")
    require(0 < len(encoded) <= 2 * MAX_BYTES, "Expected a bounded signed custody grant")
    return base64.b64decode(encoded, validate=True)


class CloudStorageCustody:
    def __init__(self, destination_id, token, *, open_response=None):
        require(bool(token), "Expected a short-lived Cloud Storage credentials token")
        self.destination_id = destination_id
        self.project, self.minimum_retention, self.bucket = destination_parts(destination_id)
        self.token = token
        self.open_response = open_response or build_opener(NoRedirect()).open

    def _request(self, method, path, query=None, *, payload=None, limit=MAX_METADATA):
        url = ORIGIN + path + (("?" + urlencode(query)) if query else "")
        headers = {"Authorization": "Bearer " + self.token, "Accept-Encoding": "identity"}
        if payload is not None:
            headers["Content-Type"] = "application/octet-stream"
        try:
            with self.open_response(Request(url, data=payload, headers=headers, method=method), timeout=180) as response:
                require(response.status == 200 and response.geturl() == url,
                        "Unexpected Cloud Storage response for the approved custody operation")
                data = response.read(limit + 1)
        except HTTPError as error:
            error.close()
            if method == "POST" and error.code == 412:
                return None
            raise RuntimeError(f"Cloud Storage custody {method} failed (HTTP {error.code})") from None
        require(len(data) <= limit, "Cloud Storage response exceeds the custody byte limit")
        return data

    def _check_bucket(self):
        value = json.loads(self._request("GET", f"/storage/v1/b/{self.bucket}"))
        iam = value.get("iamConfiguration", {})
        policy = value.get("retentionPolicy", {})
        seconds = policy.get("retentionPeriod", "")
        require(value.get("name") == self.bucket and value.get("projectNumber") == self.project
                and iam.get("publicAccessPrevention") == "enforced"
                and iam.get("uniformBucketLevelAccess", {}).get("enabled") is True
                and policy.get("isLocked") is True and isinstance(seconds, str)
                and re.fullmatch(r"[1-9][0-9]{0,9}", seconds)
                and int(seconds) >= self.minimum_retention,
                "The approved Cloud Storage bucket or locked private retention policy differs")

    def _object(self, digest):
        match = re.fullmatch(DIGEST, digest)
        require(match is not None, "Expected an exact custody SHA-256 digest")
        name = PREFIX + match[1]
        return name, f"/storage/v1/b/{self.bucket}/o/{quote(name, safe='')}"

    def _generation(self, metadata, name, size):
        generation = metadata.get("generation", "")
        require(metadata.get("bucket") == self.bucket and metadata.get("name") == name
                and metadata.get("size") == str(size) and re.fullmatch(GENERATION, generation),
                "Cloud Storage did not confirm the exact object and generation")
        created = timestamp(metadata["timeCreated"])
        until = timestamp(metadata["retentionExpirationTime"])
        require((until - created).total_seconds() >= self.minimum_retention
                and until > datetime.now(timezone.utc), "Custody object retention is insufficient or expired")
        return generation

    def store_original(self, destination_id, digest, payload):
        name, path = self._object(digest)
        require(destination_id == self.destination_id and 0 < len(payload) <= MAX_PACKET
                and hashlib.sha256(payload).hexdigest() == digest.removeprefix("sha256:"),
                "Custody destination or original bytes differ from the approved scope")
        self._check_bucket()
        response = self._request("POST", f"/upload/storage/v1/b/{self.bucket}/o",
                                 {"uploadType": "media", "name": name, "ifGenerationMatch": "0"}, payload=payload)
        if response is None:
            # A previous write won the create-only precondition. Read that generation without modifying it.
            response = self._request("GET", path)
        record = json.loads(response)
        generation = self._generation(record, name, len(payload))
        return {"id": f"gcs.{digest.removeprefix('sha256:')}.{generation}", "retained_at": record["timeCreated"]}

    def read_escrow(self, locator, digest, size):
        name, path = self._object(digest)
        match = re.fullmatch(r"gcs\.([0-9a-f]{64})\.(" + GENERATION + r")", locator)
        require(match is not None and match[1] == digest.removeprefix("sha256:")
                and type(size) is int and 0 < size <= MAX_PACKET, "Invalid exact Cloud Storage generation locator")
        self._check_bucket()
        selected = {"generation": match[2], "ifGenerationMatch": match[2]}
        metadata = json.loads(self._request("GET", path, selected))
        require(self._generation(metadata, name, size) == match[2], "Custody generation changed during readback")
        payload = self._request("GET", path, {**selected, "alt": "media"}, limit=size)
        require(len(payload) == size and hashlib.sha256(payload).hexdigest() == match[1],
                "Custody generation bytes differ from the original SHA-256")
        return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=int)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--target", required=True, choices=("none", *TARGETS))
    parser.add_argument("--destination", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    destination_parts(args.destination)
    api = GitHub(os.environ["GH_TOKEN"])
    if args.write:
        require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
                and os.environ.get("GITHUB_WORKFLOW_REF") ==
                f"{REPOSITORY}/{GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main",
                "Custody writes require a protected exact-main workflow attempt")
        review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])
        store = CloudStorageCustody(args.destination, os.environ["CUSTODY_ACCESS_TOKEN"])
        options = {"approval": (approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE")),
                   "store_original": store.store_original, "read_escrow": store.read_escrow}
    else:
        options = {}
    options.update(destination_id=args.destination, retain_receipt=True)
    with tempfile.TemporaryDirectory(prefix="little-leaf-custody-") as scratch:
        folder = Path(scratch)
        if args.target == "none":
            evidence = capture_common_snapshot(api, args.run, folder / "common", expected_tag=args.tag, **options)
        else:
            selection = consume(api, args.run, folder / "common")
            plan = validate_plan(selection["common"]["release_plan"])
            require(plan["release_tag"] == args.tag, "Custody selection belongs to another tag")
            release_id = destination(api, plan)
            evidence = capture_original(api, selection, args.target, release_id, folder / "supplier", **options)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.write:
        result = json.loads(evidence)
        if args.target == "none":
            operation = result["receipt"]["operation"]
            result["common_read_scope"] = {key: value for key, value in operation.items()
                                           if key not in ("custody_destination", "retain_receipt")}
            result["common_read_scope"]["operation"] = "read-desktop-custody-common"
        args.output.write_bytes(canonical({**result, "protected_review": review}))
        print(f"Custody receipt verified at {result['receipt_escrow']['id']}, digest {result['receipt_digest']}")
    else:
        args.output.write_bytes(evidence)


if __name__ == "__main__":
    main()

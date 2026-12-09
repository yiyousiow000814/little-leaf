"""Provision an ephemeral macOS signing identity after authenticated workflow review."""

import argparse
import base64
import binascii
import json
import os
from pathlib import Path
import platform
import re
import secrets
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qualification.reuse_main_ci import GitHub
from release.firebase_release_gate import REPOSITORY, require
from release.release_authority import canonical, github_macos_signing_review

SECURITY = "/usr/bin/security"
PROFILE = "little-leaf-notary"


def secret_file(directory, name, environment):
    encoded = os.environ.pop(environment, "")
    require(0 < len(encoded) <= 64 * 1024, f"Missing or oversized protected value {environment}")
    try:
        data = base64.b64decode(encoded, validate=True)
    except binascii.Error:
        raise ValueError(f"Invalid protected value {environment}") from None
    path = directory / name
    with open(path, "xb", opener=lambda filename, flags: os.open(filename, flags, 0o600)) as out:
        out.write(data)
    return path


def apple_step(label, *args):
    try:
        result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=90)
    except (OSError, subprocess.TimeoutExpired):
        raise RuntimeError(f"{label} did not finish; inspect the protected Apple signing settings") from None
    require(result.returncode == 0, f"{label} failed; inspect the protected Apple signing settings")
    return result.stdout


def provision_and_sign(scratch, output):
    fingerprint = os.environ.pop("MACOS_DEVELOPER_ID_SHA1", "").upper()
    team = os.environ.pop("MACOS_DEVELOPER_TEAM_ID", "")
    key_id = os.environ.pop("MACOS_NOTARY_KEY_ID", "")
    issuer = os.environ.pop("MACOS_NOTARY_ISSUER_ID", "")
    password = os.environ.pop("MACOS_SIGNING_P12_PASSWORD", "")
    require(re.fullmatch(r"[0-9A-F]{40}", fingerprint) and re.fullmatch(r"[A-Z0-9]{10}", team)
            and re.fullmatch(r"[A-Z0-9]{10}", key_id)
            and re.fullmatch(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", issuer)
            and password, "Missing or invalid protected macOS signing metadata")
    certificate = secret_file(scratch, "developer-id.p12", "MACOS_SIGNING_P12_BASE64")
    private_key = secret_file(scratch, "notary-key.p8", "MACOS_NOTARY_KEY_BASE64")
    keychain = scratch / "signing.keychain-db"
    unlock = secrets.token_urlsafe(32)
    apple_step("Temporary signing keychain creation", SECURITY, "create-keychain", "-p", unlock, keychain)
    try:
        apple_step("Temporary signing keychain unlock", SECURITY, "unlock-keychain", "-p", unlock, keychain)
        apple_step("Temporary signing keychain timeout", SECURITY, "set-keychain-settings", "-lut", "3600", keychain)
        apple_step("Developer ID import", SECURITY, "import", certificate, "-f", "pkcs12", "-P", password,
                   "-T", "/usr/bin/codesign", "-k", keychain)
        certificate.unlink()
        apple_step("Developer ID key access", SECURITY, "set-key-partition-list", "-S", "apple-tool:,apple:",
                   "-s", "-k", unlock, keychain)
        identities = apple_step("Developer ID identity lookup", SECURITY, "find-identity", "-v", "-p", "codesigning", keychain)
        require(re.search(r"(?m)^\s*\d+\)\s+" + fingerprint + r'\s+"Developer ID Application:', identities),
                "Temporary keychain does not contain the approved Developer ID fingerprint")
        apple_step("Temporary Apple notary authentication", "/usr/bin/xcrun", "notarytool", "store-credentials", PROFILE,
                   "--key", private_key, "--key-id", key_id, "--issuer", issuer, "--keychain", keychain)
        private_key.unlink()
        script = Path(__file__).with_name("macos_arm64_smoke.py")
        subprocess.run([sys.executable, script, "--retain", output, "--developer-id-sha1", fingerprint,
                        "--developer-team", team, "--notary-profile", PROFILE, "--signing-keychain", keychain],
                       check=True, timeout=3300)
    finally:
        apple_step("Temporary signing keychain cleanup", SECURITY, "delete-keychain", keychain)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retain", type=Path, required=True)
    args = parser.parse_args()
    require(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY and os.environ.get("GITHUB_EVENT_NAME") == "push"
            and os.environ.get("GITHUB_REF") == "refs/heads/main" and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("EXPECTED_SHA") == os.environ.get("GITHUB_SHA")
            and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
            and platform.system() == "Darwin" and platform.machine() == "arm64",
            "macOS signing is reserved for a protected first-attempt main supplier")
    api = GitHub(os.environ.pop("GH_TOKEN"))
    review = github_macos_signing_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])
    with tempfile.TemporaryDirectory(prefix="little-leaf-signing-", dir=os.environ["RUNNER_TEMP"]) as scratch:
        provision_and_sign(Path(scratch), args.retain)
    receipt_file = args.retain / "receipt.json"
    receipt = json.loads(receipt_file.read_bytes())
    require(receipt.get("signing") == "Developer ID Application", "Expected final distribution qualification")
    receipt_file.write_bytes(canonical({**receipt, "protected_signing_review": review}))


if __name__ == "__main__":
    main()

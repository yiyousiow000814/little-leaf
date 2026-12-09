#!/usr/bin/env python3
"""Private two-fresh-runner diagnostic driver. Not a Recovery or release gate."""
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
TEMP = Path(os.environ.get("RUNNER_TEMP", "/invalid"))
BRANCH = "qa/isolated-noble-500-20261210-6d13a7"
REPO = "yiyousiow000814/little-leaf"
BASE = "a5c57bc0b843137e47ee5b618f91b85f8823e19f"
HELPER_SHA = "f08b81498ec0c1b4540db26b4f055b2a355f23d5"
PRIVATE = (
    ".github/workflows/p0500-noble-closure-once.yml",
    "tools/p0500_noble_once.py",
    "tools/ci/recovery_webkit_provision.py",
)
PINS = {
    "tools/ci/play_provision.py": "b6d4544bd00b7f4fe0133dab9199148136410262",
    "tools/ci/noble-lock.json": "b78af8633d20ea093b143258e5278f42c6f4b796",
    "tools/ci/install_tools.py": "b8a7d34eba65f7c6ae4ac36f9e1f140dcd9014df",
    "tools/ci/toolchain.json": "672eb6150368571283b51477ba45cb2e783723bb",
    "tools/ci/recovery_webkit_provision.py": HELPER_SHA,
}
FENCE = """
set -eu
test -z "$(/usr/sbin/ip -4 route show table all)"
test -z "$(/usr/sbin/ip -6 route show table all)"
printf 'P0500_OFFLINE_INSTALL_NAMESPACE=%s\n' "$(readlink /proc/self/ns/net)"
exec "$@"
"""


def check(flag, message):
    if not flag:
        raise RuntimeError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", ROOT, *args], text=True).strip()


def admission():
    expected = {
        "GITHUB_REPOSITORY": REPO,
        "GITHUB_EVENT_NAME": "push",
        "GITHUB_REF": "refs/heads/" + BRANCH,
        "GITHUB_RUN_ATTEMPT": "1",
        "ImageOS": "ubuntu24",
    }
    for name, value in expected.items():
        check(os.environ.get(name) == value, "Unexpected " + name)
    check(bool(re.fullmatch(r"[1-9][0-9]*", os.environ.get("GITHUB_RUN_ID", ""))), "Missing run")
    check(bool(re.fullmatch(r"[0-9.]+", os.environ.get("ImageVersion", ""))), "Missing image")
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    sha = git("rev-parse", "HEAD")
    check(sha == os.environ["GITHUB_SHA"] == event["after"], "Source mismatch")
    check(event["before"] == "0" * 40 and event["created"] is True and event["deleted"] is False
          and event["forced"] is False and event["ref"] == expected["GITHUB_REF"], "Not fresh branch")
    check(git("rev-parse", "HEAD^") == BASE, "Source base changed")
    check(sorted(git("diff", "--name-only", "HEAD^", "HEAD").splitlines()) == sorted(PRIVATE),
          "Unreviewed paths")
    check(not git("status", "--porcelain"), "Unexpected checkout mutation")
    for path, sha in PINS.items():
        check(git("hash-object", path) == sha, "Source pin " + path)
    check(subprocess.check_output(["dpkg", "--print-architecture"], text=True).strip() == "amd64",
          "Wrong architecture")
    check(Path("/usr/sbin/ip").is_file() and Path("/usr/bin/unshare").is_file(),
          "Missing network-namespace tools")


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@contextlib.contextmanager
def fixture_event_only():
    # Exact helper has a product-PR-only admission check. Keep real push evidence,
    # SHA, repo, run, attempt and image; translate only inside this verified call.
    before = os.environ["GITHUB_EVENT_NAME"]
    check(before == "push", "Unexpected outer event")
    try:
        os.environ["GITHUB_EVENT_NAME"] = "pull_request"
        yield
    finally:
        os.environ["GITHUB_EVENT_NAME"] = before


def chromium():
    mod = load("play_provision", "tools/ci/play_provision.py")
    lock = json.loads(mod.LOCK.read_text())
    cache = TEMP / "p0500-chromium"
    choices = cache / "packages"
    check((cache / "attempt.txt").read_text() == ":".join(os.environ[k] for k in
          ("GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")) + "\n",
          "Wrong Chromium artifact attempt")
    current = {n: mod.installed(n) for n in sorted(set(mod.PREINSTALLED) | lock.keys())}
    wanted = mod.plan(current, lock)
    try:
        mode = choices.lstat().st_mode
    except FileNotFoundError:
        check(not wanted, "Missing Chromium packages for nonempty plan")
    else:
        check(stat.S_ISDIR(mode), "Unsafe Chromium artifact directory")
    for name in wanted:
        spec = lock[name]
        p = choices / Path(spec["file"]).name
        check(p.exists() and stat.S_ISREG(p.lstat().st_mode) and digest(p) == spec["sha256"],
              "Missing/bad pinned Chromium package: " + name)
    # Guard at the transport entry point too; candidate must not fall back to curl.
    def deny(*args, **kwargs):
        raise RuntimeError("Unexpected Chromium package network fallback")
    mod.download_pinned_package = deny
    mod.main("candidate", TEMP / "p0500-chromium-transaction.json", choices)


def sparse_manifest(path):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size <= 262144,
          "Invalid manifest envelope")
    return json.loads(path.read_text())


def webkit(role):
    check(role in {"producer", "consumer"}, "Unknown role")
    core = TEMP / "inbox-browser-tools/node_modules/playwright-core"
    closure = TEMP / "p0500-webkit"
    result = TEMP / "p0500-proof"
    result.mkdir(exist_ok=False)
    mod = load("recovery_webkit_provision", "tools/ci/recovery_webkit_provision.py")
    original_root_apt = mod.root_apt
    original_identity = mod.artifact_identity
    calls = []
    before = digest(Path("/var/lib/dpkg/status"))
    if role == "consumer":
        manifest = sparse_manifest(closure / "manifest.json")
        expected = {k: os.environ[k] for k in ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID",
                                               "GITHUB_RUN_ATTEMPT", "ImageOS", "ImageVersion")}
        expected["dpkg_status_sha256"] = before
        check(all(manifest["identity"].get(k) == v for k, v in expected.items()),
              "Producer image/attempt/source or post-Chromium dpkg state differs")
        check(bool(manifest["operations"]), "Empty closure cannot prove offline installation")

    def expected_identity(sources, pw):
        with fixture_event_only():
            return original_identity(sources, pw)

    def root_apt(conf, seconds, exe, *args):
        cmd = original_root_apt(conf, seconds, exe, *args)
        if "--no-download" not in args:
            return cmd
        check(role == "consumer" and exe == "/usr/bin/apt-get" and cmd[:2] == ("sudo", "-n")
              and not calls, "Unexpected install path")
        calls.append(cmd)
        return (*cmd[:2], "/usr/bin/unshare", "--net", "--", "/bin/bash", "-c", FENCE,
                "offline-install", *cmd[2:])

    mod.artifact_identity = expected_identity
    mod.root_apt = root_apt
    options = {"prepare" if role == "producer" else "consume": closure}
    mod.main(core, result, **options)
    after = digest(Path("/var/lib/dpkg/status"))
    manifest = sparse_manifest(closure / "manifest.json")
    check(bool(manifest["operations"]), "Empty closure cannot prove offline installation")
    receipt = {
        "real_event": os.environ["GITHUB_EVENT_NAME"],
        "github_sha": os.environ["GITHUB_SHA"],
        "run": os.environ["GITHUB_RUN_ID"],
        "attempt": os.environ["GITHUB_RUN_ATTEMPT"],
        "image": os.environ["ImageVersion"],
        "role": role,
        "closure_sha256": digest(closure / "manifest.json"),
        "operations": len(manifest["operations"]),
        "dpkg_before": before,
        "dpkg_after": after,
    }
    if role == "producer":
        check(not calls and before == after, "Producer unexpectedly changed dpkg")
    else:
        logs = list(result.glob("webkit-apt-install*.log"))
        markers = [l for file in logs for l in file.read_text().splitlines()
                   if l.startswith("P0500_OFFLINE_INSTALL_NAMESPACE=net:[")]
        check(len(calls) == len(markers) == 1 and before != after,
              "Missing or repeated actual offline installation")
        for pkg, action in manifest["operations"].items():
            mod.require_installed(pkg, action["to"])
        check((result / "gstreamer-ldd.txt").is_file(), "Missing original runtime library check")
    (result / "diagnostic-only.json").write_text(json.dumps(receipt, sort_keys=True) + "\n")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    admission()
    mode, = sys.argv[1:]
    if mode == "admit":
        pass
    elif mode == "chromium":
        chromium()
    else:
        webkit(mode)

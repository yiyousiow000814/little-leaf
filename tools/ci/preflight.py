"""Run the existing fast source/contract checks once, locally or in CI.

--release selects the existing publication contracts instead of all tooling and
Node fixtures. Neither mode builds, downloads release artifacts, or publishes.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
RELEASE_TESTS = (
    "test_common_tag", "test_reuse_main_ci", "test_release",
    "test_firebase_release_event", "test_stage_released_firebase",
    "test_firebase_hosting_deploy",
)
NODE_CHECKS = (
    "platform/firebase/support_mail_contract.test.mjs",
    "platform/firebase/support_mail_audience.test.mjs",
    "platform/firebase/support_storage.test.mjs",
    "platform/firebase/support_mail_identity.test.mjs",
    "platform/firebase/support_mail_adapter.test.mjs",
    "platform/firebase/support_mail_client.test.mjs",
    "tests/persistence/google_binding.js",
    "--check tests/diagnostics/google_binding_native_web.js",
    "tests/persistence/crazygames_storage.js",
    "tests/persistence/legacy_byte_storage.js",
    "tests/persistence/layout_hold_codec.js",
    "tests/presentation/boot_presentation.js",
    "tests/presentation/fresh_tutorial_browser_test.js",
    "--check tests/presentation/fresh_tutorial_browser.js",
    "tests/persistence/save_log_observers.js",
    "tests/persistence/save_log_privacy.js",
    "tests/rendering/web_performance_lifecycle.js",
    "tests/persistence/connection_recovery.js",
    "tests/persistence/compensation_inbox_storage.js",
    "tests/rendering/wall_compatibility_parallel_test.js",
    "tests/rendering/wall_compatibility_helpers_test.js",
    "tests/rendering/wall_compatibility_ocr_test.js",
    "--check tests/rendering/wall_compatibility_browser.js",
    "--check tests/persistence/save_log_browser.js",
    "--check tests/persistence/connection_recovery_browser.js",
    "--check platform/firebase/fullflow.test.mjs",
)


def commands(release=False, tag=""):
    yield "release metadata", [sys.executable, "tools/release/release_metadata.py", "--tag", tag]
    yield "atlas provenance", [sys.executable, "tools/qualification/verify_prebaked_atlases.py"]
    tests = (["tests.tooling." + name for name in RELEASE_TESTS] if release else
             ["discover", "-s", "tests/tooling", "-t", ".", "-p", "test_*.py"])
    yield "release contracts" if release else "tooling contracts", [sys.executable, "-m", "unittest", *tests, "-v"]
    if not release:
        for check in NODE_CHECKS:
            yield check, ["node", *check.split()]


def require_checkout():
    try:
        top = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], cwd=ROOT, stderr=subprocess.DEVNULL
        )
        if Path(os.fsdecode(top.rstrip(b"\r\n"))).resolve() != ROOT:
            raise SystemExit("Preflight blocked: use a full Little Leaf Git checkout.")
        # Empty disables both older pathname-based Git and newer Boolean Git.
        tracked = subprocess.check_output(
            ["git", "-c", "core.fsmonitor=", "ls-files", "--cached", "-z"], cwd=ROOT
        )
    except FileNotFoundError:
        raise SystemExit("Preflight blocked: git must be on PATH.") from None
    except subprocess.CalledProcessError:
        raise SystemExit("Preflight blocked: use a full Little Leaf Git checkout.") from None

    if not tracked:
        raise SystemExit("Preflight blocked: the checkout has no tracked files.")
    for name in os.fsdecode(tracked[:-1]).split("\0"):
        if not (ROOT / name).is_file():
            raise SystemExit(
                f"Preflight blocked: tracked path {name!r} is missing. "
                "Restore it or use a full checkout."
            )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true", help="Run focused release contracts, not the complete fast guard")
    args = parser.parse_args(argv)
    started = time.monotonic()
    if not args.release:
        require_checkout()
        for tool in ("bash", "node", "timeout"):
            if shutil.which(tool) is None:
                raise SystemExit(f"Preflight blocked: {tool} must be on PATH.")
    for name, command in commands(args.release, os.environ.get("RELEASE_TAG", "")):
        print("Preflight: " + name, flush=True)
        try:
            result = subprocess.run(command, cwd=ROOT)
        except OSError as exc:
            raise SystemExit(f"Preflight blocked: could not start {name}: {exc}") from None
        if result.returncode:
            raise SystemExit(f"Preflight failed: {name} (exit {result.returncode})")
    print(f"Preflight passed in {time.monotonic() - started:.2f}s. No build or release qualification.")


if __name__ == "__main__":
    main()

"""Future normal-PR X11 observation job. No publish, export, or old gate changes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

from verify import ARCHIVE, BASE, BASE_TREE, ENGINE, MODES, PRODUCTION, review

HERE = Path(__file__).resolve().parent
OBSERVER = HERE / "capture_startup_providers.gd"
PACKAGE_COMMAND = ["dpkg-query", "-W", "xvfb", "xauth", "libgl1-mesa-dri", "libglx-mesa0", "python3-pil"]


def out(cmd, root=None, env=None):
    return subprocess.check_output(cmd, cwd=root, env=env, text=True).strip()


def record(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write("\n")


def identity(path, expected):
    if not re.fullmatch(r"[0-9a-f]{40}", expected):
        raise SystemExit("Expected an exact signed source SHA, not a branch")
    head = out(["git", "rev-parse", "HEAD"], path)
    tree = out(["git", "rev-parse", "HEAD^{tree}"], path)
    if head != expected or out(["git", "status", "--porcelain=v1", "--untracked-files=all"], path):
        raise SystemExit("Use a clean normal-PR checkout at the exact recorded revision")
    paths = {}
    for row in subprocess.check_output(["git", "ls-files", "-s", "-z"], cwd=path).split(b"\0"):
        if not row:
            continue
        info, name = row.split(b"\t", 1)
        mode, oid, stage = info.decode().split(" ")
        if stage != "0":
            raise SystemExit("Unmerged checkout")
        paths[name.decode()] = (mode, oid)
    return tree, paths


def stage(root, commit, destination):
    destination.mkdir()
    with subprocess.Popen(["git", "archive", "--format=tar", commit, "game"], cwd=root, stdout=subprocess.PIPE) as process:
        with tarfile.open(fileobj=process.stdout, mode="r|") as data:
            data.extractall(destination, filter="data")
        if process.wait():
            raise SystemExit("Could not stage clean tracked game")
    shutil.copyfile(OBSERVER, destination/"game"/"review_capture_startup_providers.gd")
    return destination/"game"


def run(cmd, log, env, seconds):
    with log.open("x") as output:
        return subprocess.run(cmd, stdout=output, stderr=subprocess.STDOUT, env=env, timeout=seconds, check=False).returncode


def run_graphical(cmd, capture_dir, env, seconds):
    # The observer must see a genuinely empty frame directory at entry.
    # Spool stdout/stderr next to it, then publish the complete or partial
    # log in the usual artifact location only after the child has stopped.
    with tempfile.TemporaryDirectory(prefix=".native-log-", dir=capture_dir.parent) as temp:
        spool = Path(temp) / "native.log"
        try:
            return run(cmd, spool, env, seconds)
        finally:
            if spool.is_file():
                # Same filesystem; create, never overwrite the receipt.
                (capture_dir / "native.log").hardlink_to(spool)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ["stock","candidate","godot","toolchain","output"]:
        p.add_argument("--"+arg,required=True,type=lambda s:Path(s).resolve())
    p.add_argument("--head",required=True)
    args = p.parse_args()
    if not all(shutil.which(x) for x in ("xvfb-run","Xvfb","xauth","dpkg-query")):
        raise SystemExit("Supported native X11 runner is unavailable; no capture attempted")
    stock_tree, stock_paths = identity(args.stock,BASE)
    candidate_tree, candidate_paths = identity(args.candidate,args.head)
    if stock_tree != BASE_TREE:
        raise SystemExit("Stock tree did not match verified #709")
    changed = {p for p in stock_paths.keys() | candidate_paths.keys() if stock_paths.get(p) != candidate_paths.get(p)}
    actual = {p:candidate_paths.get(p, ("removed","removed"))[1] for p in changed if p.startswith(("game/","platform/"))}
    if actual != PRODUCTION or any(candidate_paths.get(p, ("removed",))[0] != "100644" for p in actual):
        raise SystemExit(f"Changed production files do not exactly match reviewed provider prototype: {actual}")
    # Restrict future evidence rollout to these independent new files. Existing workflows and locks stay byte-identical.
    allowed_test_paths = {
        ".github/workflows/water-startup-geometry-evidence.yml",
        "tests/water_startup_evidence/capture_startup_providers.gd",
        "tests/water_startup_evidence/run_native.py",
        "tests/water_startup_evidence/test_verify.py",
        "tests/water_startup_evidence/verify.py",
    }
    other = changed - set(actual)
    if other != allowed_test_paths or other & stock_paths.keys() or any(candidate_paths.get(p, ("removed",))[0] != "100644" for p in other):
        raise SystemExit("Unexpected changes outside candidate and isolated new evidence files")
    receipt = json.loads(args.toolchain.read_text())["godot"]
    if receipt["archive_sha256"] != ARCHIVE or receipt["member_sha256"] != ENGINE or sha(args.godot)!=ENGINE:
        raise SystemExit("Native toolchain did not match actual pinned release")
    x11_packages = out(PACKAGE_COMMAND)
    environment = {"PATH":os.environ.get("PATH",os.defpath), "LIBGL_ALWAYS_SOFTWARE":"1","LC_ALL":"C.UTF-8"}
    args.output.mkdir()
    work = Path(tempfile.mkdtemp(prefix="startup-provider-native-"))
    try:
        stages = {}
        for mode in MODES:
            control = mode == "stock"
            key = "stock" if control else "candidate"
            revision = BASE if control else args.head
            context = work/("saveguard-provider-"+mode)
            context.mkdir()
            env = {**environment,"HOME":str(context), "XDG_DATA_HOME":str(context/"data"),
                   "XDG_CONFIG_HOME":str(context/"config"), "XDG_CACHE_HOME":str(context/"cache")}
            if key not in stages:
                project = stage(args.stock if control else args.candidate,revision,work/key)
                stages[key] = project
                rc = run([str(args.godot),"--headless","--audio-driver","Dummy","--path",str(project),
                          "--editor","--import"],args.output/(key+"-import.log"),env,240)
                if rc:
                    raise SystemExit(f"Fresh official import failed: {key} ({rc})")
            project = stages[key]
            output = args.output/mode
            output.mkdir()
            env.update(LL_PROVIDER_OUTPUT=str(output))
            native_opts = [] if mode != "on" else ["--prepare-water-startup"]
            rc = run_graphical(["xvfb-run","-a","-s","-screen 0 1600x1000x24",str(args.godot),
                      "--display-driver","x11","--audio-driver","Dummy","--resolution","1360x880",
                      "--fixed-fps","60","--verbose","--path",str(project),
                      "--script","res://review_capture_startup_providers.gd","--",
                      "--visual-qa","--fresh-review","--skip-tutorial",*native_opts],
                               output,env,110)
            record(output/"source.json",dict(commit=revision,tree=stock_tree if control else candidate_tree,
                       production_blobs={} if control else actual,mode=mode,exit=rc,isolated_native_profile=True,
                       review_flag_used=mode=="on",observer_sha256=sha(OBSERVER),x11_packages=x11_packages,
                       native_archive_sha256=ARCHIVE,native_executable_sha256=ENGINE))
            if rc:
                raise SystemExit(f"Native graphical arm did not finish: {mode} ({rc})")
        record(args.output/"provider-observations.json",review(args.output,args.head,candidate_tree))
    finally:
        shutil.rmtree(work)


if __name__ == "__main__":
    main()

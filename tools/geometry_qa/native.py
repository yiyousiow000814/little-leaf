"""Capture production coordinate APIs in a disposable engine project."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import shutil
from tempfile import TemporaryDirectory

from tools.build.project_layout import stage_project

from .coordinates import CAPTURE_MARKER, CAPTURE_OBSERVER


def _run(command, log, env, timeout):
    with log.open("wb") as output:
        result = subprocess.run(
            command, stdout=output, stderr=subprocess.STDOUT, env=env, timeout=timeout,
        )
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    if result.returncode or any(line.lstrip().startswith(("ERROR:", "SCRIPT ERROR:")) for line in lines):
        raise RuntimeError(f"Godot failed or reported an error. See {log}")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    changes = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=all", "--", "game", "platform", CAPTURE_OBSERVER],
        text=True,
    )
    if changes:
        raise SystemExit("Geometry capture requires clean committed fixture and game sources.")
    godot = str(args.godot.resolve())
    toolchain = json.loads((root / "tools/ci/toolchain.json").read_text(encoding="utf-8"))
    version = subprocess.check_output([godot, "--version"], text=True).strip()
    if not version.startswith(toolchain["godot"]["runtime_prefix"]):
        raise SystemExit(f"Geometry capture requires the pinned official engine. Found {version}.")
    output = args.out.resolve()
    if any(output.is_relative_to(root / name) for name in ("game", "platform", ".git")):
        raise SystemExit("Capture output must be outside production paths.")
    output.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix="little-leaf-geometry-") as temporary:
        scratch = Path(temporary)
        project = scratch / "project"
        stage_project(root, project, tests=True, ignore=shutil.ignore_patterns(".godot", "__pycache__"))
        env = {
            **os.environ, "GEOMETRY_QA_SOURCE_REVISION": revision,
            "HOME": str(scratch / "home"), "APPDATA": str(scratch / "appdata"),
            "LOCALAPPDATA": str(scratch / "localappdata"),
            "XDG_DATA_HOME": str(scratch / "data"), "XDG_CONFIG_HOME": str(scratch / "config"),
            "XDG_CACHE_HOME": str(scratch / "cache"),
        }
        command = [godot, "--headless", "--audio-driver", "Dummy", "--path", str(project)]
        _run(command + ["--editor", "--import"], output / "import.log", env, 240)
        lines = _run(
            command + ["--script", "res://" + CAPTURE_OBSERVER],
            output / "coordinates.log", env, 60,
        )
        captures = [line.removeprefix(CAPTURE_MARKER) for line in lines if line.startswith(CAPTURE_MARKER)]
        if len(captures) != 1:
            raise RuntimeError("Expected one coordinate capture. See coordinates.log")
        receipt = json.loads(captures[0])
        if receipt.get("source_revision") != revision:
            raise RuntimeError("Godot returned an unexpected source revision.")
        (output / "coordinates.json").write_text(captures[0] + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

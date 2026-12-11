"""Capture production coordinate APIs in a disposable engine project."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import shutil
from tempfile import TemporaryDirectory

from tools.build.project_layout import stage_project

from .coordinates import CAPTURE_MARKER, CAPTURE_OBSERVER, compare_coordinates


@dataclass(frozen=True)
class Mutation:
    id: str
    path: str
    before: bytes
    after: bytes
    rule: str
    case: str

    def inject(self, source):
        if source.count(self.before) != 1:
            raise ValueError(f"{self.id}: production mutation anchor is missing or ambiguous")
        return source.replace(self.before, self.after, 1)


MUTATIONS = (
    Mutation(
        "projection angle", "scripts/rendering/illustrated_cafe.gd",
        b"(x+z)*tile.y)-Vector2(0,h*ui_scale",
        b"(x+z)*tile.y*0.85)-Vector2(0,h*ui_scale", "GEO03", "camera/landscape/projection",
    ),
    Mutation(
        "coordinate or unit conversion", "scripts/rendering/kitchen_worktop_geometry.gd",
        b"const WORKTOP_HEIGHT := 20.0", b"const WORKTOP_HEIGHT := 21.0", "GEO02", "heights/kitchen",
    ),
    Mutation(
        "rotation origin", "scripts/rendering/illustrated_furniture.gd",
        b"var q=Vector2(x,z).rotated(turn*PI/2.0)",
        b"var q=Vector2(x-.125,z).rotated(turn*PI/2.0)+Vector2(.125,0)",
        "GEO05", "furniture/plain/1/pivot",
    ),
)


def _run(command, log, env, timeout):
    with log.open("wb") as output:
        result = subprocess.run(
            command, stdout=output, stderr=subprocess.STDOUT, env=env, timeout=timeout,
        )
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    if result.returncode or any(line.lstrip().startswith(("ERROR:", "SCRIPT ERROR:")) for line in lines):
        raise RuntimeError(f"Godot failed or reported an error. See {log}")
    return lines


def _capture(command, output, env, revision):
    lines = _run(command + ["--script", "res://" + CAPTURE_OBSERVER], output, env, 60)
    captures = [line.removeprefix(CAPTURE_MARKER) for line in lines if line.startswith(CAPTURE_MARKER)]
    if len(captures) != 1:
        raise RuntimeError(f"Expected one coordinate capture. See {output}")
    receipt = json.loads(captures[0])
    if receipt.get("source_revision") != revision:
        raise RuntimeError("Godot returned an unexpected source revision.")
    return receipt


def _check_mutations(command, project, output, env, revision, baseline):
    control = {(row.rule, row.case): row.status for row in compare_coordinates(baseline, expected_source_revision=revision)}
    if not control or any(status != "PASS" for status in control.values()):
        raise RuntimeError("Coordinate control must pass before detecting injected faults.")
    findings = {}
    for index, mutation in enumerate(MUTATIONS, 1):
        target = project / mutation.path
        original = target.read_bytes()
        changed = mutation.inject(original)
        target.write_bytes(changed)
        try:
            receipt = _capture(command, output / f"coordinate-mutation-{index}.log", env, revision)
        finally:
            target.write_bytes(original)
        key = (mutation.rule, mutation.case)
        comparisons = compare_coordinates(receipt, expected_source_revision=revision)
        matched = [row for row in comparisons if (row.rule, row.case) == key]
        findings[mutation.id] = {
            "detected": len(matched) == 1 and matched[0].status == "FAIL",
            "control": control[key],
            "source": mutation.path,
            "original_sha256": sha256(original).hexdigest(),
            "mutated_sha256": sha256(changed).hexdigest(),
            "observation": asdict(matched[0]) if len(matched) == 1 else None,
        }
    (output / "coordinate-mutations.json").write_text(
        json.dumps({"source_revision": revision, "findings": findings}, indent=2) + "\n", encoding="utf-8"
    )
    print("Production coordinate mutations detected:",
          sum(result["detected"] for result in findings.values()), "/", len(findings))
    if not all(result["detected"] for result in findings.values()):
        raise RuntimeError("The detector missed a coordinate mutation.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mutations", action="store_true")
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
        receipt = _capture(command, output / "coordinates.log", env, revision)
        (output / "coordinates.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
        if args.mutations:
            _check_mutations(command, project, output, env, revision, receipt)


if __name__ == "__main__":
    main()

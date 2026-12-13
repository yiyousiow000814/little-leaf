"""CI06 experiment: compare pinned Godot tokens and run rendered atlas parity."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from zipfile import BadZipFile, ZipFile

from diagnostics.storage_native_review import ENGINE_SHA, check_atlas, execute_native, file_sha
from build.project_layout import stage_project
from qualification import verify_prebaked_atlases as guard

ROOT = Path(__file__).resolve().parents[2]
SEED = guard.SEEDS[0]
PARENT = "scripts/rendering/illustrated_cafe.gd"
EXTENDS = f'extends "res://{PARENT}"'.encode("ascii")
COMMENT_CHARS = frozenset(b" abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-")
PRESET = '''[preset.0]
name="Tokenizer"
platform="Linux"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
script_export_mode=1

[preset.0.options]
binary_format/architecture="x86_64"
'''


def comment_pair(before, after):
    """Keep this proof limited to the opening extends line's ordinary suffix."""
    if before == after or b"\r" in before or b"\r" in after:
        return False
    old_line, old_end, old_body = before.partition(b"\n")
    new_line, new_end, new_body = after.partition(b"\n")
    if not old_end or not new_end or old_body != new_body:
        return False
    for line in (old_line, new_line):
        if line == EXTENDS:
            continue
        prefix = EXTENDS + b" # "
        comment = line[len(prefix):]
        if not line.startswith(prefix) or not comment or not set(comment) <= COMMENT_CHARS:
            return False
    return True


def token_pair(before, after, engine, env, folder):
    """Use the engine's uncompressed GDScriptTokenizerBuffer export."""
    project = folder / "tokens"
    project.mkdir()
    (project / "project.godot").write_text(
        'config_version=5\n[application]\nconfig/name="CI06 Tokenizer"\n'
        '[rendering]\nrenderer/rendering_method="gl_compatibility"\n'
    )
    (project / "export_presets.cfg").write_text(PRESET)
    # The export plugin only tokenizes these two inputs. The full project below
    # supplies the real dependency for parsing and rendering.
    (project / PARENT).parent.mkdir(parents=True)
    (project / PARENT).write_text(
        "extends Node2D\n"
        "var opacity: float\n"
        "var furniture_art: Variant\n"
        "func art_transform(_anchor: Vector2, _rotation: float = 0, _scale: Vector2 = Vector2.ONE):\n"
        "\tpass\n"
    )
    (project / "before.gd").write_bytes(before)
    (project / "after.gd").write_bytes(after)
    archive = folder / "tokens.zip"
    run_engine("tokens", [*engine, "--path", str(project), "--headless",
                          "--export-pack", "Tokenizer", str(archive)], env, folder)
    with ZipFile(archive) as pack:
        values = [pack.read(name + ".gdc") for name in ("before", "after")]
    if any(len(value) <= 28 or value[:4] != b"GDSC" or value[8:12] != bytes(4)
           for value in values):
        raise ValueError("Expected uncompressed Godot token buffers")
    return values


def compare(project, before, after, dependencies, tokenize):
    """Require the reviewed dependency bytes before comparing actual token buffers."""
    if not comment_pair(before, after):
        return {"verdict": "unknown", "reason": "outside ordinary opening-line comment scope"}
    if PARENT not in dependencies:
        return {"verdict": "unknown", "reason": "unreviewed inherited artist"}
    try:
        for name, expected in dependencies.items():
            if file_sha(project / name) != expected:
                return {"verdict": "unknown", "reason": f"changed dependency: {name}"}
        old_tokens, new_tokens = tokenize(before, after)
    except (OSError, RuntimeError, ValueError, KeyError, BadZipFile) as error:
        return {"verdict": "unknown", "reason": str(error)}
    hashes = [hashlib.sha256(value).hexdigest() for value in (old_tokens, new_tokens)]
    return {"verdict": "equal" if old_tokens == new_tokens else "unequal", "token_sha256": hashes}


def run_engine(label, command, env, output):
    log = output / (label + ".log")
    code, reason = execute_native(command, env, log, timeout=180)
    log_text = log.read_text(errors="replace")
    if code or reason or "ERROR:" in log_text:
        raise RuntimeError(f"{label} failed ({code}): {reason or log.name}\n{log_text[-2500:]}")


def rendered_parity(project, engine, env, output, head):
    helpers = project / "tests/diagnostics/canonical_atlas"
    shutil.copytree(ROOT / "tests/diagnostics/canonical_atlas", helpers)
    (project / "ci06-parity.tscn").write_text(
        '[gd_scene load_steps=2 format=3]\n'
        '[ext_resource type="Script" path="res://tests/diagnostics/canonical_atlas/parity.gd" id="1"]\n'
        '[node name="AtlasParity" type="Node"]\nscript = ExtResource("1")\n'
    )
    config = project / "project.godot"
    original_config = config.read_bytes()
    if b"[editor]" in original_config:
        raise RuntimeError("Review existing editor import settings")
    engine = [*engine, "--path", str(project), "--audio-driver", "Dummy"]
    atlas = output / "atlas"
    atlas.mkdir()
    env = dict(env, LL_ATLAS_SOURCE=head, LL_ATLAS_OUTPUT=str(atlas))
    try:
        config.write_bytes(original_config + b"\n[editor]\nimport/use_multiple_threads=false\n")
        run_engine("import", [*engine, "--headless", "--editor", "--import", "--quit"], env, output)
    finally:
        config.write_bytes(original_config)
    run_engine("parse-candidate", [*engine, "--headless", "--check-only", "--script", f"res://{SEED}"],
               env, output)
    run_engine("render", [*engine, "--rendering-method", "gl_compatibility",
                          "res://ci06-parity.tscn"], env, output)
    for name in ("check_saved", "check_source_png"):
        run_engine(name, [*engine, "--headless", "--script",
                          f"res://tests/diagnostics/canonical_atlas/{name}.gd"], env, output)
    check_atlas(atlas, head)
    return json.loads((atlas / "atlas-parity.json").read_text())["baseline_sha256"]


def verify_experiment(probe, verify):
    started = perf_counter()
    proof = probe()
    proof["seconds"] = perf_counter() - started
    # Always render in this experiment, including on unequal or unknown inputs.
    started = perf_counter()
    pixels = verify()
    verification_seconds = perf_counter() - started
    return dict(proof, rgba_sha256=pixels, verification_seconds=verification_seconds,
                combined_seconds=proof["seconds"] + verification_seconds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, help="External furniture painter with only an ordinary opening-line comment change")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT):
        parser.error("Evidence must be outside the repository")
    candidate = args.candidate.resolve(strict=True) if args.candidate else None
    if candidate is not None and candidate.is_relative_to(ROOT):
        parser.error("Candidate must be outside the reviewed checkout")
    output.mkdir(parents=True, exist_ok=False)
    engine_path = args.godot.resolve(strict=True)
    engine_hash = file_sha(engine_path)
    if engine_hash != ENGINE_SHA:
        parser.error("Expected the repository-pinned official Linux editor")
    engine = [str(engine_path)]

    def git(*params):
        return subprocess.check_output(["git", "-C", str(ROOT), *params], text=True).strip()

    head = git("rev-parse", "HEAD")
    if git("status", "--porcelain", "--untracked-files=all"):
        parser.error("Use a clean checkout")
    before = (ROOT / "game" / SEED).read_bytes()
    if candidate is not None:
        after = candidate.read_bytes()
    elif before.startswith(EXTENDS + b"\n"):
        after = EXTENDS + b" # CI06 ordinary comment.\n" + before[len(EXTENDS) + 1:]
    else:
        after = before
    if not comment_pair(before, after):
        report = {
            "verdict": "unknown",
            "reason": "refused before staging: outside ordinary opening-line comment scope",
            "candidate_executed": False,
            "shortcut_used": False,
        }
        (output / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report))
        return 1
    started = perf_counter()
    subprocess.run([sys.executable, str(Path(guard.__file__).resolve())], check=True)
    guard_time = perf_counter() - started
    with TemporaryDirectory(prefix="ci06-saveguard-") as directory:
        folder = Path(directory)
        project = folder / "project"
        stage_project(ROOT, project, ignore=shutil.ignore_patterns(".godot", "__pycache__"))
        env = dict(os.environ, LIBGL_ALWAYS_SOFTWARE="1")
        for key in ("HOME", "APPDATA", "LOCALAPPDATA", "XDG_DATA_HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
            profile = folder / "profile" / key
            profile.mkdir(parents=True)
            env[key] = str(profile)
        raw_manifest = json.loads((project / "data/prebaked_atlas_manifest.json").read_text())
        for name, expected in raw_manifest["source_sha256"].items():
            if file_sha(project / name) != expected:
                raise RuntimeError(f"Staged atlas dependency differs from the raw manifest: {name}")
        source = project / SEED
        if source.read_bytes() != before:
            raise RuntimeError("Staged atlas source differs from the admitted baseline")
        dependencies = {name: digest for name, digest in raw_manifest["source_sha256"].items()
                        if name != SEED}
        source.write_bytes(after)
        report = verify_experiment(
            lambda: compare(project, before, after, dependencies,
                            lambda a, b: token_pair(a, b, engine, env, output)),
            lambda: rendered_parity(project, engine, env, output, head),
        )
        report.update(head=head, tree=git("rev-parse", "HEAD^{tree}"), path=SEED,
                      baseline_source_sha256=hashlib.sha256(before).hexdigest(),
                      candidate_source_sha256=file_sha(source), guard_seconds=guard_time,
                      engine_sha256=engine_hash,
                      dependency_sha256=dependencies,
                      reviewed_manifest_sha256=file_sha(guard.MANIFEST),
                      shortcut_used=False)
    (output / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    return 0 if report["verdict"] == "equal" else 1


if __name__ == "__main__":
    sys.exit(main())

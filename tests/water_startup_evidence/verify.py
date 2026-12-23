"""Review tool prototype. A passing synthetic unit test is never renderer evidence."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image

BASE = "8138211474a6adb4dffa593b0e80a8c1c7a92f41"
BASE_TREE = "a2fadecbae81b1d129544ce4c82e64cb669f5a69"
ARCHIVE = "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3"
ENGINE = "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3"
BOOTS = ("boot-loading", "boot-welcome", "boot-playable")
GROUP = "Loading resource: res://assets/cache/native_white_water_startup.tres\n"
LIFT = "Loading resource: res://assets/furniture/kitchen/Lift1.png\n"
PRODUCTION = {
    "game/assets/cache/native_white_water_startup.tres": "db2417ee56de15ca674bb92e7cb3c601d132ae3c",
    "game/scripts/rendering/startup_image_owner.gd": "a52f46363a1ee425d7eaee402679b07fdf5b25e1",
}
MODES = ("stock", "off", "on")
PHASES = ("station", "staff", "table")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"duplicate JSON key {key}")
        out[key] = value
    return out


def read_json(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 512_000, f"invalid manifest: {path}")
    def reject_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")
    return json.loads(path.read_text(), object_pairs_hook=unique, parse_constant=reject_constant)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def review(directory, candidate_commit, candidate_tree):
    require(re.fullmatch(r"[0-9a-f]{40}", candidate_commit) and candidate_commit != BASE, "invalid candidate revision")
    require(re.fullmatch(r"[0-9a-f]{40}", candidate_tree) and candidate_tree != BASE_TREE, "invalid candidate tree")
    names = BOOTS + tuple(f"turn{i}-{phase}" for i in range(4) for phase in PHASES)
    expected_files = {name + ".png" for name in names} | {"frames.json", "source.json", "native.log"}
    compared, evidence = {}, {}
    for mode in MODES:
        arm = directory / mode
        require(arm.is_dir() and not arm.is_symlink(), f"missing real arm: {mode}")
        require({p.name for p in arm.iterdir()} == expected_files, f"{mode}: missing or unexpected evidence files")
        require(all(p.is_file() and not p.is_symlink() for p in arm.iterdir()), f"{mode}: not isolated regular evidence files")
        source = read_json(arm / "source.json")
        identity = (BASE, BASE_TREE, {}) if mode == "stock" else (candidate_commit, candidate_tree, PRODUCTION)
        require((source.get("commit"), source.get("tree"), source.get("production_blobs")) == identity, f"{mode}: stale/wrong source or unreviewed production delta")
        require(source.get("native_archive_sha256") == ARCHIVE and source.get("native_executable_sha256") == ENGINE, f"{mode}: unpinned engine")
        require(source.get("mode") == mode and source.get("exit") == 0 and source.get("isolated_native_profile") is True, f"{mode}: incomplete or not isolated")
        require(source.get("review_flag_used") is (mode == "on"), f"{mode}: unexpected native opt-in flag")
        require(re.fullmatch(r"[0-9a-f]{64}", source.get("observer_sha256", "")), f"{mode}: observer is not identified")
        if mode == "stock":
            expected_observer = source["observer_sha256"]
            require(isinstance(source.get("x11_packages"), str) and source["x11_packages"], "stock: no X11 provenance")
            expected_x11 = source["x11_packages"]
        require(source["observer_sha256"] == expected_observer and source.get("x11_packages") == expected_x11, f"{mode}: unmatched renderer producer")
        require((arm / "native.log").stat().st_size <= 8_000_000, f"{mode}: native log too large")
        log = (arm / "native.log").read_text()
        require("Godot Engine v4.6.3.stable.official.7d41c59c4" in log, f"{mode}: native engine startup missing")
        require(log.count(f"LL_PROVIDER_RENDERED {len(names)}\n") == 1, f"{mode}: native process did not complete")
        require(not re.search(r"LL_PROVIDER_(REFUSED|FIXTURE_ONLY)|(^|\n)(ERROR:|SCRIPT ERROR:|WARNING:.*(?:leak|RID))", log), f"{mode}: failed or headless-only execution")
        require(LIFT in log, f"{mode}: base Water resource load not observed")
        require((GROUP in log) is (mode == "on"), f"{mode}: default-off/opt-in not actually exercised")
        if mode == "on":
            require(log.index(GROUP) < log.index(LIFT), "Water opt-in did not have real lead before first Lift load")
        manifest = read_json(arm / "frames.json")
        require(manifest.get("engine") == "4.6.3-stable (official)" or str(manifest.get("engine", "")).startswith("4.6.3-stable"), f"{mode}: engine manifest mismatch")
        require(manifest.get("scope") == "water" and manifest.get("display", "").lower() == "x11" and manifest.get("renderer", "").lower().startswith("llvmpipe") and manifest.get("fixture_only") is False, f"{mode}: not genuine X11 software framebuffer")
        states = manifest.get("frames", {})
        require(set(states) == set(names), f"{mode}: missing/unexpected state phases")
        for turn in range(4):
            rows = [states[f"turn{turn}-{phase}"] for phase in PHASES]
            keys = ("actor_guest", "token", "station")
            require(all(all(type(r.get(k)) is int and r[k] > 0 for k in keys) for r in rows), f"{mode}: missing active actor/token/station")
            require(all(all(r[k] == rows[0][k] for k in keys) for r in rows), f"{mode}: wrong item or order gained custody")
            for i, (r, phase) in enumerate(zip(rows, PHASES)):
                require(r.get("turn") == turn and r.get("art_ready") is True and r.get("custody") == phase and type(r.get("step")) is int and 0 <= r["step"] < 2500, f"{mode}: invalid graph edge {turn}/{phase}")
                require(i == 0 or r["step"] > rows[i-1]["step"], f"{mode}: unordered service edges")
        require(states[BOOTS[0]] == {"state":"loading","world_seconds":0,"service_remainder":0,"customers":0}, f"{mode}: no genuine opaque loading phase")
        welcome = states[BOOTS[1]]
        require(welcome.get("state") == "welcome" and all(welcome.get(k) == 0 for k in ("world_seconds","service_remainder","customers")) and welcome.get("ready_atlases") == 2 and welcome.get("terminal_frames", 0) >= 4, f"{mode}: welcome bypassed original readiness")
        require(states[BOOTS[2]] == {"state":"cafe","fresh":True,"saved_games":0}, f"{mode}: no real native Skip→café handoff")
        frames = {}
        for name in names:
            path = arm / (name + ".png")
            require(path.stat().st_size <= 6_000_000, f"{mode}: oversize capture {name}")
            with Image.open(path) as image:
                require(image.format == "PNG" and image.size == (1360, 880) and getattr(image, "n_frames", 1) == 1, f"{mode}: invalid PNG or dimensions {name}")
                rgba = image.convert("RGBA")
                require(any(hi-lo > 16 for lo,hi in rgba.getextrema()[:3]), f"{mode}: blank native framebuffer {name}")
                frames[name] = {"png_sha256": digest(path.read_bytes()), "rgba_sha256": digest(rgba.tobytes())}
        for turn in range(4):
            require(len({frames[f"turn{turn}-{phase}"]["rgba_sha256"] for phase in PHASES}) == 3, f"{mode}: repeated placeholder in visible service frames for {turn}")
        require(len({frames[name]["rgba_sha256"] for name in BOOTS}) == len(BOOTS), f"{mode}: repeated placeholder in startup frames")
        if mode == "stock":
            compared = {"states": states, "frames": frames}
        else:
            require(states == compared["states"], f"{mode}: a native timing/readiness/custody edge changed")
            changed = [name for name in names if frames[name]["rgba_sha256"] != compared["frames"][name]["rgba_sha256"]]
            require(not changed, f"{mode}: unequal independently decoded RGBA: {changed}")
        evidence[mode] = {"source": source, "frames": frames, "state": states}
    return {"scope": "water", "condition": "Matched current source and native synthetic-flow X11 framebuffer; not atlas regeneration or production qualification", "arms": evidence}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--candidate-commit", required=True)
    p.add_argument("--candidate-tree", required=True)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    result = review(args.input,args.candidate_commit,args.candidate_tree)
    with args.output.open("x") as file:
        json.dump(result,file,indent=2,sort_keys=True)
        file.write("\n")


if __name__ == "__main__":
    main()

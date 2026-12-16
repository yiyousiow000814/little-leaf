"""Test live region submission against the same unpacked original-art crops.

Run only in an imported disposable stage with steam.bin and the wall control.
The optional crops are outside approved renderer admission, even when atlas
packing matches the loose reference. Always compare against the game too.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from paired import signature
import stage
from verify_frames import CLOTHING_PACK, RIBBONS, WALL_PACK, require

ARM = "watch_packets_compiled_persistent_cast_planes_WM"

EXPORT = """extends SceneTree
func _initialize():
    var args = OS.get_cmdline_user_args()
    var bundle = FileAccess.open(args[0],FileAccess.READ).get_var(false)
    if args[2]=="4":
        # Keep the original live register painter in both arms. Those
        # twelve large, state-specific textures each need their own page.
        for key in bundle.sprites.keys():
            if key.begins_with("register-"):
                bundle.sprites.erase(key)
    var output = FileAccess.open(args[1]+"/loose.bin",FileAccess.WRITE)
    output.store_var(bundle,false)
    output.close()
    var sources = bundle.sprites.duplicate(true)
    if not preload("res://sprite_pages.gd").pack_layers(bundle) or not verify_regions(sources,bundle):
        push_error("Sprite catalog, placement or padded pixels changed")
        quit(1)
        return
    var regions = {}
    for key in bundle.sprites:
        regions[key]=bundle.sprites[key].page
    print("REGIONS ",JSON.stringify(regions))
    output = FileAccess.open(args[1]+"/packed.bin",FileAccess.WRITE)
    output.store_var(bundle,false)
    output.close()
    quit()

# Separate a changed source crop from differences introduced at draw time.
# Verify one decoded page at a time. Include the entire two-texel apron.
func verify_regions(sources, bundle):
    if sources.keys()!=bundle.sprites.keys():return false
    var count=0
    for index in bundle.sprite_pages.size():
        var page=Image.new()
        if page.load_png_from_buffer(bundle.sprite_pages[index])!=OK:return false
        page.convert(Image.FORMAT_RGBA8)
        for key in sources:
            var tile=bundle.sprites[key]
            if tile.page!=index:continue
            var source=sources[key]
            if source.pivot!=tile.pivot or source.scale!=tile.scale or source.size!=tile.size:return false
            var region=Rect2i(tile.region)
            if Rect2(region)!=tile.region or region.size!=source.size:return false
            var padded=region.grow(2)
            if not Rect2i(Vector2i.ZERO,page.get_size()).encloses(padded):return false
            var loose=Image.new()
            if loose.load_png_from_buffer(source.png)!=OK or loose.get_size()!=region.size:return false
            loose.convert(Image.FORMAT_RGBA8)
            var expected=Image.create_empty(padded.size.x,padded.size.y,false,Image.FORMAT_RGBA8)
            expected.fill(Color(0,0,0,0))
            expected.blit_rect(loose,Rect2i(Vector2i.ZERO,region.size),Vector2i(2,2))
            if expected.get_data()!=page.get_region(padded).get_data():
                push_error("Padded RGBA mismatch for "+str(key))
                return false
            count+=1
    return count==sources.size()
"""


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def probe(project, loose, original, output, engine, pages):
    require(not output.is_relative_to(stage.ROOT), "external output required")
    require(sha(loose) == CLOTHING_PACK and sha(project/"steam.bin") == RIBBONS, "wrong inputs")
    require(sha(project/"cafe_planes.bin") == WALL_PACK, "expected control stage")
    output.mkdir(parents=True)
    copy = output / "game"
    shutil.copytree(project, copy, ignore=shutil.ignore_patterns("export_templates", ".godot"))

    def launch(job, flags):
        profile = output / job / "saveguard"
        profile.mkdir(parents=True)
        env = dict(os.environ, PERF_SCENE=ARM, PERF_OUTPUT=str(profile.parent))
        for key in ("HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "APPDATA", "LOCALAPPDATA"):
            env[key] = str(profile)
        log = profile.parent / "engine.log"
        with log.open("wb") as stream:
            code = subprocess.run([engine, "--path", copy, *flags], env=env, stdout=stream,
                                  stderr=subprocess.STDOUT, timeout=180).returncode
        text = log.read_text(encoding="utf-8", errors="replace")
        require(code == 0 and "ERROR:" not in text, str(log))
        return text

    launch("import", ["--headless", "--import"])
    script = output / "export.gd"
    script.write_text(EXPORT, encoding="utf-8")
    report = launch("export", ["--headless", "--script", script, "--", loose, output, str(pages)])
    regions, = [json.loads(line[8:]) for line in report.splitlines() if line.startswith("REGIONS ")]
    require(len(set(regions.values())) == pages, "changed page count")
    base = json.loads((original/"result.json").read_bytes())
    source = (project/"candidate.sha").read_text().strip()
    require(base["supervision"]["assets"] == {"steam.bin": RIBBONS, "cafe_planes.bin": WALL_PACK},
            "incorrect original geometry")
    seen = set()
    summary = {}
    for job in ["control", "loose", "packed"]:
        if job == "control":
            row = base
        else:
            shutil.copyfile(output / (job+".bin"), copy/"cafe_planes.bin")
            (copy/"planes.sha").write_text(sha(copy/"cafe_planes.bin"))
            launch(job, ["--resolution", "1360x880", "--audio-driver", "Dummy", "--fixed-fps", "60", "--disable-vsync"])
            row = json.loads((output/job/"result.json").read_bytes())
        guard = row["supervision"]
        require(guard["source"] == source and guard["scenario"] == ARM and guard["run_id"] not in seen and
                row["renderer"] == base["renderer"] and row["switches"] == ARM.split("_")[:-1] and
                guard["phases"][-2][0] == "visual" and not row["errors"] and not guard["hidden"] and
                row["backend"] == [True]*3 and row["packets"][0] and len(set(row["full"])) == 150 and
                row["planes"] == [84, 0, 1, True, 150] and signature(row) == signature(base), "invalid replay")
        require(guard["assets"] == {"steam.bin": RIBBONS, "cafe_planes.bin": sha(copy/"cafe_planes.bin")},
                "changed asset binding")
        seen.add(guard["run_id"])
        offered, resident, builds, calls = row["sprites"]
        if job != "control":
            require(offered == len(regions) and calls and set(calls) <= set(regions) and
                    min(calls.values()) > 0 and row["cast"][1] == 0, "inactive layer")
        if job == "loose":
            reference = row
        if job == "packed":
            require(row["packets"][4] == pages and 0 < row["packets"][5] <= 2 and
                    calls == reference["sprites"][3], "changed page use or submissions")
        summary[job] = dict(run=guard["run_id"], bundle=guard["assets"]["cafe_planes.bin"],
                            keys=len(calls), resident=resident, builds=builds, pages_used=sorted({regions[k] for k in calls}),
                            decoded=row["decoded_bytes"], alpha_contacts=row["layer_samples"]==base["layer_samples"],
                            changed=sum(x!=y for x,y in zip(row["full"], base["full"], strict=True)))
    summary["loose_vs_packed"] = sum(x!=y for x,y in zip(row["full"],reference["full"],strict=True))
    print(json.dumps(summary,indent=2))
    (output/"summary.json").write_text(json.dumps(summary,indent=2))
    require(not summary["loose_vs_packed"] and not summary["packed"]["changed"] and
            summary["packed"]["alpha_contacts"] and len(summary["packed"]["pages_used"]) == pages,
            "atlas parity or page coverage remains open")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stage", "loose", "original", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    parser.add_argument("--pages", type=int, choices=(4, 15), default=4)
    args = parser.parse_args()
    probe(args.stage.resolve(), args.loose.resolve(), args.original.resolve(),
          args.output.resolve(), args.engine, args.pages)

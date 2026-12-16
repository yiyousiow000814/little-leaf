"""Real scene and cleanup tests in fresh, external native profiles only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import stage
from verify_frames import RIBBONS, WALL_PACK, require

sys.path.insert(0, str(stage.ROOT / "tests"))
from run_integration_candidate import EXCLUDE, stage_project

# Reuse the real input fixture's setup. Keep probe captures separate from
# its original pointer and custody assertions, which run unmodified.
PROBE = """
 var art = game.illustration
 var enabled = OS.get_environment("EXPECT_PACKETS") == "1"
 check(art.get_script().resource_path.ends_with("/asset_cafe.gd")==enabled,"renderer")
 if enabled:check(art.bundled and art.packets_enabled and art.compiled and art.ribbons,"configuration")
 var limits = art.camera_zoom_limits()
 var geometry = preload("res://scripts/rendering/cafe_floor_geometry.gd")
 var records = []
 for seed in [-1, 0, 11, 22, 33]:
  var id = fresh("banana" if seed<0 else "crumbs")
  check(id>0,"spawn")
  var entry = game.floor_tasks.messes[id]
  entry.floor_spill = seed==33
  entry.spill_cleaned = false
  if entry.floor_spill:
   entry.floor_debris = "none"
   entry.trash_owner = "none"
  entry.mess_shape = geometry._build(entry,absi(seed),.55)
  for zoom in [limits.x, clampf(1.0,limits.x,limits.y),limits.y]:
   art.zoom=zoom
   art.pan_offset=Vector2.ZERO
   art.update_projection(false)
   art.pan_offset+=Vector2(680,440)-art.iso(entry.floor_target.x,entry.floor_target.y)
   art.update_projection(false)
   for amount in ([1.0,.63,.12,0.0] if entry.floor_spill else [0.0]):
    entry.spill_remaining=amount
    art.queue_redraw()
    await settle()
    var center=art.iso(entry.floor_target.x,entry.floor_target.y)
    var rect=Rect2i(Vector2i(center)-Vector2i(64,64),Vector2i(128,128))
    check(Rect2i(0,0,1360,880).encloses(rect),"visible probe")
    var picture=root.get_texture().get_image().get_region(rect)
    check(picture.save_png(OS.get_environment("SNAPSHOT_DIR")+"/"+str(records.size())+".png")==OK,"save")
    var digest=HashingContext.new()
    digest.start(HashingContext.HASH_SHA256)
    digest.update(picture.get_data())
    var mask=PackedByteArray()
    var hits=0
    for y in range(-30,31,3):
     for x in range(-42,43,3):
      var hit=int(not cleaner.hit(center+Vector2(x,y),false).is_empty())
      mask.append(hit)
      hits+=hit
    records.append([seed,zoom,amount,digest.finish().hex_encode(),hits,mask.hex_encode(),str(entry.mess_shape.spill_outline),str(center)])
 if enabled:
  check(art.litter_batches>0 and art.source_builds>0,"no live litter")
  # Compare expanded triangle streams, including tint, alpha and winding.
  # A second contour exercises nonzero base indices and a repeat hits the cache.
  var cache = {}
  for repeat in 2:
   var packed_outline = preload("res://scripts/rendering/asset_cafe.gd").ProjectedContour.new(cache)
   var original_outline = preload("res://scripts/rendering/ordered_pocket_triangles.gd").new()
   for width in [.7, 1.25]:
    var points = PackedVector2Array([Vector2(-4,2),Vector2(0,-3),Vector2(8,1),Vector2(3,2),Vector2(2,5)])
    var tint = Color(.25,.5,.75,.65)
    check(original_outline.append_contour(points,tint,width),"source contour")
    check(packed_outline.append_contour(points,tint,width),"indexed contour")
   check(packed_outline.vertices.size()==original_outline.vertices.size()-24,"shared feather vertices")
   check(packed_outline.indices.size()==original_outline.indices.size(),"triangle count")
   for i in original_outline.indices.size():
    var source_index = original_outline.indices[i]
    var target_index = packed_outline.indices[i]
    check(original_outline.vertices[source_index]==packed_outline.vertices[target_index] and original_outline.colors[source_index]==packed_outline.colors[target_index],"ordered AA coverage")
  var rows=game.model.items
  var old=rows[0]
  var replacement=old.duplicate(true)
  art._index_presentation_items()
  rows[0]=replacement
  check(is_same(art._index_presentation_items()[old.id],replacement),"equal row replacement")
  replacement.x+=1
  var builds=art.index_builds
  art._index_presentation_items()
  check(art.index_builds==builds+1,"moved item")
  rows[0]=old
  check(is_same(art._index_presentation_items()[old.id],old),"restored row")
 game.queue_free()
 var drain=await AudioDrain.wait_for_mixer_cycles(self)
 check(drain.ok,"mixer retirement")
 print("GROUND_FRAMES ",JSON.stringify(records))
 quit(0 if failures.is_empty() else 1)
"""


def run(output, assets, engine):
    require(not output.is_relative_to(stage.ROOT), "external output required")
    output.mkdir(parents=True)
    project = output / "project"
    stage_project(stage.ROOT, project, tests=True, ignore=EXCLUDE)
    for name, expected in [("cafe_planes.bin", WALL_PACK), ("steam.bin", RIBBONS)]:
        require(hashlib.sha256((assets / name).read_bytes()).hexdigest() == expected, name)
        shutil.copyfile(assets / name, project / name)
    test = "tests/service/test_manual_ground_cleanup.gd"
    source = (project / test).read_text(encoding="utf-8")
    prefix, marker, _ = source.partition(" var identity:Dictionary={}")
    require(marker, "changed cleanup fixture")
    # Retain the fixture helper methods following run().
    helpers = source[source.index("\nfunc ", source.index("func run()")):]
    (project / "probe.gd").write_text(prefix + PROBE + helpers, encoding="utf-8")

    def execute(job, flags, enabled=False):
        home = output / job / "saveguard"
        home.mkdir(parents=True)
        env = dict(os.environ, SNAPSHOT_DIR=str(home.parent), EXPECT_PACKETS=str(int(enabled)))
        for key in ("APPDATA", "LOCALAPPDATA", "HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
            env[key] = str(home)
        log = output / job / "engine.log"
        with log.open("wb") as stream:
            code = subprocess.run([engine, "--path", project, *flags], env=env, stdout=stream,
                                  stderr=subprocess.STDOUT, timeout=180).returncode
        text = log.read_text(encoding="utf-8", errors="replace")
        require(code == 0 and "ERROR:" not in text, str(log))
        return text

    execute("import", ["--headless", "--import"])
    baseline = None
    for mode in ["original", "packets"]:
        enabled = mode == "packets"
        if enabled:
            (project / "override.cfg").write_text(
                f'[little_leaf]\nrender/planes_sha256="{WALL_PACK}"\nrender/live_cast=true\n'
                'render/persistent=true\nrender/compiled=true\nrender/packets=true\nrender/bundled=true\n')
        for script, label in [(test, "MANUAL_GROUND_CLEANUP_RESULT"), ("probe.gd", "GROUND_FRAMES")]:
            args = ["--resolution", "1360x880", "--audio-driver", "Dummy", "--fixed-fps", "60",
                    "--disable-vsync", "--script", "res://" + script, "--", "--visual-qa",
                    "--fresh-review", "--skip-tutorial"]
            log = execute(mode + "-" + label, args, enabled)
            line, = [line for line in log.splitlines() if line.startswith(label + " ")]
            result = json.loads(line[len(label)+1:])
            if script == test:
                require(not result["failures"] and result["native_render_verified"] and
                        not result["pointer_checks_skipped"], mode)
                print(mode, "native checks", result["checks"])
            else:
                require(len(result) == 24 and all(len(row[5]) == 1218 for row in result) and any(row[4] for row in result), "coverage")
                if baseline is None:
                    baseline = result
                require(baseline == result, "floor image or pick mismatch")
                print(mode, "ground samples", len(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("assets", type=Path)
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    args = parser.parse_args()
    run(args.output.resolve(), args.assets.resolve(), args.engine)

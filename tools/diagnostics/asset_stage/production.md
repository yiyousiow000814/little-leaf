# Live cafe renderer selection

Draft #557, reference Main a7e3fc28 (#567). No replacement enabled in the
project. A disposable build may set `little_leaf/render/planes_sha256` to the
digest of a compiled `res://cafe_planes.bin` before the main scene starts.
Omit the setting to revert. Keep `res://steam.bin` alongside the bundle.
Missing or mismatched files leave the original artist in charge.

The live cafe subclass uses the production model, animation, input and painter
slots. At a layout change it matches walls and openings together. Preview,
edits, unsupported layouts, different depth cuts and translucent walls use the
original painter. A shared point table is projected on a camera change. Depth
and tie order come from live gameplay. Each slot submits its consecutive solid
faces together, preserving the original UVs on textured faces. There is no
overlap apron. Door furniture, entrance mat and threshold keep their original
slots. The two steam ribbons use the artist's arrays with live transforms,
release times and tint.

## Reproduce on a disposable profile

Use the original wall export from #567 and #566 steam arrays. Run the compiler
with the same Godot as the project, against an imported disposable copy.
Supply absolute paths. Keep generated assets and captures outside Git.

```powershell
$lab = (Resolve-Path tools/diagnostics/asset_stage).Path
& $env:GODOT_BIN --headless --path $game --script "$lab/compile_planes.gd" -- $walls $steam $bundle
python "$lab/stage.py" $scratch GLZ planes_GLZ GZ planes_GZ W104Z planes_W104Z WLM planes_WLM WM planes_WM --planes $bundle --steam $steam
& $env:GODOT_BIN --headless --path "$scratch/stage" --script "$lab/check_planes.gd"
python "$lab/test_planes.py"
```

Append the service parts directory and the additional shirt directory to the
compiler arguments for the separate sprite comparison. Use a fresh output
and stage. This pack can replace three-quarter shirts, aprons, staff rings and
registers along with waiter straps, cases and moving tablets. The live solver
owns hand placement. It changes pixels and is withheld. Do not substitute its performance
or its appearance for the wall pack. Only requested textures become resident.
The maximum admitted decoded area is 30 million texels per artist. Unchanged
slot contents may keep references until the artist is freed.

Use [benchmark admission](INTEGRITY.md) for every device. Timed native-artist
frames check a changing generation, scene visibility and a rotating submitted
slot. The wall variant also checks all 84 submissions and absence of fallback
in these fixtures. These signals cannot establish correct pixels in a timed
frame. Keep full replays and the eight fault and ten receipt controls separate.

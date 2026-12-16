# Stove B: editable sources

The model and bake recipe for [#597](https://github.com/yiyousiow000814/little-leaf/pull/597).
The game uses [one 2D resource](../../../../game/assets/furniture/stove_b.frames), not Blender.

## Edit

Open a copy in Blender 4.3.2 with auto-run off. No linked libraries, add-ons,
character files or external textures are required.

- [Little-Leaf-Simmer.blend](sources/Little-Leaf-Simmer.blend): range, covered pan,
  grip, twelve animated jets and the paired B lid and vapor actions. The 672 frames
  are a bank of takes at 60 Hz. Start the two pressure shots at frames 198 and 354.
- [Covered-Rim.blend](sources/Covered-Rim.blend): the short transfer plume, not a
  second continuous emitter. Frames 1–16 and 17–32 are opposing views.
- [Dish-T1-B.svg](sources/Dish-T1-B.svg): the game's 110% covered-plate drawing.
  Godot rasterizes it; the final seven steam cells follow a fresh handoff only.

The [manifest](manifest.json) distinguishes the [original inputs](../../../../game/assets/furniture/PROVENANCE.json)
from these editable copies. The copies omit editor history, the unused A actions
and prior camera, light and world append references. Active mesh geometry,
shape keys and animation curves are unchanged. This is project-original art;
no third-party artwork or separate license is included.

## Rebuild

From the repository root, choose a **new** output directory outside the checkout.
The matched toolchain is Linux x86-64, Blender 4.3.2 CPU, Godot 4.6.3 stable
(official), Python 3.12.16 and Pillow 13.0.0. Do not disable assertions.

```sh
python3 docs/art-audio/blender/stove-b/rebuild.py ../stove-b-out --blender blender --godot godot --threads 3
cmp ../stove-b-out/stove_b.frames game/assets/furniture/stove_b.frames
```

Use executable paths as needed. To use the original loader after a future change,
pass `--project` pointing to a checkout of [the #597 revision](https://github.com/yiyousiow000814/little-leaf/commit/4b146c13614d62b58aad20ea0763101645c97e0a).
The script copies the two loader files into the output directory and never installs
the result. It checks 402 RGBA regions, output bytes and 128 station samples.
The four orientations use fixed lighting and a 384-square camera frame with a
floor pivot of (192, 256), sampled at 4x. The vent adds compensated headroom.

This is a locked reconstruction, not an automatic approval of changed art.
For a new version, review changed inputs, crops, hand contacts and output in
game before replacing the reference hashes.

# Basic record player

The cabinet shares the oak collection's camera, light rig and wood shader.
Open `Little-Leaf-Vinyl.blend` to inspect the five sleeves, turntable and arm.
For a clean rebuild use a scratch copy of this folder and its sibling
`oak` and `bookcase` directories. The first pass replaces the Blender file.

```sh
blender --background --factory-startup --python record.py
blender --background --factory-startup --python record.py -- --label
```

Stage the four Deck images in `game/assets/furniture/vinyl`. Take the even
frames of the 72-frame label pass, from label00 to label70, and number them
Label00 to Label35. Run `tools/art/pad_baked_edges.gd` with `--write` on the
staged PNGs using absolute paths, then reimport and run the whole-folder
`--check`. Each Deck pick mask is a Godot BitMap made with
`create_from_image_alpha(image, 0.5)` and saved as Deck0.res through Deck3.res.

The retained cabinet has a 43,62 anchor at 16 texels per authored pixel.
Only the 16 × 8 label changes during playback. Its 36 frames at 20 Hz give
one revolution in 1.8 seconds. Test all four rotations at room scale and
maximum zoom and confirm the spindle stays centred while playing and paused.

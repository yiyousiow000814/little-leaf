# Honey Spiral

Little Leaf original, editable in Blender 4.5.9. The scene contains the ortho
camera, an animated tumbler holdout, two winding ribbons, the rising inner
light, pollen, star glints and the compositor glow. Use the absolute shape
keys on each mesh to adjust the flight. No external textures or add-ons.

Run from the repository root with a new temporary output directory. Blender
uses Cycles CPU. Keep the transparent padding around every frame for mipmaps.

```sh
blender -b docs/art-audio/blender/cup-recall/Honey-Spiral.blend -t 10 -o /tmp/leaf-recall/## -s 1 -e 48 -a
ffmpeg -start_number 1 -i /tmp/leaf-recall/%02d.png -vf "format=rgba,tile=8x6" -frames:v 1 -compression_level 9 game/assets/effects/CupRecall.png
```

The game places the 256 × 320 cells at 10 pixels per world art unit with
the glass foot at (128, 240). A single shared texture follows collection
progress from 0.12 to 0.44, about 0.46 s. The cup is hidden at 0.287,
inside the opaque interval on frames 23–28. The reduced motion setting fades
frame 26 without rotation or travel. The waiter reaches at 0.48, draws the
plate closer at 0.65 and lifts at 0.77. Neither mode changes dish ownership.

Check the imported alpha in `tests/service/test_sink_basin_visual.gd`.
Inspect the early far arc, lip closure, light above the empty table, and paw
withdrawal at play size and maximum zoom. An intentional effect change
requires visual review. No claim of approval or release is implied.

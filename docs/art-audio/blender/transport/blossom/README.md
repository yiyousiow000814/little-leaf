# Street cars

Open Blossom.blend in Blender 4.5.9 LTS. The first three collections
contain the compact car, Heather estate and Brioche bakery van. Show one
at a time in the viewport. The calibration collection is a one-tile grid.
All use the Willow camera and lights. The wheelbase is 1.323 tiles and
the bumpers fit the existing 2.2-tile traffic envelope.

Work in a scratch copy. Run the following from the repository root,
with CAR_DIR pointing to the scratch folder.

```sh
blender -b "$CAR_DIR/Blossom.blend" -t 10 --python-exit-code 1 -P "$CAR_DIR/bake.py"
blender -b "$CAR_DIR/Blossom.blend" --python-exit-code 1 -P "$CAR_DIR/measure.py"
godot --headless --path game --script "$PWD/tools/art/pad_baked_edges.gd" -- --write "$CAR_DIR"/frames/*.png
godot --headless --path game --script "$CAR_DIR/pack.gd" -- "$CAR_DIR/frames"
godot --headless --path game --script "$PWD/tools/art/pad_baked_edges.gd" -- --check
```

The first collection supplies both Honey and Mist. Each paint has 37
views with an identical ground pivot. Straight travel and parking bays use
480 × 432 cells. Intermediate turns use 240 × 216. The runtime, packer
and edge check share car_frames.gd. Refresh the hashes in PROVENANCE.json
and copy bounds.json into half_extents_tiles after rebaking. Measurements
include mirrors and bumpers, excluding ground shadows. Check the bus stop, both road directions, curved driveway
and parked wheels before accepting the new images.

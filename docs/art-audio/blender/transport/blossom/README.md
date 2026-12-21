# Street cars

Open Blossom.blend in Blender 4.5.9 LTS. Choose one numbered collection
at a time, optionally with the calibration grid. The Willow lighting and
camera apply to all nine models. Each uses the current traffic and parking
footprint. The largest half extents including the mirrors are 0.673 × 1.0985
tiles. The pivot remains at the ground under the centre of the chassis.

| Collection | Detail |
| --- | --- |
| Blossom | Honey and Mist compact cars |
| Heather | Estate with wood trim |
| Brioche | Bakery delivery van |
| Cherry | Twin-stripe coupe |
| Harvest | Farm pickup with four pumpkins |
| Mochi | Short city car with a glass roof |
| Juniper | Roof luggage and rear spare tyre |
| Buttercab | Checker stripe and top lamp |
| Tide | Camper with surfboard |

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
480 × 432 cells. Intermediate turns use 240 × 216. The two straight views share a 960 × 432 page.
Each visiting model holds one 1680 × 1080 turn page while in the lot.
The runtime, packer
and edge check share car_frames.gd. Refresh the hashes in PROVENANCE.json
and copy bounds.json into half_extents_tiles after rebaking. Measurements
include mirrors and bumpers, excluding ground shadows. Check the bus stop, both road directions, curved driveway
and parked wheels before accepting the new images.

# Street cars

Open Blossom.blend in Blender 4.5.9 LTS. Choose one numbered collection
at a time, optionally with the calibration grid. The Willow lighting and
camera apply to all 55 models. Each uses the current traffic and parking
footprint. The largest half extents including the mirrors are 1.40 × 2.71 in-game
tiles. The pivot remains at the ground under the centre of the chassis.

| Collection | Detail |
| --- | --- |
| Honey | Compact car |
| Heather | Estate with wood trim |
| Brioche | Bakery delivery van |
| Cherry | Twin-stripe coupe |
| Harvest | Farm pickup with four pumpkins |
| Mochi | Short city car with a glass roof |
| Juniper | Roof luggage and rear spare tyre |
| Buttercab | Checker stripe and top lamp |
| Tide | Camper with surfboard |
| Rosemary | Long bonnet, brass grille and suitcase |
| Petal | City car with a folding linen roof |
| Lagoon | Low sports coupe with a targa hoop and rear slats |
| Plum | Two-tone saloon |
| Alpine | Touring estate with skis |
| Basil | Short off-roader with canvas top and spare |
| Pearl | Bubble car with a panoramic visor |
| Dusk | Family MPV with sliding doors and twin sunroofs |
| Postbox | Mail van with envelope panels |
| Gelato | Ice cream van with a striped awning and a cherry cone |
| Florist | Open flower truck with a nursery tray |
| Dairy | Milk tanker |
| Timber | Strapped log carrier |
| Toolbox | Maintenance van with a roof ladder |
| Parcel | Parcel truck with tied boxes |
| Sorbet | Two-seat roadster with a stitched canvas top |
| Fawn | Two-tone saloon with rear suitcase |
| Lychee | Glass roof microcar |
| Comet | Gravel rally coupe with four driving lamps |
| Gull | Finned hardtop |
| Stream | Electric crossover |
| Auburn | Vented fastback with rear wing |
| Woody | Wood panel estate |
| Campfire | High roof camper |
| Sunday | Hatch with a picnic hamper |
| River | Kayak touring car |
| Checkers | Chequered city cab |
| Scout | Trail SUV with brush guard |
| Sunbeam | School shuttle |
| Harbor | Harbour patrol car |
| Ember | Fire tender with hose reel |
| Clover | Village ambulance |
| Hook | Recovery truck |
| Quarry | Tipper with stones |
| Mixer | Concrete mixer |
| Bales | Bale carrier |
| Soda | Soda crates |
| Melon | Watermelon truck |
| Citrus | Orange grower |
| Nectar | Beehive transport |
| Marina | Fish delivery |
| Pretzel | Mobile bakery |
| Roast | Coffee van |
| Matcha | Dumpling van |
| Library | Travelling bookshop |
| Mist | Compact with roof trim |

Use a fresh frames directory. The Occupied shape keys let the cushion,
headrest and cargo panel adapt to a seated character. The exterior bake
resets these keys in memory.

Work in a scratch copy. Run the following from the repository root,
with CAR_DIR pointing to the scratch folder.

```sh
blender -b "$CAR_DIR/Blossom.blend" -t 10 --python-exit-code 1 -P "$CAR_DIR/bake.py"
blender -b "$CAR_DIR/Blossom.blend" --python-exit-code 1 -P "$CAR_DIR/measure.py"
godot --headless --path game --script "$CAR_DIR/pack.gd" -- "$CAR_DIR/frames"
godot --headless --path game --script "$PWD/tools/art/pad_baked_edges.gd" -- --write
godot --headless --path game --script "$PWD/tools/art/pad_baked_edges.gd" -- --check
```

Pad each packed cell before importing the final PNGs. The crop keeps
the vertical extent and removes four empty pixels per side.

Each paint has 180 independent Blender exposures from 0 to 358° in 2°
steps. Do not mirror the frames. Cargo, lettering and lighting must stay
attached to the same side through a front or rear view. Slots 180 through
183 contain the four exact 45°, 135°, 225° and 315° views at 552 × 480 on
a 1104 × 960 page. Other angles use a 276 × 240 canvas, cropped to 268 × 240
around the ground pivot (92, 110) at 1×. Each 4020 × 1440 page has 15 × 6 cells.
Turn.png holds the arriving arc through 0°, ExitTurn.png the departing arc
through 180°. Street traffic and parked cars use only the four exact views.
The driveway admits one maneuver at a time. Request only its half of the
orbit and release it when clear.

The runtime and packer use the same fleet list. The edge check and both
consumers share car_frames.gd. Refresh the hashes in PROVENANCE.json
and copy bounds.json into half_extents_tiles after rebaking. Measurements
include mirrors and bumpers, excluding ground shadows. Check the bus stop,
both road directions, curved driveway and parked wheels before accepting
the new images.

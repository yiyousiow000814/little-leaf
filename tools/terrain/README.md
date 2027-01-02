# Little Leaf world relief

Standalone Godot 4.6.3 Forward+ scene. Start from the repository root with
`godot --path game --rendering-method forward_plus --scene res://terrain/world.tscn`.
Tab advances shots, Space toggles free flight, left drag turns, WASD flies,
Q/E descend/ascend, Shift accelerates, Home restarts and Escape exits.

Current world data comes from a5cb0c6c09def34aa84ade4296ac160497c56b83, Git blob 427d3f905b6b3c012bbb66b9d43d1d3ac5bb0114. Use tools/world_map/data/world_data.tar.xz as the argument to build.py. This version already contains the coast and the original canyon. Do not supply a coast export path. The sole new height delta is outlets.csv, keyed to the source grid with strict before-value checks. Creek heights use creek_profile.csv in the detailed channel.
Run build.py and banks.py with that archive, then canyon.py, valley.py, groves.py with the same archive (groves only), and verify.py with the archive. The cliff bake also requires scikit-image.
Requires numpy, scipy, Pillow and shapely 2. Include terrain/archipelago.bin in exports.
The atlas uses metre units, +X east, +Z south, +Y up, pixel centres (3+6i,3+6j).
No change to the default game scene. This is a flight viewer without walking collision.
For captures set CAFE_OUT to an existing folder and add `--fixed-fps 30 --resolution 1920x1080`
before the scene option and `-- --film` or `-- --map` after it.

## Surface review

Use -- --coast for 12 shoreline takes. Use the build order above.
The world atlas preserves the original coastline polygons. The water correction at (6039,11175) is in the source.
The low shore overlay protects roads, buildings, inland water and shipping.
Zones blue encodes rock exposure, reef footprints and coral concentration.
Only rebase on reviewed grids. Never reapply a baked slope to a newer revision.
Outside the coast and Red Rock survey edits, terrain and water heights preserve
the 16-bit source values. The material follows
the elevation and offshore colour ramps in tools/world_map/generator/export.py.
The missing land0.npz prevents an exact biome rebuild. The sand outline is an
estimate from the supplied overview constrained by the nterr.py cape falloff.
An unlock region must never become a terrain mask. Tree crown colours belong
to a future vegetation layer. There are no trees baked into this ground.

## Low flight and ground detail

Start the same scene with `-- --detail` for 12 close views, or
`-- --detail --scout` and `-- --detail --film` with CAFE_OUT set for captures.
The normal world overview is unchanged as the default itinerary. Export
terrain/minerals.bin and terrain/banks.bin alongside terrain/archipelago.bin.
Rebuild with `python tools/terrain/minerals.py` and
`python tools/terrain/banks.py QA3D/Terrain/Littoral/496263bf.xz`, then run verify.py.
Regenerate both archipelago and banks when the source map changes.

The near grid samples every 2 m between 6 m source posts. Interpolated rock
relief fades between 130 and 332 m. The bank shader uses distance to the union
of the 18 water polygons, with a wet-mask fallback on narrow streams. It eases
the *visible bed* by at most 1.65 m near inland shorelines and retains the original
water heights. This is not a collision mesh. The stone pools use the same
near-grid triangle sampling. They are decorative and do not reserve gameplay
space. Mask these out for paved areas and buildings when adding those layers.
QA compares fixed views, not all possible positions or hardware performance.

## Red Rock Canyon

The offline bake also requires `scikit-image` (tested with 0.26.0).
Run `python tools/terrain/canyon.py` after rebuilding the world archive, then
`python tools/terrain/valley.py`, followed by
`python tools/terrain/verify.py QA3D/Terrain/Littoral/496263bf.xz`. Include canyon.bin and valley.bin with
the other terrain binaries. In the same world scene, use `-- --canyon` for a
seven-shot flight or append `--scout` or `--film` to capture it.

The valley occupies X [13950,15522) and Z [6240,6900) metres. canyon.json
records the #740 axis, buttes and wash. A continuous sandstone surface, scree,
a local sun-depth texture and a one-metre camera clearance field are generated
from those controls and the six-metre DEM. The rock material retains the eleven
beds and their boundaries and uses a local brick-red palette with warmer exposed
ledges, deeper red-brown recesses and pale basal sediment. The colour
adjustment lives in `canyon.gdshaderinc` and needs no geometry rebake. The narrow seasonal seep has its own
surface mesh. It does not change river polygons or create gameplay water.
The free camera samples a conservative envelope, not a player collision mesh.

Use `-- --rim` to inspect the transition from plateau to cliff in five
shots, starting at the last position of the canyon flight. The canyon
binary includes an RGBA8 field with one-metre samples for local relief
(0–18 m), exposed rock coverage and the horizontal components of the
surface normal. Rebuild canyon.bin together with the shader and scene.
Only the visual terrain and the free-camera clearance field use this
relief. This extra surface is independent of the six-metre ground revisions below.

Use `-- --wall` for five matched shots of the rim, cliff faces and buttes.
Append `--scout` for 15 stills or `--film` for 750 frames at 30 fps.
The two-metre remesh follows the upper relief. Broad planes break along
inclined joints, exposed beds form intermittent ledges and scree accumulates
below the steepest drops. Keep canyon.bin, world.gd and the terrain shaders
together. The last two compressed blocks store the cliff vertex count and
per-vertex normals so the shader can shade scree and the main wall separately.

### Western wash, central meadow and eastern slot

Use `--scene res://terrain/world.tscn -- --valley` to fly 13 five-second shots
from the sandy mouth towards the source and back to a high overview.
Append `--scout` for 39 views or `--film` for 1950 frames at 30 fps.
Set CAFE_OUT to an existing output directory before capturing.

The bake uses the C and W1 controls in canyon.json. The banks and local
grass field follow the source width, dry reach and seed. Detailed pools,
foliage, gravel bars and small changes in grade are visual interpretations
between survey points. The surface steepens over six short eastern steps
without reversing its fall. At the western end, the last 150 metres are
reserved for dry sediment. The visible trickle tapers out before that limit.

valley.bin contains compressed arrays in draw order. The first two blocks
are a 1 m RGBA field (ground cover, gravel, broad shade, base recess) and
a 1/3 m contact shade texture. Both the bed and water use 40 cm triangles
on the same grid. Each mesh stores positions, indices and two UV components
(station and signed margin or water depth). The final section contains
prototype positions, colours with wind weights, indices, then groups of
instance transforms with tint and phase, split into 156 m reaches.
Use the matching shaders, meshes and script together. Rebuild valley.bin
after changing the rock bake, source height archive or valley_models.py.

The seasonal surface in `creek.gdshader` blends over the existing bed and
stones. Ripples use downstream distance and a cross-stream coordinate.
Depth controls the jade colour and transparency. Moving, tapered highlights
fade with distance. The water uses the local sun field and a stylized sky tint.
No reflection camera or screen grab is required. A negative instance phase
marks rigid, water-worn stones with softly bevelled top planes. The bake
excludes plant bases from stone footprints and leaves the main current open.
Use valley shots 5, 9 and 11 for sunlit, mixed and shaded reviews.


## Red Rock draft handoff

Generate a height delta with `python tools/terrain/build.py QA3D/Terrain/Littoral/496263bf.xz Heights.csv`
on the original archive. Then rebuild canyon.py, run
`python tools/terrain/valley.py Creek.csv` and verify.py as above. Both CSV outputs
are optional. The build checks the input grid before applying the local edit.
It accepts an already synchronized grid without a second lift. Reconcile
conflicting local edits before updating either grid identity.

Heights.csv lists only changed 6 m posts. Use zero-based col0 and row0,
origin northwest, X east, Z south. Compare before_u16 before assigning
after_u16. Grid units are 0.02 m above -200 m. Only the 6 m grid belongs
on the world terrain. Do not add the visual cap, talus or fine bed to it.
Creek.csv is the visible trickle guide sampled at 1 m intervals, not a
replacement for the W1 dry bed, water polygons, road or bridge elevations.
Ridges alternate on the central floodplain and dry cuts connect to the plateau.
Both bridge footprints and the land under existing alignments remain reserved.

## Regional habitat study

Keep the canonical height cache unchanged. From the root run `python tools/terrain/groves.py QA3D/Terrain/Littoral/496263bf.xz` after build.py to create game/terrain/groves.bin. Input must match the source blob recorded in archipelago.bin. The output supplies soil moisture, curvature, canopy shade, cover eligibility and grouped tree transforms in 240 m cells. Placement uses a deterministic local ecology model and named centres from the archive. Masking of road, railway, plot and building cells is approximate at 6 m. The forest distribution is a visual proposal, not a map edit. The detailed island uses its own planting.

Run the world scene with `-- --survey` for the 19-shot review. The 30 Hz fixed capture lasts 87 seconds. Keep profile data separate. Compare `-- --detail --scout` against the same cameras before the change. The local evidence folder is QA3D/Terrain/Shell/Ground. Close-up art, world streaming performance, plant intersection checks, hydrology in the pending terrain revision and playability remain separate gates.

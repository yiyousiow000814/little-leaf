# Shell Island playable environment study

From the repository root, use the terrain binaries described in ../terrain/README.md. This draft uses the #740 survey at 80975d587be927d02188cd4dca7614d6101b9d5d. The earlier R3 road review used b836a62f9e7400509a7ecabafc0f4147a2e4f854. The island geometry matches after decoding. Use the checked-in runtime assets for review. Older local production notes below reference private working directories and are not required to run the scenes. The independent 6 m grid deltas in tools/terrain/outlets.csv apply only to the Red Rock area.

1. Run Python with NumPy, SciPy, Pillow and Shapely 2.1. Run `python tools/shell/island.py <world_data.tar.xz>`, `python tools/shell/markings.py`, `python tools/shell/shops.py`, `python tools/shell/dwellings.py`, `python tools/shell/sun.py`, and `python tools/shell/sun.py --driving` sequentially. These full builds regenerate island, shops and homes ownership tables. After changing building geometry, include all three corresponding `*_owners.json` files and run `tools/shell/relocation_probe.gd` in Godot. Wait for all to exit before starting the game. Regenerate both when changing exterior geometry. The 1 m near mesh samples the local world terrain, with access ramps and pads adjusted to the source floor elevations. X increases east and Godot Z increases south. One unit equals one metre.
2. Launch `godot --path game --rendering-method forward_plus --scene res://shell/island.tscn` with Godot 4.6.3. This standalone scene does not load the cafe save. Use F for the next entrance, Shift+F for previous and WASD to move. Hold the left mouse button to look around. Shift runs, Home resumes the tour, Escape exits. In the tour, Space enables free flight and Tab advances to the next shot.
3. Add `-- --check` for the 17 door sampling positions and the round-trip physics probe at each address. A 1.95 m tall, 0.78 m diameter capsule moves from outdoors to the entry zone and back. This is not a complete room navigation test. For capture, set CAFE_OUT to an existing directory and add `--fixed-fps 30 -- --film`. Add `--doors` after the separator for 60 frames per address. The directed capture uses the actual game renderer with camera paths independent of the collision probe. The export rate is not a performance measurement.
4. Optionally run `blender --background --factory-startup -P tools/shell/archive.py -- <output-directory>`. The Blender file contains painted built geometry grouped by address and site cell. Water, the procedural land surface, collision and lighting remain in Godot.
5. Run `-- --crossings` to traverse all seven crosswalks both ways. Use `-- --tour-shops --film` for the 50-second street, orchard and shop recording, `-- --facades --scout` for the matched camera set or `-- --lagoon` for the longer island route.

## Streets and gardens

Keep streets.bin, centreline.json, street_links.json, crossings.json, markings.bin, festoons.bin, island.bin, meadow.bin, island.json and light.bin together. The lane crown, raised walkways and lowered access ramps are geometry with walkable collision. The road markings conform to the exact surface triangles and do not form separate physical obstacles. Drain grates, shutters, planting and glazing are visual details. The shadow atlas excludes glass. The 3D island uses local grading for paths and entries. Those adjustments do not change the world grid.


## Street review

Use the local survey extraction in CAFE_OUT (new*.json), with a separate disposable Godot profile. After the island build regenerate markings and both lighting passes (sun.py with and without --driving). With CAFE_OUT still pointing to the survey run python tools/shell/drive_test.py --district. For the six additional parking checks repeat with --recheck instead.

Point CAFE_OUT at the new Streets/Pass folder (Streets/Parking for --recheck) only during the Godot run. Use the traffic_test.tscn scene at 30 fixed FPS with --scout for traces or --film for frames. Restore the survey environment and repeat each Python command with --verify appended. The two opposing vehicles follow precomputed steering and local sight-based speed inputs. Roundabout timing is scripted. Results apply only to these particular runs.

Run check_access.py, check_cars.py and check_paving.py after the final checks. Keep changes local during road review. Only run street_sync.py when ready to prepare the map handoff. Use Shell-Street-Review.zip for the draft revision. The earlier Shell-Streets archive is obsolete. The appendix street_review.py also needs matched Streets/Before and Streets/After catalog shots plus the Pass film frames.

## Grocery review and island shop captures

Use the island survey from the revision above with the height and water checks in survey.py. Do not apply coast offsets again. The three retail IDs are 12108, 2324 and 2488. The grocery follows the revision checklist in its original orientation. The grill and shell workshop use the new three-shop trial plans. Leave residential interiors alone.

Run the Godot checks above and `godot --path game --headless --fixed-fps 60 --script ../tools/shell/market_probe.gd` from the project root (use the absolute path of market_probe.gd if needed). The grid measures access to furniture, and the moving capsule checks the approach to the till and rear exit. Use check_access.py to measure the six drive surfaces at wheel level. Run check_market_frontage.py to check the compiled sidewalk shoulders, the mast against the roof and the full movement envelope of the fabric.

Set MARKET to a local review folder. Copy the supplied 贝壳岛房子一览.csv there, and plans/island_ids.json as ids.json. Use the island scene with --fixed-fps 30 and -- --catalog --scout. Set SHELL_VIEWS to plans/island_views.json with CAFE_OUT at MARKET/houses and 896x616. For the shop and paving, use plans/market_views.json at 1600x1100 with CAFE_OUT at MARKET/after and add --market after --scout. Create both output directories first. Run python tools/shell/market_review.py on Windows with PyMuPDF for the indexed proof book. Night and roof cutaways are inspection modes.

### Matched three-shop review

Keep MARKET and DUO set to separate absolute capture folders. Use the original CAFE_OUT survey directory during generation. From the project root, run Godot with --path game --headless --script and the absolute path to tools/shell/export_curtain.gd, then run python tools/shell/duo_sound.py. This also regenerates the camera lists via duo_views.py. Include duo_probe.gd in the headless checks.

Run res://shell/island.tscn at --fixed-fps 30 for each row. Set SHELL_VIEWS and CAFE_OUT to the expanded paths and create each capture folder first.

| SHELL_VIEWS | CAFE_OUT | Resolution | Arguments after -- |
| --- | --- | --- | --- |
| MARKET/revision.json | MARKET/after | 1600x1100 | --catalog --scout --market |
| DUO/views.json | DUO/after | 1600x1100 | --catalog --scout --duo |
| MARKET/fronts.json | MARKET/fronts | 1008x693 | --catalog --scout |
| DUO/film.json | DUO/film | 1280x720 | --duo-film --film |

Encode DUO/film/f%05d.jpg at 30 fps with DUO/ambient.wav. Keep the matched stills in MARKET/before_revision and DUO/baseline_polish/after for comparisons. Restore the survey environment and run python tools/shell/island_craft_report.py for the combined PDF.

## Three home trial and road handoff

After building island and shops, run `python tools/shell/dwellings.py` before the lighting passes. Keep homes.bin and homes.json together. Only 12102, 12157 and 12109 use the trial layouts. Test with `godot --headless --path game --script ../tools/shell/home_probe.gd` and repeat with `-- --wide`. The grid probe checks reachability near furnishings. It does not test interactive furniture.

With CAFE_OUT set to the ThreeShops survey folder and Homes created inside it, run home_views.py and road_handoff.py. Use Homes/views.json or Homes/routes.json as SHELL_VIEWS for island.tscn at 30 fixed FPS. For views set CAFE_OUT to Homes/final, use 1600x1100 and append `-- --catalog --scout --homes`. For routes use Homes/afterRoad, 1024x704 and omit --homes. Preserve the corresponding pre-change captures in Homes/old and Homes/beforeRoad. Keep matching 16:11 JPEG previews in the beforeRoad-thumb and afterRoad-thumb folders. Restore CAFE_OUT to the survey folder for home_proof.py (PyMuPDF and Microsoft YaHei) followed by package_roads.py. Use output/pdf/Shell-Road-Sync.zip for the review only. Current roads are cumulative geometry. The four only-finish pairs isolate the material revision.

For the interior-door pass run inside_views.py with the survey output directory. Capture views.json in Homes/revised and inside.json in Homes/inside, both at 1600x1100 with --catalog --scout --homes. Retain Homes/final as the pre-door comparison. In walk mode, look at the doorway and press E. Run both home_probe.gd profiles with --fixed-fps 60. Door sweeps are checked against the player. The 1 m profile is a clearance query, movement uses the actual player capsule. The updated report and handoff carry the R2 suffix. Use package_roads.py --photos to regenerate the optional archive of road photographs.

### Room hardware

The five hinged leaves turn on the common pin line of three interleaved hinges per leaf. The bedroom slider uses two independently rolling wheels with travel set by the rail and wheel radius. These details belong to the three trial homes only. Run dwellings.py then both sun passes. Moving leaf and wheel vertices use pivot-relative coordinates at load time to avoid map-scale drift. All six panels use the existing E interaction. Validate 101 poses per door via both home_probe.gd profiles. Capture hinges.json from hinge_views.py via the catalog (1280x720) before changing the hardware and preserve Homes/metalBefore. Use the same SHELL_VIEWS with Godot --path game --rendering-method forward_plus --fixed-fps 30 --resolution 1600x900 --script ../tools/shell/door_film.gd and CAFE_OUT pointing at Homes/doorfilm. Encode s%05d.jpg at 30 fps as output/pdf/Shell-Door-Hardware.mp4. The wide views run at normal speed and close-ups play at half speed. Restore the survey environment before running door_proof.py. These fixed-step captures are visual evidence only.

### Close-set hinges in the three trial homes

Run dwellings.py, both sun.py passes and the two home_probe.gd profiles above. Use python-fcl 0.7.0.11 with NumPy and Shapely for room_clearance.py and entrance_clearance.py. They use the exported pivot and triangles. Each of the 13 leaves is sampled at 361 angles against its house, with simultaneous pair checks at the meeting edge. This is a discrete sweep, not a continuous physics or load test. The slider retains its guide checks.

With CAFE_OUT pointing to the survey root, run room_views.py, entrance_views.py and seam_views.py in that order. Use the existing --catalog --scout --homes capture at 1600x900 for Homes/rooms.json, Homes/inward.json and Homes/Butt/detail.json into Homes/Butt/{rooms,inward,detail}. Preserve Homes/rmFinal as the baseline for seam_proof.py (ReportLab, Microsoft YaHei and pypdf). For the film use the door_film.gd command above with SHELL_VIEWS set to Homes/Butt/inward.json and append -- --entrances --seams. Repeat with Homes/Butt/rooms.json and -- --rooms --seams. Join the two JPEG sequences in that order at 30 fps. Use separate output directories and a disposable profile.

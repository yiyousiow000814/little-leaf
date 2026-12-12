# Master geometry · dimensional reference v2

The [dimension register](../../tools/geometry_qa/master_geometry.json) supplies the offline reference for the [Art Bible](ART_BIBLE.md) and [Geometry QA](../development/geometry-qa.md). Runtime painters and the catalog remain the subjects under test. Never import QA into the game. Change the register first for review, then regenerate evidence. Historical [scale studies](art-scale-contact-011.md) describe earlier builds.

| Section | Authority |
|---|---|
| direction | Owner chose grid modules, continuous cabinet tops, purposeful decor space and calibration with occupants. Every square dining tabletop must span exactly one tile in both axes, with inset legs. |
| production | Protected current dimensions from the projection, wall and opening code, furniture and character painters. Preserving these does not approve new art. |
| measurements | Current unaccessorized idle observations from artifact 16613679954, including raster uncertainty. Compare the reference source with the candidate game tree before reuse. |
| proposed | Numeric recommendations for one owner review. Excluded from production gates. |
| Unresolved | Metric scale, biological axes, hidden volumes, swept clearances, hat envelopes, device sampling and artistic approval remain open. |

## World and modules

Use ground (x,z) in tiles. Project to (39(x−z), 19.5(x+z)−h), with h in vertical art units above floor. Invert at known h by taking half the sum and difference of (v+h)/19.5 and u/39. Rotate positive quarter turns with (−z,x) before projection. Translate to the camera origin after uniform UI scale × zoom × wall detail (1 or 1.55). Furniture ground coordinates use 34/39 tile per local unit. Apply that conversion once, never to a vertical height. Cabinet source heights 1…29 map linearly to 1…20, then subtract 9. Checkout maps 0…29 to 0…26, then subtracts 3.

The starter building is 12 × 9 cells. Extend by owned cells. A wall segment spans one cell on an edge. Its physical and visible depths differ (0.16 and 0.26). Half/full heights are 58/128. The door spans one tile to 97 above level zero, retaining 1.5 for legacy widths. Windows span 0.7 from 43 to 91. The road occupies x −8.76…−3 with a one-row pavement reference. No inferred curb elevation. Reserve one clear cell for passage and two for passing as a proposal. A bunny at 72 leaves 25 vertical units under the lintel before headwear. Neither this subtraction nor a projected aisle proves path clearance.

## Character compatibility and pending decisions

Recommend retaining the current scale. Compare feet-root to highest tip, excluding hats. Bunny, fox and bear measure respectively 71.778–72.250, 59.500–59.972 and 54.778–55.250. Round to 72, 60 and 55. Total painted extents including shadow are separate. A 50.7 earless crown and 25.4 head leave 25.3 below the head, approximately 1:1. The seated proposal adds the current 5.5 upward body shift to the root heights. Check hip support separately. A taller common scale would require fresh door, seat and workstation proofs.

Neutral pose uses a floor root, paired hips → ankles → shoe contacts and torso → head and shoulders → hands. Coordinates in the register are unmirrored screen offsets. Mirror x only after pose evaluation and exchange near/far views using the actor heading. Proposed widths are 13 at shoulder joints, 19.3 across the coat and 7.4 at hip joints. Use paw centers, sole contacts, carry anchors and the cup offset for sockets. Use the handle axis and grip point together for tools. Do not substitute a sprite center.

The generic arm is currently 10.5. Review using the cooking chain 5.5 + 6.5 across actions versus keeping the compact arm for idle. The leg is currently one 9.5 link. A proposed knee divides it into 5 + 4.5. Proposed joint ranges in the register measure flexion from straight, shoulder and hip angles from down toward local forward, before mirror. No inferred knees in overlays. Reject unreachable targets for review of stance or equipment instead of scaling a limb. Anatomical 3D limits require independent references.

## Furniture standard

The catalog owns placement. Save the original anchor cell and turn. Place art at the cell center unless a measured assembly offset applies. Multi-cell bounds rotate about that saved cell. Export each dining component and its own pivot. An alpha rectangle never defines collision.

| Family | Plan and support | Contact |
|---|---|---|
| Cabinet, sink, stove, drinks, checkout | Full tile deck with matching edges. Inset bodies may differ. | Worktop 20, sink rim 21, stove deck 22, checkout 26. Use the named basin, pan grip, tray or terminal patches only. A complete deck does not imply a completely usable surface. |
| Dining | Square tops occupy all four tile corners. Cottage spans 39/34 furniture units per side with its original inset 0.9 apron and ±0.32 legs. | Keep 27 high. Square legs and chairs retain their existing positions. Oak and Retro are round. Refined has eight corners. Their shapes and the negative space of freestanding decor remain intact. |
| Chair and bench | Chair side 0.7 × 25/39 tile with four feet. The display pull of 0.37 leaves 0.63 between table and chair centers. Bench dimensions use furniture units. | Chair 18 with back 34, bench 19 with back 35. Keep the nine-unit chair-to-table gap pending seated review. |
| Shelf, divider, rug | Register gives local sizes and body heights. Use the base plane for casework and the floor plane for rugs. | No service surface. Retain independent rug overlap rules. |
| Lamp, bin, plant, future statue | Keep centered bases with negative space. Screen radii and proposed plan envelopes are distinct. | Floor support only. Bin rim 24. No implied storage or interaction from art. Statue envelope is a design option only. |

## Contact standard

| Interaction | Reference and acceptance |
|---|---|
| Standing and walking | Track the planted left/right shoe socket in ground space from strike to lift. Compare each ankle and shoe offset with the recorded heading, body shift and camera. Reject sliding during a continuous plant. Never use a shadow as floor contact. |
| Sitting | Keep the logical chair one cell away. During eating the chair travels 0.37 tile toward the table and the diner has a further 0.12 tile bias. Preserve the 18-unit cushion, hips, legs and table supports together. The inset apron underside is 19.6875. The 1.6875 vertical difference from the seat is not anatomical knee clearance. Require explicit swept thigh and knee evidence before approving new anatomy. |
| Dining and serving | The projected support ellipse of the plate, cup and vase must fit inside the top for every turn. Use the shared seat-relative layout and distinguish food contact from the plate center. The four-bite clock preserves a 10.5 arm and an 8-unit spoon. Check pickup, lift, mouth, return and late dock, including foreground reach order. |
| Work | Keep support patches on the actual tray, basin, pan and payment terminal. Compare the active hand, tool axis and target after body motion, mirroring and projection. Release custody once at the scheduled contact. Require both animation evidence and service ownership for a complete pass. |

## Native review and enforcement

In a disposable staged project with tests and an isolated saveguard profile, set the Geometry revision marker and GEOMETRY_CALIBRATION_OUTPUT to a fresh directory. Run the real-display Godot scripts in order, first `res://tests/geometry_qa/capture_fit_calibration.gd`, then `res://tests/geometry_qa/capture_master_plate.gd`. Set GEOMETRY_LAYERS=1 for separate native layer and motion captures. Use `python -m tools.geometry_qa.master_gallery DIRECTORY` to generate index.html. Both fixtures use 1360 × 880 and 36/17 pixels per art unit. The room uses zoom 2.2. The plate uses the same resulting projection with isolated subjects. Compare clean frames before enabling technical overlays. Fixture layering and frozen poses remain distinct from live service.

The normal Geometry run emits station_reference, square_dining and offline_assets. GEO02 uses the protected transforms. GEO05/06/16 verify five top-plane families at four turns against independent center, height, span and projected corner references. All catalog dining products enroll by turn. Compare observed square vertices with the independent tile diamond and the actual pick contour. Verify the matched chair and dock, plate, cup and vase supports, apron and leg positions. Unknown style classifications block the handoff. Preserve solid ground selection precedence and test the exposed tabletop corners. The register probe must dispatch through the item path to clear kitchen remapping. Missing evidence blocks export. GEO17 needs volumes beyond top planes. GEO21–23 and GEO26 still require approved anatomy, observed action limits and continuous reach tests. No proposed number or new report section changes the qualification matrix.

## Offline handoff v2

- Key by Geometry ID, variant, turn, pose, frame and layer. Products come from CafeModel placement_parts and furniture_bounds. Resolve art aliases once. Each part sequence preserves painter order including dynamic heat and payload slots. Empty sequences require a specific painter adapter. Never infer a missing mapping by name.
- Atlas layers carry every supported request, source PNG digest, page size, half-open top-left pixel region, margins left/top/right/bottom and crop-relative pivot. Normalize region edges by page size for UV. Subtract pivot and divide by four texels per art unit before camera scale. Preserve empty controls. Margins are measured alpha clearance, never permission to trim.
- For source coverage, run `python -m tools.geometry_qa.offline REPORT.json DIRECTORY` with Pillow installed offline. Pair furniture.a8 with furniture-a8.json by hash. Each record is original one-byte alpha, row major, stride equal to region width, no threshold. Keep source straight RGBA and declare any premultiplication, padding, filtering and color conversion at bake time. Verify displayed sampling at each supported zoom and device. Reconcile ordered hit and release coverage including each floor-mess state.
- Add `--scene DIRECTORY` to the offline export with NumPy installed for calibrated animation and original sampled layers. Keep scene.json and turn-N.a8 with the original PNGs. Each layer rectangle is half-open on the page. Subtract its top-left from the recorded screen anchor to get a crop pivot. Joint offsets are in art units after facing and before camera scale. Do not mirror twice. The ordered source masks and alpha contribution after foreground attenuation are separate. The latter does not choose input priority. Preserve original filtering, straight versus premultiplied representation and owner-specific release rules. Missing interaction or material evidence blocks renderer readiness.
- Animated exports additionally require versioned skin, palette, clothing, headwear and prop choices, duration and loop boundary, root-relative joints, sockets, grip axes, contact windows, support polygons and behind/seat/front/reach depth with stable equal-key order. Pair collision volumes, navigation cells and service faces with the same variant. Never derive ownership from visibility.
- Bind source revision, dimension digest, atlas producer manifest, engine, bake command and output digests. Regenerate with the existing atlas pipeline and rerun Geometry QA and canonical replay after any producer change. Foundation owns validation. Performance owns bake and consumption. This partial export stays ready=false until all missing evidence is supplied. No runtime reader or rendering change.

### Inspect an offline handoff

The full Geometry QA runtime report joins `asset_handoff` to `offline_assets` by the existing inventory ID, revision and reference digest. Use `families` for discovery and `requests` for directional aliases. For placement, index `products` and `part_commands` by the same product, turn and part position. A null sequence lacks a captured draw path. A named slot requires a live binding at that exact position. Neither permits dropping the part. A crop pivot is the location of the draw origin in the cropped page region, possibly outside the visible ink.

The ledger records evidence per field. A registered producer can still lack an isolated finished resource. Source A8 covers the original region only. For #557 packed sprites, pass the decoded RGBA pages and matching calibration to `tools.geometry_qa.handoff.check_packed` offline. Declare the batch alpha convention explicitly. For premultiplied pages, every RGB channel must be at most alpha, including unused texels. Transparent white fails this check even when the A8 bytes match. The validator verifies exact alpha spans, transparent two-texel gutters, pivots, order keys and world footprints. Terrain needs neighboring texels in its borders instead. Its shared pixels must agree across pages. Joint overlap, intended internal edges and outline ownership require artist or producer semantics and final composite comparisons. Displayed picks require the actual presentation transform, ordered owners and release evidence. Keep QA and its inputs out of the runtime.

For #557, compare decoded pages with `terrain_joins` using inner crops and world pixel offsets. Retain the page hashes and the first mismatched coordinate and channel. Sparse pages without shared texels give no join evidence. For each joint, compare `opaque_radius` on both original A8 crops at a shared point in their respective local coordinates. Convert to the same physical scale using the smallest axis scale before intersecting bounds. This proves local fill only. Check original and assembled frames throughout motion and zoom for changed silhouettes, clothing edges and internal lines.

At fixed pixel centers, use `displayed_coverage` on paired RGB8 black and white readbacks only with identical source-over composition in the blend space. Keep threshold ambiguity unresolved and reject incompatible channels. A single isolated part cannot establish foreground order. Replay press, foreground change and release on the actual displayed stack.

For moving pairs, use `spatial.moving_disk_clearance` on simultaneous linear intervals split at both actors' turns and stops. Record the source of both radii and distinguish sampled coincidences from interpolated crossings. A wall radius is a sensitivity probe only. Cell sharing alone cannot decide physical contact or prohibit complementary sink work.

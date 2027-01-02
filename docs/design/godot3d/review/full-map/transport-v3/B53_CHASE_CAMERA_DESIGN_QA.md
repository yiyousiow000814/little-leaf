# Third batch B53/B54 — camera-only clearance and leaf fade design audit

**Status: source analysis, not a production candidate.** Author map answer PR740 at `cd550a02e1cb21732cafb89e80c88a70af2dde3a`, map answer line 821 explicitly releases these car assets, explains the existing Maple canopy, and requests the same camera rule for all cars: rod shortens upon hitting wall, ground, trunk or crown, minimum 2.8 m from vehicle; foliage within 1.2 m of camera fades. Do not move a car or cut a tree. Current game preimage PR765 `865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38`. No game file modified, no rendering, no change to vehicle registrations.

## Existing exact mechanism

| File | Current Git blob | Fact |
|---|---|---|
| game/terrain/leafcar/driver.gd | 69af4ab941bde05da71d457813c1ac6b1e684dd8 | follow L119–130; existing ray mask25, hit backoff .18 m; if under 1.95 m switches to untested overhead alternative. Same query reused for wheel ground in roll; do not change it. |
| game/terrain/footpath.gd | e2eb0b3d70d6085fc444f472619bd64f0ba67ec7 | WALLS=1\|8\|16, L195–244 creates nearby body only from MeshInstance3D, explicitly skips kind3 grove packets. Walk cam near .047m. |
| game/terrain/places/main.gd | 9b1ec017d855f1dcf3a30f72d0331ea6bc95fef4 | L1309/1452: actual kind3 active town grove, 40m stands, MMI transforms and metadata kind/variant/tier/stand; these are visual and not physics bodies. |
| game/terrain/forest97/main.gd | 783570297ad028b278f8262356560b213fb898d3 | L275/387: actual forest pages, 16-float transforms in MMI; active excludes separate understory. Mesh/tier changes as the stream updates. |
| game/look/grove_town.gd | 423e8e056d4b03f8fc95858b222fdf15b214cf09 | Exact model fit accounts for billboard CUSTOM0 radius; riverside MeshInstance crowns are separate from baked trunks. |
| game/look/grove.gd | 5293cde7809ce0b18987d41289dcb47815c01499 | Leaves use six coincident positions/card CUSTOM0 offsets; no leaf collider. |
| game/look/leaf.gdshader | 4353d94182108a2567e3cef713aef65deb299575 | Color/alpha cutout; vertex computes actual camera-facing card and wind; near fade must use expanded position. |
| game/look/fronds.gdshader | 2a371dba802f8f4a289fab7e81e206a85ecfe4d0 | World-space wind/rain deformation; also used by fallen-maple cards, so identify tree-only scope. |
| game/terrain/places/kasa_boughs.gd | 7afee5746585e7c2f439301bb58bfdb22dc69e9d | One combined surface, UV/color/index; no separate foliage/wood class. |
| game/terrain/places/kasa_boughs.gdshader | a40fddc1745a1636b0b1164d7eea23a1598e01b8 | UV.x frost depth; UV.y white/snow blend. No certified leaf-only selector. |
| game/terrain/world.gd | 5f150ca46fcdc5a3bf65d1b02241b7fac01a2a2d | L136/638/643/934: actual render-eye globals, stream update, driver and walking state. |
| game/project.godot | 6582d4baf1b2ad280dd00e7b14f75ddcd440dc1b | Existing leaf_eye_base/residual and breeze globals; default Compatibility. |

First-batch V3 already changes project.godot, places/main, forest97/main, grove/coast_grove; third batch starts from the accepted first-batch versions. Combine B53/B54 driver's separate SIZES-only additions, not overwrite their registrations. No need to alter the vehicle assets, old tree/pit, terrain or walking collision masks.

## Known actual test and minimum-distance ambiguity

Prior manager actual full-world B53 car registration 5056: original car root (24557.35,28.31133,6492.05), back basis (.99995,-.010004,.000387). Exact stock chase target (24557.35,29.33133,6492.05), desired eye (24562.9997175,30.8048074,6492.05218655). Rod length 5.83870262 m; actual eye-to-car root 6.17549530 m. If 2.8 m refers to target-to-eye rod, the minimum point is (24560.05937056,30.03794875,6492.05104858), not the same as 2.8 m from car root or horizontal bumper.

Exact planned planted tree, Maple cell 984/global 7613, atlas offset 11234399, round variant0 row2: origin (24562.55,28.279,6491.9), radial scale1.48, height3.9, yaw3.544. Source map treepit feature16857 + tree16858. Candidate original near tree has 334 wood triangles,544 cards (1088 triangles), 13 calm initial center-ray card hits,5 alpha-covered hits, nearest card centre .18053 m. Original actual physics ray empty on mask25 and every layer, node has no physical children. Actual native view improved after ~2.52344m drive. The earlier isolated CPU probe used Godot4.8 and approximates recovered aim; actual day/night recordings use native 4.6.3. This is evidence of current cause, not a new-camera acceptance.

If nearest wall/ground/trunk is at a boom distance below 2.8m, a strict minimum and unobstructed motion on the same rod are mathematically incompatible. Do **not** clamp a ray hit outward through wall. Preserve stock overhead alternative only if author confirms priority and its independent clearance is validated; never assume it is clear.

## Candidate design (unimplemented, requires exact author rule)

1. A new camera-only clearance helper reads committed actual active scene objects. Use separate camera ray with the original exclusion list and mask; preserve driver's wheel ray, probe, road contact, orientation, speed, and door logic exactly. No physics bodies/layers or new objects visible to walk movement.
2. Spatially query actual loaded town kind3 stands and forest page MMIs with valid visible non-queued nodes. Keep the exact CPU-side source transforms at upload, not per-frame renderer readback. Godot 4.6.3 dummy/headless getter returned identity after setting the actual transform, so a camera-only query must consume the authoritative CPU source records and validate handoff to the rendered instance. This may require small separately reviewed hooks in town/forest loaders, after first-batch accepted versions. Cache by node generation and mesh resource/tier; invalidate on stream removal, mesh/instance transform change, renderer quality change, or world exit. First phase rejects distant spatial cells/stands using true expanded local model bounds transformed by current instance, not root-only stand extents. Never scan all scene nodes or all uploaded forest instances every frame.
3. For actual near tree model, wood triangles and leaf card geometric envelopes (CUSTOM0 XY, actual model-basis horizontal scale, nonuniform instance Y and exact existing breeze displacement envelope) must form the camera-only query. Read current visual mesh/tier; do not use unexpanded triangle positions or a single whole stand bounding box as a hit. Narrowphase against actual wood triangles/leaf bounds; clarify if authored crown volume or texture alpha is intended for clearance. Avoid per-frame mesh array extraction; build compact local acceleration once per distinct model. For real frond meshes query deformed leaf geometry conservative envelope. Inventory station/custom/cast/riverside/elder cases. Maintain separate sources, not guessed generic radius.
4. Retain original desired camera distance (5.65m back/1.53m up), target/aim, FOV59, .18 hit margin when it remains compatible; choose earliest verified obstacle along rod. Before applying any minimum/fallback, prove actual candidate-eye clearance where applicable. Log contact class, hit distance, selected length, fallback and real visible object identity in QA.
5. In shader, use intended camera-only enable and real post-deformation fragment position versus actual chase eye. Existing render_eye leaf_eye globals already provide stable world position precision; add owned drive-only enable (false by default) after accepted V3 project manifest. Active only when driving camera really used (SHUT,ROAD,ALIGHT); clear on BOARD/FOOT/CLOSE, walk disabled and world teardown; no leakage into cafe/first person/showcase previews. At >=1.2m preserve exact previous leaf alpha, color, shadow and other fragment outputs. Within 1.2m apply authored fade only to leaves. Do not force entire alpha-blended material pipeline (sorting/depth/shadow regressions); propose depth-preserving mask/dither after authored approval and native Compatibility/Forward+ verification. Distinguish shadow/reflection pass camera from actual main chase eye using existing precision route. Fade curve/floor and shadow semantics require definition.
6. Two standard leaf paths alone are insufficient for full map. Mixed Kasa bank has no leaf-only provenance; cannot fade trunk/snow by guessing UV or color thresholds. Need author definitive foliage selector/mask for combined assets. Keep those original until supplied; don't mark all vegetation passed. Separate ground grass and petals are not a third-batch target. Existing fronds material also feeds fallen maples; do not erase ground decor unintentionally.

## Required author clarifications and manager QA

- Confirm 2.8m meaning (rod target, car root, horizontal/bumper) and safe alternative/priority if an obstacle lies closer. Confirm no clipping fallback or car movement. A floor/trunk/wall cannot be violated to satisfy a number.
- Confirm intended crown envelope vs literal leaf card intersection, 0..1.2m fade outcome/curve and whether foliage shadow/reflection should remain unchanged; provide exact leaf-only mask for mixed Kasa/other combined tree mesh. Do not alter authored meshes to obtain a selector without explicit authorization.
- Actual #5056 before/after same actual car/position/day/night/wind/quality, no move; check pose/reference, 2.8m interpretation, rod hit, leaf clearance, all physical ray/drive probes and board/exit. Existing controls registrations3923/8071 plus B54 actual car, parked and drivable counterpart. Test obstacle 2.7/2.8/2.9m, wall/ground/trunk/crown and nested canopy, FOV/near plane, entering/leaving, reverse/turn, mixed Kasa, forest and station varieties, detail changes, stream unload/reload. Confirm outside driving fade exactly off and leaf at1.2m unchanged, ordinary terrain/seat/door/collision state unchanged. Native 1080p Compatibility + Forward+ with actual full scene, rain/wind, measurable main CPU/frame parity; small headless fixture cannot approve art.

**Disposition:** source author explains existing fault and permits camera-only solution, but no safe full all-vehicle camera implementation selected by this read-only analysis. Vehicle asset imports remain independent. Manager should ask precise unresolved points, prepare bounded supported camera pilot only after agreement, without altering trees, driving physics, or other regions.

## Independent isolated actual model diagnostic (completed)

Godot 4.6.3 headless, exact 30/30 source resource Git blobs match PR765 865de35. The fixture calls original Grove.fit/model and original crop generator for the exact variant0 and survey CPU transform; no live driver, camera, shader, tree or collision edits. The dummy renderer returned identity from MultiMesh.get_instance_transform after set; the query explicitly uses the original CPU transform, not a misleading readback. Existing model contains 334 wood triangles and 544 actual cards. Native float32 large-coordinate rod measures 5.839354m (eye-to-root6.176112m); earlier double formula numbers differ only ~0.65mm.

| Actual geometry test | Closest distance along original rod |
|---|---:|
| Original mask25/all-layer physical ray | empty / empty; zero CollisionObject3D children |
| Rigid wood triangles | no hit |
| Exact calm card rectangles (stock camera basis, CUSTOM0 radii/spin, 14 hits) |4.603965m|
| Nearest texture alpha >=.42 sample (5 hits, not rendered mip filtering) |4.699073m|
| Conservative calm card spheres |4.399039m|
| Conservative full source wind centre bound, .209990m extra radius |3.980264m|
| Rod translated 4m laterally, geometric negative control |all no-hit|

The shader wind center displacement is bounded by .20 * sqrt(1 + .32^2) m, from the actual breeze shader maximum magnitude and side component; this is an upper envelope, not actual time-dependent wind measurement. The rod test uses the target-to-eye segment, not the previous eye-to-aim centre ray (14 vs earlier13 hits are expected, and both have 5 nearest-alpha hits). These distinct measurements demonstrate why exact alpha and conservative crown volumes differ. No final position or fallback selected. At this particular tree the conservative closest point remains above2.8m; the unrelated tight-wall mathematical conflict still needs policy.

One-model diagnostic actual cold source mesh build 66.139ms; array extraction .725ms; prepared data 22,904 bytes; unaccelerated one-model 1,000 repeated cached queries Cloud CPU median .160ms, P95 2.276ms under concurrent load. These numbers exclude scene broadphase, model index construction and actual renderer; they do not demonstrate full map FPS. Camera helper should index once on source upload and only examine nearby candidates, and must be independently profiled.

Reproduction: isolated diagnostic script chase_geometry.gd, source_sha.txt (30/30 exact), Godot4.6.3 log chase_geometry.log. Output CHASE_CHECK true. Full GPU art and gameplay require the manager.

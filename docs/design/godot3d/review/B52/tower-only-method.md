# B52 Little Leaf Clock Tower #411 — static tower-only candidate
Design: dfb62260f52cf921674454b4353b11634c547b0e (the B52 tree is unchanged from 2c8c5f14).
Runtime base: 18e80da7f7ad2e89626c950dc22226d9aa016d55.
No production checkout edit, remote write, PR update, world render or personal computer.
This is an isolated candidate, NOT accepted or merged, and NOT full B52 completion.

## Authored scope
The source expressly permits the tower first while waiting for the matching station-front ground.
Copy all 64 original blobs from the manifest verbatim under game/leaf_clock/. This includes
21 GLBs, 7 original .res meshes, the exact source scene/script, materials, and import sidecars.
Scene ext-resource closure is 29/29. Scene placement is (9056,64.0339,7131), yaw -0.05 rad,
unit scale. No generated replacement geometry, color, exposure, or authored-file edits.
The scene is connected through the normal terrain/world stream and game sky hour. The clock
uses its supplied set_time once per minute, strike on normal hour crossings, and supplied
door open animation with the existing game entry approach/rate/hysteresis policy. Source
clock.gdshader and mai_cycle remain unchanged; no new lighting algorithm or fabricated sound.
The keeper's room intentionally has no furniture, and the source contains no clock sound.

## Exact old-tower retirement
Old leaf houses.json owner #411: houses00.bin packets [0,638,2337,2936,3510]
(Pane5 44, Roofs 100, Stone 34, Timber 34, Walls 1916), total 2128 triangles.
Skip only these five offsets before collecting render geometry, moving entries or collision.
Explicitly skip the old #411 entry and the old room owner via the existing _anchor resolver.
The shared old tower cell contains 46 detailed records, 41 unrelated records kept.
Far skyline cell 8355994, source skyline/leaf.bin blob d1c75d899ed72f6671e6957eea47d27fb596895c,
offset 10399053. Old exact tower AABB:
[9049.776367,63.720001,7124.898438] to [9062.741211,88.66243,7137.091797].
All 1318 candidate old far faces are within this envelope, 1082 exactly match the original
tower vertices and 236 are original processed facade faces within the disjoint owner envelope.
The closest unrelated packet horizontal distance is 9.9704 m.
Remove the exact four zero-based face intervals [0,1252),[4458,4502),[4608,4626),[4784,4788).
4830 -> 3512 faces; all unrelated 3512 face positions and RGBA bytes unchanged.
The runtime helper is restricted to this one Leaf skyline cell; mismatched source size/hash
raises an error and retains original bytes, which is a deployment HOLD, not a valid fallback signoff.
No index, original archive, or neighboring mesh file is rewritten.

## Ground and collision
Original tower wall/floor/stairs source concave collider: 618 triangles (local bounds
[-5.45,-.3,-5.45] to [5.45,17,5.45]); keep all 8 fixed tower shapes and both original
AnimatableBody3D door shapes. Hide the authored Square group and disable its 15 independent
collision shapes, including SquareGround, retaining old square mesh, old paving, old tables,
and old station-front street. Actual old Paving packet (earth00.bin offset6341818) at the new
door centre X9056.253 Z7125.946 is Y63.8898; original authored threshold Y64.0459
is 0.1561 m higher (left/right 0.1599/0.1598 m), below current walker STEP 0.295m.
This is raw triangle contact evidence, NOT actual route acceptance.
Old anchor y64.0 versus author y64.0339. No terrain patch.
Two wall-lamp markers on the tower face are author local (-2.06,2.55,-5.3)/(2.06,2.55,-5.3),
exact world transforms from the copied scene. Current runtime lamp index has only lamp #740
within 28m (9070.53,64.5291,7133.57); no authored new north-wall markers in the index.
All 7 markers are preserved without spawning additional lamps. The five street lamps,
15 old square objects and tables remain pending the later full square ground integration.
Two tower wall fixtures must be coordinated with the B19 owner/Clarify (no invented lamp ID,
photometry or shared-bank manipulation; night appearance is NOT accepted without this check).

## Static checks and acceptance outstanding
Godot 4.8 headless off-tree parsed new stream adapter and executed actual old far cell packet:
source_faces=4830 kept_faces=3512 removed_faces=1318
kept_vertex_sha256=a484ae6a01dce6eb989f79c2d115c19d19e1a3aeafb4b7cca39c99fe3c8deecf
kept_rgba_sha256=d3a22d58bd065bd1a8cc06b68c795d3186196cb3727459fcae01836adfdee23a
tower_adapter_loaded=true exact_keep=true
All 5 runtime candidate files are included as an exact-base patch and full file texts.
The 64 source contents are referenced by existing Git blob SHA (not re-downloaded or copied
to this cloud's disk); install from these references with correct paths. Full project import,
shader compilation, full room owner enumeration, actual collision, two doorway leaves,
all four clock faces, exact distance streaming and frame cost remain for Clarify on real game.
Confirm no old far/near shell/old rooms/old furniture attached to the tower, no neighbor loss,
no phantom square collisions, actual walking outside→inside→all 3 flights and clock room,
doors block closed and clear open, four clock faces agree with hour, midnight hour transition,
street views and night, keep lamps and all other tasks unchanged; new wall fixtures coordinate.
Do not merge a tower-only update if the source digest fails or the actual floor/route fails.
The intended final new square and its ground remain on HOLD until author releases that matching
station-front street ground; do not prematurely remove any old paving, 15 items or old tables.

# 11096: grass on the front steps and stone path (source / local worker evidence)

**HOLD, read-only diagnosis.** Review candidate `a062304840bd939d15659a8ddaf3e5218071da66`, author #740 `5531fc4f8ddd39bcd13e6a66138050bfd2286ea4`. No game files, masks, source geometry, density or design changed. No native full-world image captured in this check.

## Owner and exact coordinates

The issue predates the new grass fallback: both aafa6898 and 7505340a show grass on the stone approach in the earlier native [11096 same-camera day/night photographs](../revision7505/11096.jpg) (image blob dcc6b72fb0e652ebe099b2662656fe548de9d80c). Their later craft change restored the stone wall skirt, not this grass.

A12 explicitly includes 11096, even though this house is not an A08 replacement. Author `整平.json`: platforms 77 (front yard, center 7476.39/8454.96, height 70.27), 78 (main yard); doorstep row 9, door XZ (7474.26,8453.27), outward (.717,.697), four steps, floor 70.80, yard 70.30, first step (7474.98,8453.97); path row 44 exact XZ polyline (7479.51,8450.12) → (7479.13,8450.52) → (7475.33,8454.32) → (7474.26,8453.27). Do not classify the entire property as outside the A12 scope.

Original `terrain/places/mai_verges.gd` 91a0a6a221894c5a60f4579698bbf43a6f607755 has PORCHES[788846] = 11096, origin (7474.27697,70.80,8453.27283), outward (.716691,.697391); its **existing** mask is door-local across ±0.92 m, outward −0.04 to 1.76 m. The exact native mask vertices:
(7473.606445,8453.903320), (7474.889648,8452.584961), (7476.179688,8453.840820), (7474.896484,8455.159180).
The author stone path continues beyond this rectangle. Keep neighbor craft archives (Stone 788846, Timber 804540) and their existing author-owner material corrections; do not trim visible stone to hide grass.

## Data-only proof

Git object identities read from a062 and verified in the cached files: original `cover/pages/9_10.bin` 6f9e195dc9773b24989c7224c69705d7e809aabb, `9_11.bin` 9d6a93ef3341e1104f33474a26857e85d16856b0; MQG2 `mai_batch2_terrain.bin` 1cfa246fd39c033b6146d16bd376153613981919, MQG3 `mai_batch2_grass.bin` 89cf7be438746e7e0055afaaa23e7a501ef64855; exact old verge and latest persistent worker (a1336e7dab71691df521b3955ced5dcea2d26300). Visible source non-grass projection is the exact A12 v7 raw GLB-derived union, not a bounding rectangle; V8 changes only a distant wall-362 block, and its grass mask delta is zero. For detail see [A12_V8_SOURCE_QA.md](A12_V8_SOURCE_QA.md).

Sample each of the three author path segments at <=0.25 m spacing with both endpoints: 34 records, 32 unique points. Every point has MQG3 fallback R=0 and MQG2 paved=false. Many are inside visible A12 non-grass projection but still use old cover RGBA [1,9,0,255] or [1,10,0,255]. Example XZ (7479.13,8450.52), (7478.094,8451.556), (7477.057,8452.593). The old cover rejects only R=0, G<4 or B>=0.7; these old painted seeds are eligible. At d=2m from the original doorstep, XZ (7475.694,8454.664), the same mismatch occurs: fallback R0, old RGBA [1,9,0,255], paved false, exact source height 70.61 m, visible non-grass projection occupied. The fallback data adds only previously rejected seeds on exclusive, conservative authored grass cells; it cannot create a new root at fallback R0.

## Local actual worker proof

Godot 4.6.3 native headless, no render, nine 8m cells with origins X={7467,7475,7483}, Z={8443,8451,8459}, all three tiers. Exact original mask function (29 Maiqiu masks, including owner 788846), exact `wheat/village.json` 12bb9e2b9208dd66f7ca8b51896159d6c071c367 and candidate survey script; same old mask, DEM, water, lift/tint (MQG2 cap applied in local fixture), and original RNG. Compare prior worker b3e8f842… with current a1336e7d… using the **same source snapshot**. Optional prior null-snapshot replay is diagnostic of old root height, not stock full-world acceptance. The first fixture attempt lacked village anchors and is excluded. Corrected isolated run exit 0, errors 0.

- 27 cell/tier comparisons: 4,170 existing full 20-float records identical, zero changed or removed. Only five additional tier records in (7475,8443); no additions inside the local diagnostic box X=7472.9–7481, Z=8449–8456.5.
- Box contains 747 tier records (near501, mid178, far68). 73 records (near48/mid17/far8) fall in the real projected non-grass material; **all 73** already exist in the old worker, all complete records identical, all fallback R0, all paved=false; old RGBA [1,9,0,255] 62, [1,10,0,255] 8, [1,8,0,255] 3. All 73 also exist in the prior null-snapshot replay. Counts include nested tier records, not 73 unique visible blades in a frame.
- On the author path within 0.25m of centerline and confirmed non-grass: 22 tier records (17/4/1). In the lower approach diagnostic band door-local outward 1.76–2.5m, across ±0.70m, confirmed non-grass: 9 records (6/3/0). These are diagnostic probe widths, not an invented source mask or a proposed deletion area.

| X,Z (world m), near tier | current root Y | old paint RGBA | prior null-snapshot Y | observation |
|---|---:|---|---:|---|
| 7477.0793,8452.5686 | 70.31 | 1,9,0,255 | 70.6514 | 1.5mm from path centerline |
| 7479.0381,8450.6323 | 70.31 | 1,9,0,255 | 70.2444 | 14.4mm from path centerline |
| 7475.8838,8454.4255 | 70.61 | 1,9,0,255 | 70.6584 | outward 1.9555m, across .2945m (past old mask) |
| 7476.0147,8454.1911 | 70.58 | 1,8,0,255 | 70.6592 | outward 1.8858m, across .5538m (past old mask) |

Conclusion: this local actual worker demonstrates **pre-existing painted grass roots on authored non-grass surfaces**, not growth from the added MQG3 fallback. MQG2 source height affects already eligible roots; it can raise or lower their Y compared with null-snapshot replay. Existing porch/path exclusion is incomplete. This fixture uses exact wheat verge masks but not every other full-world mask or live collision/mesh owner, so do not infer the identity of every visible blade from the photograph, or call this a full-game rendering result.

## Clarify / author next step

In the complete world, use original 11096front camera (7478.72,72.53,8457.60) → (7474.28,72.10,8453.27), 65°, or 11096wide (7481.10,75.95,8461.50) → (7474.28,72.40,8453.27), 64°. Match old daylight and 20h, wait for grass/places settled. Log actual streamed tufts cell, LOD, root XYZ and current source/old paint/paved values at the above coordinates; ray/pick real stone triangle owner and height. Distinguish nearby intentional grass and any other source model roots. Ask Claude for the exact safe source-aware paved exclusion for this stair and entire stone path. Do not remove, lower, recolor or thin vegetation globally, do not alter porch geometry or craft archives, and do not change other properties from this evidence alone.

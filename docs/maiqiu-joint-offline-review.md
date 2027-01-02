# Maiqiu combined legacy snapshot (review-only)

Source: PR 740 commit 7c39c1fe, exact original author `旧件处理.json` Git blob 71b92362fd72d4a12da8e96355e7215f93bbeaa0; author subsequently updated A12/A18 source at 196121125293ff33d34da43c32ca07806bbf3b84 without changing this legacy JSON. Original prior geometry rule base aafa68981f3477ea0dcb31714bd932a5a1669150; tested stock loader/dependencies at 7505340. The review remains unmerged, with source author scope only. No cloud gameplay/FPS or visual acceptance is claimed.

## Independent rebuild

Stage the exact candidate scripts and manifests into an isolated full review checkout. Keep the original raw source archives and exact stock dependencies; the native baker checks all 42 Git blobs. The author helper/data and parking adapter are required. Do not substitute stock lamp/corridor/road data. The old prior pavement bank is retrieved byte-for-byte from aafa by the wrapper, then only its temporary checkout copy is removed. This avoids Windows PowerShell binary redirection corruption.

Run from the isolated repository root, using the exact Godot 4.6.3 official executable:
```powershell
python tools/country/mai_joint_rebuild.py --godot C:\path\to\Godot_v4.6.3-stable_win64.exe --out C:\path\to\new-mai-joint-bake
```

The output directory must not already exist. The script checks engine version, the prior binary SHA, every native bake stage, the final bank/manifest digests, and all 28 ordered original-ID streams. Keep its log and `bake-report.json`; the compressed `qa-ordinals` sidecars are evidence only, never game data. The complete native bake was independently repeated; bank and manifest were byte-identical. A mismatch is HOLD, not a reason to change an expected count or hash.

Verified output:
- `mai_joint_snapshot.bin`: 10,848,445 bytes, Git 347dac9b25ee943c6baf05d0838147fa75fcee7c, SHA256 86f5d13aa1215959f3b02aeb5e199185c2771eedb7574e94dd6125fc39b90d6a.
- `mai_joint_snapshot.json`: Git 43be7224990c29c405d29ba138e5af1afebbed12, SHA256 faf103d31b0384781c247c55fedb91de0dfd1dcfd824f515c98d84acd06ec477.
- When the bank and manifest match, copy those two files into the isolated checkout's `game/terrain/places/` directory. Run the native reader guard:
```powershell
& C:\path\to\Godot_v4.6.3-stable_win64.exe --headless --path game --script res://terrain/places/mai_joint_verify.gd
```
Expected 123 checks, 0 failures. Missing or corrupt bank preflight fails closed; independently tested 6/6 each. Do not use `-- reject` on an installed valid bank; that test is for an isolated missing/corrupt copy.

The scoped atlas check can also run against the exact complete source index/atlas:
```powershell
& C:\path\to\Godot_v4.6.3-stable_win64.exe --headless --path game --script res://terrain/places/mai_joint_atlas_verify.gd
```
Native reference: 11,213 non-grove cells, 152,419 raw rows, 11 exact unique owners, 16 checks / zero failures, one-time complete scan 79.7 ms on the cloud fixture. The runtime guard checks original source name and length, offset, raw face count, material zero, Wheat region, kind 1/2 and exact logical cell AABB. It rejects missing, duplicate, wrong-source, wrong-material, wrong-kind, wrong-count, wrong-bounds or unexpected far records. Unrelated atlas row edits and global byte-offset renumbering are allowed; there is no whole-atlas hash lock. The 11 owner descriptors are frozen in `mai_joint_atlas.gd`. The actual reference index Git fb696b64089f67775376bf05f023b2dc454cf8ce and atlas Git 0dcbf277b8a495171c4abd67e783b52ec0ce8328 are audit evidence, not runtime global locks.

## Source lineage and counts

Original 11 records, 1,149,529 raw faces, exact author 466,888 delete, 267,827 move, 87,096 affine slant (75,283 move+slant overlap). Original prior cuts are carried in ordered raw IDs rather than recovered from coordinates. Final authored outputs have XYZ/normal/RGBA, and all three original lane panels retain UV and UV2. Render and collision share the same streamed output; no second collider fit. Earlier generated clipped descendants of an explicitly deleted source owner are removed separately; their counts are not counted as author raw faces.

| Offset | Final main faces | Final lane faces |
| ---: | ---: | ---: |
|11943514|341901|0|
|21237359|165573|0|
|4657422|22500|0|
|5008170|8956|579|
|5577270|2000|0|
|5676131|2010|0|
|5714268|758|0|
|5735881|13993|986|
|6514775|21720|1824|
|7010570|6264|0|
|7228955|2145|0|

Total input after original preprocessing: 959530 descendants; final 591209 descendants, including lanes. Original author DELETE partition: 368294 unique current raw IDs + 98594 unique previously absent raw IDs = 466888. Live deletions 368321 include 27 extra split descendants. Original author MOVE partition: 249863 ordinary unique raw IDs + 17524 dynamic parking raw IDs + 440 original bale raw IDs = 267827. Live move count 255155 includes the 5292 derived detailed bale faces; all 87096 slants preserved. Independent raw ID replay verified the actual 28 sidecars and all decoded bank channels (140 checks, 0 failures). No author DELETE raw ID survives. Shrubs prior stage 432808 -> stock first selector 393639; 36414 selected author DELETE, 2755 author MOVE kept in a sidecar, never generated into Grove cards. Stock back selector 1058 all DELETE; 151 moved sidecar rows also geometrically fit its predicate but were absent from its stock input, so all 2755 original author MOVE rows are preserved. Final preauthor 386333 -> 341901; 155190 raw move, 67153 slant. No `mai_verges.hedge` or Grove card generation in the active snapshot branch. Original stock fallback is untouched when no valid snapshot is installed.

Props: 5292 generated detailed bale faces inherit the one original 440-face bale owner's uniform -0.091 m author move. This is not an additional author raw movement count. Ten separately owned dynamic parked-car groups contain the other 17524 absent original MOVE raw IDs; handling of those owner rows is in the parking adapter. Crossing Paint: stock 978 -> 758 (216 generated unchanged replacement faces), author moves 289 original rows. Fences: 742 author DELETE passage parents create 640 clipped descendants, 48 removed by old stock stage and 592 later discarded; Shrubs 65 deleted passage parents create 30 clipped descendants, all discarded. In all cases original and generated counts are reported separately. Normals/color/UV stay byte-for-byte from the existing stock/fragment stream; only specified author vertex positions change.

## Runtime / review gates

The exact manifest SHA is compiled into `game/terrain/places/main.gd`. Its 11-page bank is active only with the immutable complete batch preflight and actual pair readiness. If any source/dependency/bank is missing or changed, no authored batch is installed. The excluded old pavement bank still owns the non-authored Border packet; no guessed cuts. Covered pages bypass earlier temporary hedge/fixture/paving patches to avoid double removal. The original A08 craft path is unchanged: source verification, craft then exact A08 trim. Dynamic parking reads the same published pair readiness in the same streaming update. Keep complete source dependency ownership with the manager; if another project changes pinned stock inputs, reconcile the scope then regenerate and independently test, not relax the manifest.

This is a numerical/static/native decoder review. Clarify still needs full game visual, movement, collision, gate and stream lifecycle acceptance before any production merge.

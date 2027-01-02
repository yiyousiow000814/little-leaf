# B58 v2 review handoff: exactly two more verified live homes

Author 740 dea8540652df2087f292bc88908c946d0c3af343; TV v2 commit 4b5cb0c399260131ca9cc1d0206e7019d3ce804a. Game 765 5b57260e5a2a849efb34984c481521310407a0f5. Original nine accepted TVs and seven chair turns are already installed: all ten v1 hashes match production before this candidate. No changes pushed, no PR edit, no live game changes.

## Actual source scope, not wholesale campaign

Read 398 exact author renovation JSON files and the before blobs of all 209 changed files. 19,994 household records, 80,815 room records, 6,876 TV entries: 5,655 seven-state modern designs + 1,221 original flat sets without the new screen field. 3,110 chair instructions, net +848. The author reports 5,236 initially new and 1,640 old flat TVs; 419 of those old flat sets became modern (1,640−419=1,221). Between source 7e7809e4 and current source the exact 209 tables changed only in 4b5cb0c3. Raw comparisons: 1,048 different household rows, 1,020 different region+building IDs; 436 TV rooms, 669 chair-turn rooms, 144 other decor rooms, overlaps among these groups; no room identity/house-level changes. The reported 925 is a different/unverified count basis, **not** a claim that 925 homes were integrated. Every v2 TV shape, atlas and shared catalog hash is unchanged; author v2 table coordinates are the new source of truth. Author's checker divides the TV/cabinet into two smaller boxes, while actual park.gd uses the entire authored box as a physical collider. An author geometry pass does not establish game collision pass.

Only four active renovation libraries are implemented. Actual current stream registration cross-check: park 20/20, mai 9/9, qiaotou 10/10, luoyu 8/8 — 47/47 indexed in exact game/town/interior_data and terrain/rooms/areas.bin, no missing records; 15 TV-bearing plans. The nine previously approved are unchanged. Only 3 of 47 authored records changed in v2, of which the two below are unambiguous and physically safe in isolated diagnostic checks. The third is a station-portal hold. Other homes are not installed B58 renovation plans; do not enable all 6,876. 11051's author record unchanged, not a candidate bank plan; game selects exclude its old interior explicitly. A18 untouched.

## Two candidate houses (both TVs state 0, off)

- 17604 Park Road, world anchor (8629.64, 53.60, 7184.67), second-floor bedroom. Replace row 12 old rounded cabinet TV with author modern cabinet at (u,v,z)=(.105,5.06,0), angle0, state0. Move row28 slippers from (-.17,5.13,0) to (-2.665,4.14,0) angle90 exactly as v2. Checked 97 existing collision references: no new collision overlap, zero room-outside area; direct TV vs slippers boxes 0m³, genuine geometry intersections 0 pairs (v1 had 72 pairs). Physical room floor 3.2m.
- 11737 Qiaotou, anchor (7682.36,84.58,4896.68), first-floor living/kitchen. Row3 old wooden TV replaced with author modern cabinet (-1.87,4.005,0), angle -90, state0. Row24 slippers (-1.79,4.66,0) -> (-1.79,2.96,0), angle -90 unchanged. Other slippers are byte/row identical. Checked 248 existing collision references: no new overlap, zero room-outside area; TV vs slippers box 0m³ and 0 actual triangle pairs (v1 had 48 pairs). Existing wall returns and author-approved geometry preserved.

All previous overlapping old TV visual/collision rows retired from these plans; dormant unused model bytes retained, not live geometry. Existing modern screen state0 models already packed, no new mesh or variant required.

## Holds unchanged

- 11091: prior exact TV collision box overlaps retained seed cabinet by 6.271mm (0.0026442m³), while physical triangle pair test was 0. Latest author row unchanged; actual game single broad box differs from author's split-box test. Request author explicit pose/collision rule, no guessing.
- 17449: old original flat TV now explicitly author modern cabinet at (2.38,3.379,0), angle -90, screen5. This is an actual station portal (world anchor 8960.68,61.557,7117.23); station_rooms.gd PORTALS contains it, park.payload deliberately returns empty for these shop portals and uses the current independent shop room payload. A02/B60 redesign and station shell/room integration still own this area; preserve original until confirmed against completed actual rooms. No latent v2 row installed.
- 17451 and 17654: same station portal/A02/B60 dependencies, latest author rows unchanged, preserve original TVs. No furniture or room redesign.
- 11051: absolute hold, unchanged by author v2 and by our candidate. No A18 activation.

## Exact files, all other bytes locked

| Target | Current preimage Git blob | Candidate Git blob |
| --- | --- | --- |
| game/terrain/rooms/decor/park.bin | 19eee5bd928d5d39dd004ac4e50016ac2c8f5875 | 411fc77e9277d198a950b409fb0301f2ae63b455 |
| game/terrain/rooms/decor/qiaotou.bin | ea7b0cc2f823149b723ab11de19fb244195cc67b | 0a77e2a32ed1978148e223cc4528982e69f23ad8 |

Only four item rows in two plans differ. All other 45 plans, model dictionaries, wall/craft/furniture/room payload references, exact raw compressed bytes (2,584,422 and 2,115,596 bytes), all seven previous chair poses, other decor, shaders, lights, doors, furnishings, ground, geometry unchanged. Exact data bank sizes 2,750,382 -> 2,750,388 and 2,230,797 -> 2,230,810. See lock.json for full old/new SHA, raw SHA256 and all current locks. No code file for production.

## Portable isolated build and QA

Use Python 3 and Git from a new isolated directory, both pinned commits available. The converter only reserializes two existing JSON headers; it never recompresses model data or rewrites your repository. Exact 2/2 output hashes reconstructed from pinned Git refs in the cloud. PowerShell example:
    $repo = "D:\Path\To\little-leaf"
    $out = "$env:TEMP\B58v2-candidate"
    $qa = "$env:TEMP\B58v2-QA"
    git -C $repo fetch origin codex/godot-3d-world claude/project-thread-apkqn2
    python .\rebuild.py --repo $repo --out $out
    python .\prepare_qa.py --repo $repo --candidate $out --out $qa --regression
    godot --headless --path "$qa\game" -s res://v2_check.gd
    godot --headless --path "$qa\game" -s res://tv_check.gd
    godot --headless --path "$qa\game" -s res://chair_pose_check.gd

Use actual Godot path. If exact inputs differ or refs unavailable, fail closed, do not copy; ask manager for the exact backup. If only performing new v2 QA omit --regression and run v2_check.gd alone. QA uses verified original park.gd mesh/material/pose/collision methods extracted as previous v1, diagnostic captured pose instead of dummy-renderer MultiMesh readback, a visibility stub, and actual Godot physics query. Regeneration of QA directory and v2 checks were independently repeated.

Godot 4.8 headless new QA **10/10** (each exact author row, single screen, one TV body, one slipper body, render/physics poses and actual isolated layer-16 physics hit each). Existing QA on the candidate + unchanged old banks **80/80**, plus **6/6** original chair capsule queries (replacement chair included in 80). This is real data/physics headless evidence, **not** complete native game walking, day/night, real GPU/FPS or visual acceptance.

Clarify: load the 2 exact file hashes in isolated full game review; look at the two correct houses and floor; verify old TV removed, slippers moved to exact new position (not duplicates), one screen (off), no new furniture obstruction (walk and approach all reachable furniture), no wall/floor collision, both near/far stream-outs/ins, and previous nine houses unaffected. Do not merge beyond two file hashes without approval. No A18 or B60 work implied.

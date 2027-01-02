# B58 — original modern television data, nine-house review candidate

Design #740 93a794301511ca44cfb05b8c38ff406515c43f35 (B58 source unchanged from b40cc1b3 and original delivery db6c1695). Runtime #765 5c88dc0318bca07d7f251a8e5ac41f22e8becab5 (all 10 original target file hashes and relevant 49 reviewed source paths unchanged from dc36c7c0). No game checkout modifications or PR changes were made.

## Scope

The actual four existing renovation banks contain 47 finished room records, not all homes on the map. 15 have TV rows: 14 old wooden/rounded sets, one existing flat screen. Only 9 old sets are safe candidates now. Five others retain their existing TV until author/manager resolution; the original flat-screen 17449 has no new picture-state field or seven-screen model, so remains unchanged. Do not activate A18, change 11051 or unsubmitted interiors, or place additional objects.

| Bank | Candidates (room, screen state) |
|---|---|
| Park Road | 456 living room, 0; 17607 second-floor living room, 0 |
| Maiqiu | 11093 living room, 5; 11096 living room, 2; 11098 living/kitchen, 1 |
| Qiaotou | 11735 living/kitchen, 4; 11738 main room, 1; 11744 main room, 3 |
| Luoyu | 12311 main room, 2 |

Seven exact chair rotations: 456 three (including original prescribed replacement leather chair, which is replaced first, then turned); 11093 one; 11735, 11738, 11744 one each. Original furniture geometry, existing replacement leaves, world/room placement, lights, walls, other decor, ground, doors and shaders remain unchanged.

## Holds

- 17604: newly authored TV cabinet at (u,v,z)=(0.105,5.06,0), floor 3.2m, conflicts with retained slippers at (-0.17,5.13,0). Exact new/old packed visual triangle crossing checks find 72 pairs. Collision boxes overlap by 0.00990174 m3. Do not move slippers or TV independently.
- 11737: new cabinet (-1.87,4.005,0), retained slippers (-1.79,4.66,0), 48 crossing triangle pairs, 0.00485184 m3 collision-box overlap. Keep both originals for now.
- 11091: new cabinet (3.23,1.336,0), existing seed cupboard: collision AABBs overlap by 6.271 mm along one axis, about 0.0026442 m3; triangle crossing test found zero pairs, so do not claim visual penetration. Ask author to approve the exact collision/position resolution; leave existing TV.
- 17451 and 17654: A02 station street remains under redesign. Keep current rooms and TVs pending author delivery. 17449 original flat screen also kept.
- All other homes beyond the 47 installed renovation plans remain pending source-room dependency; no blanket rollout.

## Rebuild on Clarify's Windows machine

The script does not switch branches, write the repository, push, or edit the PR. Use a new empty folder outside the repository. It reads only 17 exact author and 10 exact runtime Git file objects, checks their Git SHA-1, and runs a deterministic data conversion. Original compressed packets of retained models, walls, crafts, quills, room payloads and unaffected furniture layouts are copied byte-for-byte. New TV authored geometry, materials, textures, atlas UVs and normalized u16 RGBA colors are preserved. Seven isolated state variants share the same body/atlas packet references; each room references precisely one selected variant. No old removed TV is active in the nine revised rooms. Old TV model keys with no remaining active rows are removed and unreachable data compacted.

Requirements: Python 3 with NumPy, Git and both specified commits locally available. Reviewed environment Python 3.12.16, NumPy 2.3.5, zlib 1.4, Godot 4.8. If Windows zlib produces different compressed bytes, the rebuild fails closed: do not install those files; use the exact backup candidate archive supplied separately.

PowerShell example, from the extracted review scripts folder:

    $repo = "D:\Path\To\little-leaf"
    $out = "$env:TEMP\B58-candidate-9homes"
    $qa = "$env:TEMP\B58-QA-9homes"
    git -C $repo fetch origin codex/godot-3d-world claude/project-thread-apkqn2
    python .\rebuild_from_git.py --repo $repo --out $out
    python .\prepare_qa.py --repo $repo --candidate $out --out $qa
    godot --headless --path "$qa\game" -s res://tv_check.gd
    godot --headless --path "$qa\game" -s res://chair_pose_check.gd

Use your actual Godot executable path if not on PATH. Both pinned commits must be available; if the above fetch does not contain them, use exact refs given in input-lock.json. Use new temp directory names if they already contain files. The exact rebuild ends with "REBUILD VERIFIED: 10/10 exact candidate Git blob IDs; 9 TVs, 7 chair turns." The 10 target files and all old/new Git SHA-1 are in expected-manifest.json. Before integration verify current base target blob IDs still equal the original manifest, and copy only those ten verified files into a separate review worktree. No merging or production approval is implied.

## Headless results

Portable reconstruction from exact latest Git refs passed 10/10 hashes. Portable QA performed with headless Godot, using the exact current park.gd mesh/material/collision methods extracted verbatim except one diagnostic pose capture before MultiMesh upload, and a test-only Quality visibility stub. 80/80 checks passed: eight library/model combinations × seven modes, six distinct atlas UV sets per combination, exactly one screen mesh per candidate, matching selected render submission and floor collision transform, wall TV has no added collision, replacement chair render/physical pose matches, six original furniture packed rows match exact author directions.

Second headless check used original verified model bank packets with the existing upholstery routine and exact footpath furniture-box branch: all six unreplaced rotated chairs had one matching layer-16 physics body by actual capsule query (6/6). Together with the single replacement chair pose check, all seven authored turns were checked. Godot headless dummy renderer does not prove visual output, lighting, anti-aliasing or full gameplay. No FPS claim. Original atlas/meshes, hash checks and test logs are provided, not screenshots.

## Clarify full-game review

Test the nine revised rooms on the full game at native 1080p and the normal settings. Before/after same viewpoint; inspect the correct actual TV screen choice, no z-fighting, closed/off screen, material/wood color, no duplicate old TV, wall-mounted sets attach correctly, all six source screen atlas choices, door and furniture routes. Verify actual camera crosses LOD entry/exit with repeated stream-out/in and no duplicates. Sit/approach or walk around all seven chairs, confirm collisions turned with the model; verify furniture other than selected rows unchanged. Check day/night and existing light behavior; leave five held rooms unchanged. Only the Manager/User-authorized review may integrate the 10 known hashes.

No new runtime script, shader, original chair model, house/door, or global rule in candidate.

# B53/B54 exact author V3 runtime-only checkpoint

Review branch: helper/review-b53-b54-runtime-v3-20270102
Commit: ba683bea2789e6079a43dc4f3279e0aa9455a688
Parent: 865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38
Root tree: 985ab6ba464bfbd541be122b41639f644cc37eaf
Game tree: 029de6133046b26b3bc35249c1bafa34146a8720
Author PR740: cd550a02e1cb21732cafb89e80c88a70af2dde3a (same Maple and Crane trees as a5d92446).
Maple source tree bfdb884a90667aaf1d8bfac1b3611c8b04d92507; Crane c0f068f43676ae109a6ff30d3e4659ad7596502d.
Runtime trees: feng 84c8dac389fcb6a1fbc9c3eabf58413b32b3e127; he 418a5251e73d40a0f5c7aba17fad1ea1df6c7250.
All 20 author runtime files independently downloaded and checked against Git blob SHA; all 12 supporting local fixture dependencies were individually SHA-verified against PR765. Six source GLB index-accessor record counts (near/middle/far) are Maple 267125/39982/9694 and Crane 285983/39999/9699. Crane far length 4.60030 m vs middle 4.574405 m (+25.895 mm), explicitly approved by author.
Existing five kits and legacy fleet catalog and both legacy mesh banks remain byte-identical. Camera behavior is unchanged.
Native Godot 4.6.3 editor headless import was killed with exit 137 before import completion during shared-cloud resource pressure. A limited two-CPU serial-import attempt also exited 137. All engine work stopped. The attached QA script has NOT executed; native import, doors, seats, actual driver, camera and full-world performance remain HOLD pending manager's native rerun. No game branch or PR765 mutation.

## Exact 23 paths

- `game/terrain/leafcar/feng/装车.gd` — `ec35bb4078c8ef41a2506748966881f6360721e9`
- `game/terrain/leafcar/feng/车.json` — `5ed874361050fbdb51907940921ec31bc690e9dc`
- `game/terrain/leafcar/feng/车_中.glb` — `6a8449bc9de35df009048d0f722bf8d62cd9cb50`
- `game/terrain/leafcar/feng/车_近.glb` — `1c279157c81441d80282d17dade993731551d709`
- `game/terrain/leafcar/feng/车_远.glb` — `7c646bb81d6d388497645ca076590931d2314493`
- `game/terrain/leafcar/feng/材质/影子.gdshader` — `e64a88a623b2111f2c1a8e44082522fdb228fd9c`
- `game/terrain/leafcar/feng/材质/玻璃.gdshader` — `10430b690860138e9f6d35b81d4132872e764f2f`
- `game/terrain/leafcar/feng/材质/线.gdshader` — `0574dcb9ed0eef3c5519a110ea87c3987099e949`
- `game/terrain/leafcar/feng/材质/车身.gdshader` — `a1d32eb2f7ef9b4cac2ed4960baef450aa8f2ca4`
- `game/terrain/leafcar/feng/材质/颜色.gdshaderinc` — `baa99aa56cdfdc5abed4ab1259e5180deaa48091`
- `game/terrain/leafcar/he/装车.gd` — `589b6c326612370426980cd07c4ee64205e7aac1`
- `game/terrain/leafcar/he/车.json` — `43625e96dd6a89ebdb29eb38dee1d5ebd815adb3`
- `game/terrain/leafcar/he/车_中.glb` — `069258b40c94c5c9cfc603d4a9e965f7928afdf2`
- `game/terrain/leafcar/he/车_近.glb` — `8e3e41aa55942ba399c0325cba4d5e356ca5f05c`
- `game/terrain/leafcar/he/车_远.glb` — `d26532586ea58cce25ee061e8238d0c2e0543fb5`
- `game/terrain/leafcar/he/材质/影子.gdshader` — `e64a88a623b2111f2c1a8e44082522fdb228fd9c`
- `game/terrain/leafcar/he/材质/玻璃.gdshader` — `10430b690860138e9f6d35b81d4132872e764f2f`
- `game/terrain/leafcar/he/材质/线.gdshader` — `0574dcb9ed0eef3c5519a110ea87c3987099e949`
- `game/terrain/leafcar/he/材质/车身.gdshader` — `a1d32eb2f7ef9b4cac2ed4960baef450aa8f2ca4`
- `game/terrain/leafcar/he/材质/颜色.gdshaderinc` — `baa99aa56cdfdc5abed4ab1259e5180deaa48091`
- `game/terrain/leafcar/leaf_six.gd` — `6758a58c918616d47762e1ea4acf632d55ca8fb8`
- `game/terrain/fleet/road.gd` — `73c1391e2ae933b4240fffec53412491f514e25e`
- `game/terrain/leafcar/driver.gd` — `76065e34e9d38665696558b88e3c2f118c249c22`

## Existing untouched kit subtrees
- v2: 1e5eb482dee665648d23f485e72a2ea6877c6392
- yuan: 3e13725bb5c043c4c83d1d744ae6dfcd1c814ed5
- xing: ddbce0fe1ad393a204fb5b3e4c89cd9b165d6216
- dun: ae29453710b59b46a2750cd569431de55fc9635e
- jiu: c1a6e5d70178255f16ac5b9378a0a2ed430d801e

## Legacy untouched sources
- fleet/catalog.json: 034d87d717ae3fcaa761cd050234a663105f1d1c
- fleet/car_feng.bin: 4a51d9334916f572b8ce246e80120a856e271cd4
- fleet/car_he.bin: 70c11cab14d8752040a260857dcc169df4df81d5

Native procedure: clean isolated checkout of exact review commit, Godot 4.6.3 --headless --editor --path game --import; verify actual import success and zero missing resources. Run the unexecuted fixture with --headless --path game --script <fixture path>. Any script error or source mismatch is a blocker; report actual logs, then independently test full world and combined camera revision.

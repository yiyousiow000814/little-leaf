# Fourth batch: exact-source controlled furniture pilot (review only)

**HOLD: do not merge this pilot into the game.** It establishes a source-backed, opt-in loader path on eleven actual models, not a completed fourth-batch pickup. No production branch, world placement, light policy, distance switch or source artwork changed.

- Author lock: `cd550a02e1cb21732cafb89e80c88a70af2dde3a` (#740).
- Game lock: `865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38` (#765).
- Exact complete inventory: `fourth-exact-model-inventory.json` (Git `328c90f252fd857f398a03c976e85f8169dd053b`).
- This is a diagnostic accessory to the author fourth-batch joint review. B57/B64/B65 require a combined integration; do not merge a sample independently.

## Source coverage and the verified blocker

The exact author furniture tree has 7,736 near and 924 far GLBs. Relative to the pre-soft source, 982 unique near keys change and 6,754 remain unchanged. B57 names 141 sofa/seat models, B63 59 near model updates, B64 410 new soft bed/pad models, and B65 374 lamp keys (370 furniture keys and four wall/floor keys); these lists overlap. 971 changed main catalogue keys and 40 elder keys overlap by 29, so all 982 have a catalogue owner. Catalogue existence is not proof that an interior is live. Full runtime far key counts and exact old/new source/bank rows are in the inventory. Author far files do not themselves define a distance policy.

The original packed main palette contains 9,682 material IDs and 3,534 textures; elder 373 IDs and 50 textures. Their texture layers are all 128x128. The latest author source includes actual 128x128, 256x256, 512x512, 4x64, 4x96, 80x16 and 240x16 images. An actual Godot 4.6.3 Texture2DArray using two of the source images (128x128 and 256x256) rejected them with status 31, "All images must share the same dimensions". This is not merely an unmeasured performance preference. Resizing the textures globally, rebuilding all numerical material IDs, or ignoring author sampler/texture transforms would violate source fidelity and could invalidate existing procedural material/ID paths.

## Isolated exact implementation

The author-supplied common texture extraction script is used unchanged, prior to model packing. Five embedded sample image references become four new unique images; 29 original external images become 33 shared images. The independently checked source GLBs retain all 334 nonimage buffer views (1,086,890 bytes), all accessor/mesh/node/material/texture/sampler JSON metadata except the authorized buffer-view remap, and all 56 original image-reference bytes. The larger author tree contains 4,111 distinct external images; the author's 4,276-to-458 discussion counts extraction/deduplication, not all external images.

The controlled approach groups by exact width, height and sampling policy, then opaque/translucent surface. The old palette and texture records retain their exact prefixes/IDs; selected source texture slots alone map to their group-local texture-array indices. No old geometry packet is rewritten. Main appends 30 material IDs and 21 texture IDs, elder six and four. The tested sample sidecar consists of `meshes4.bin` (466,764 bytes), `elder-furnish.tail.bin` (99,209 bytes), exact group PBR arrays and exact image files. All 46 sidecar file SHA-256 values are frozen in `controlled/pilot-lock.json`; an independent rebuild reproduced every byte and manifest Git `136f3b5ee90893c4445a346b5a872b7da3450f7d`.

The explicit clamp/linear/no-mipmap fireplace sample is separated from the original repeat/mip policy. Existing fully unmodified stock sampling is retained on old assets. Default glTF repeated texture sampling is resolved to the existing runtime policy; exact author repeat/trilinear and clamp/linear metadata are retained in the source lock. The texture-backed emission path flags only exact verified same-base/emissive-texture material rows. The source sRGB/linear multiplication is retained before the base-factor adjustment; old flag-zero shader behavior remains unchanged, not a global lighting rewrite. Actual wall/floor lamp photometry is still an author/manager decision, and no rendered brightness comparison is asserted.

The additive patch and helper are disabled by default. The fixture calls their enable method explicitly. A complete immutable lock plus stock catalog/palette SHA preflight is required before accepting the whole sample. Missing, invalid or corrupt resources preserve the exact stock path. The normal stock model path remains unchanged for untouched and special keys, including station/low/workshop/extension/clear-part variants. Explicit far sampling is diagnostic only; there is no automatic far selection. The pilot eagerly constructs a small independent resource bank and is not a proposed whole-world eager loading or final regional cache system.

## Exact native and independent evidence

| Check | Result |
|---|---|
| Actual source geometry/UV/material signatures | 11 models; 29,363 vertices; 35,701 triangles; 88 used material signatures; 90 source primitives to 26 grouped surfaces |
| Near/far source bounds | Five pairs; max bound difference 7.84 mm |
| Actual headless Godot 4.6.3 grouped resource construction | 444/444 checks, nine bank/group texture arrays status 0, 18 valid dummy-headless RIDs |
| Actual controlled stock loader diagnostic runs | 120/120 (three clean independent 40-check runs), plus independently restaged portable run 40/40 |
| Old path parity | Stock geometry arrays, shader and palette signatures match when disabled, missing lock, corrupted lock/resource and enabled-but-untouched |
| Startup CPU only, shared cloud | Main preflight median 524.912 ms; elder median 84.958 ms; cached sample lookup median 2.011 microseconds (three warm/order-sensitive runs; not a speedup claim) |
| Actual GPU, played interiors, native iGPU FPS, physical lights | **Not tested** |

The exact controlled diagnostic uses 93 source dependencies, 87 byte-identical to the current game ref. Six unrelated compatibility files used in the earlier isolated scene are frozen under `controlled/fixture-only/` and labelled in `runtime-native-fixture-lock.json`: grove, coast-grove, station-light and snowgate shader, plus two fixture-only colour includes. These are **not** production dependencies to install. The stock furnishing/elder loader, shaders, palette, catalogue, quality resources and mesh banks used by the assertions are exact current preimages; this is not the complete current-game parse/load claim. See `controlled/controlled-loader-clean*.log`, `controlled/portable-native-rebuild.log`, and `candidate/grouped-native.log`.

## B63 audio assets: separate exact model-only recipe

Seven speaker GLBs and the author's exact shared texture bytes supply 13 append-only model records across four already loaded decor banks: park 3, mai 1, qiaotou 5, luoyu 4. The old geometry/model/texture bytes and all original 47 plans remain unchanged. Native current shape/material methods passed 352/352, 34 mesh parts, 9,422 triangles and 42 texture bindings. All 4 output blobs were independently reproduced.

| Bank | Model-only Git blob |
|---|---|
| park | d964c69a87b8c8c92dee2fab9fe4fa9882adc7a3 |
| mai | 0b13279d2c809f90f2ff848ccfc491d3123b802b |
| qiaotou | f2c6c27e2f2218c11e12112d426c7fcad45e9338 |
| luoyu | 800972b1d0158ddd3eda5d7b6601aacaef467bfb |

The separate placement worker's combined18 review-only branch `helper/review-fourth-decor-b58-b63-865de35` at `f17444a113a772a582cdfab5514aaf6add7e75d3` adds only the independently supported 14 audio and four B58 rows. The audio recipe here does **not** include the placement overlay. Existing 47 plan scope, portal exclusions, Mai A18 owners and unresolved tabletop/support issues remain held. Do not take catalogue entries or author decorative counts as proof of installed households.

## Reproduce in a separate scratch directory

Use Python 3.12 with NumPy and Pillow, Git and the Godot 4.6.3 executable. The original exact commit objects and a current game data checkout are needed; no full new copy of the game banks is required. The instructions below assume the review kit is extracted into a scratch folder and commands run there. Path names inside the exact locks/scripts include original author object names.

```sh
python portable_grouped_rebuild.py --repo <existing-repository> --base <existing-game-root> --out <new-sample-output>
godot --headless --path <new-sample-output>/qa --script res://check.gd
godot --headless --path <new-sample-output>/qa --script res://mixed_failure.gd
python prepare_controlled_fixture.py --repo <existing-repository> --base <existing-game-root> --data <new-sample-output> --out <new-diagnostic-fixture> --godot <Godot-4.6.3-executable> --runs 3
python audio/portable_audio_model_only.py --repo <existing-repository> --out <new-audio-output>
```

The mixed array test intentionally reports status 31 (the stock approach fails with mixed dimensions). The grouped test must pass 444 checks. The controlled fixture must pass 40 checks per run without native errors. The controlled fixture uses read-only same-volume hardlinks or readable symlinks for existing stock mesh banks; it will not silently make a large copy, mutating hardlinked inputs or overwrite a game checkout. The six tiny historical compatibility dependencies are included solely to reproduce the exact previously measured fixture. The audio builder independently verifies model-only bank hashes and copies only its four small source banks. Both rebuilders create new directories. Do not run a patch or enable the helper in a normal game.

The archive deliberately excludes multi-megabyte generated data, because the exact sample source lock, pinned original source, scripts and 46 output hashes make it deterministically regenerable. The independent portable byte-for-byte rebuild log is included. If exact object provenance or an expected output hash does not match, stop rather than silently normalizing or updating the lock.

## Next decision and integration boundaries

1. Confirm the author-owned near/far transition distance and actual physical lamp power/range/day-night policy. B57/B64 explicitly do not define distance; B65 inherits this. The author light position and warm tint do not specify a physical light solution. No generic duplicate ceiling lamp should be created.
2. Once approved, stream the exact 982 near changes and supported far keys from the immutable inventory, use source texture extraction first, preserve all 6,754 unchanged near keys, all old numerical material IDs and original reserved/special paths. Keep exact texture dimensions, sampler and color roles. Before adopting new group architecture, check actual GPU maximum image/array dimensions and row counts, group memory reuse, material/draw cost and cache eviction rather than duplicating old global arrays.
3. Use the manager's actual game review to validate B57/B64/B65 combined appearance, author placements and collision, wall/floor lamp ownership and no legacy duplicates. Source-based assets do not prove playable home/hotel/hospital rooms. Check existing supports and thresholds rather than auto-moving props or weakening geometry guards. Sample group surface counts rise from one to two/three per model; the actual performance budget of no more than 1% slowdown must be measured in the complete game on the intended native hardware.
4. Keep this loader disabled by default and the production source untouched until the combined actual-world evidence and approval exist. The current result is an engineering proof, not acceptance of the fourth batch or the real lighting.

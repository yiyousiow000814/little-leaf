# B58/B63 decor bank review — not an approved fourth-batch merge

Author source PR740 `cd550a02e1cb21732cafb89e80c88a70af2dde3a`. Review parent `e874c452cec012d508c216815f1b251c696cbcd9`: game tree `265e0857947cdbabd6774264ddf9c99dd632ce45` is identical to the originally audited PR765 `865de35a` game. Only the following four game data banks change. No A18, doorway, room shape, source asset authoring, general shader, camera or shared furniture changes.

| Bank | Original game blob | Model-only input | Exact review output | Item rows |
|---|---|---|---|---:|
| park | 19eee5bd928d5d39dd004ac4e50016ac2c8f5875 | d964c69a87b8c8c92dee2fab9fe4fa9882adc7a3 | f6faec0fb1afae0fba2edcb449cab340d1207779 | 6 |
| mai | 5a284804f7136a90afd0d5203b5594e61099f75a | 0b13279d2c809f90f2ff848ccfc491d3123b802b | 41a7d32a4728c0aac3eb71c961048496ec576aaa | 1 |
| qiaotou | ea7b0cc2f823149b723ab11de19fb244195cc67b | f2c6c27e2f2218c11e12112d426c7fcad45e9338 | 66f2f405d8007c54b5a72680357448760414a7a5 | 7 |
| luoyu | 0913e0ad2744abc89cd9e9371d1f43060366a2cb | 800972b1d0158ddd3eda5d7b6601aacaef467bfb | bef4ae43b19c6544074079c99f32b03d38613fa9 | 4 |

The model-only step appends 13 packed model records for seven exact speaker variants, applies the authored shared-texture procedure, and byte-compares the decoded semantic source/material packets. No old model or existing raw payload prefix is changed. [Model lock](model-lock.json), [independent rebuild log](portable-rebuild.log), and [native isolated model QA](audio-native.log): 352/352, 34 parts, 9,422 triangles and 42 texture slot bindings in Godot 4.6.3 headless, not actual game or GPU acceptance.

The placement overlay independently verifies all original 47 registered plan digests, selected exact row indices and owner/model hashes. It changes 14 audio rows without rewriting numerical transforms or collisions, plus two TV/slipper pairs at 17604 and 11737. All 9 previously accepted TVs remain unchanged; TV state selection uses the original existing 7-state assets. Original raw compressed model bytes in each model-only bank survive the overlay exactly. [Placement ledger](placement-ledger.json) and [source locks](audio-source-lock.json).

HOLD: 11091 broad collision overlap 6.271 mm; 17449, 17451, 17654 TV portal plans; two 17657 portal audio rows and its radio-parts row. No author room placement at station portals is assumed to match their independent actual room. A18 11051/11082/11084/11090 remain separate.

### Contact and acceptance

[Actual packet static contact diagnostics](b63-contact-results.json): 14/14 new audio models show no hard noncoplanar crossing above the 5 mm bottom-contact band in the audited current meshes. Four have complete bottom sample support within 5 mm; ten have incomplete measured support or pre-existing gaps under current furniture. The old items had the same underlying issue. Do not reposition anything; verify supports again after final fourth-batch furniture asset owners change and in the native full game. This branch is not an accepted visual/physics/performance result.

Unrelated author tabletop moves were explicitly excluded from this branch: optional evidence blob `e063475fbdb547643b5698f6d45059d2900b197c` records 9 provisional current-mesh passes (require final-owner recheck), plus HOLD for 17593 incomplete support and three 11742 radio-cabinet intersections. Do not apply the former 13-row optional flag. No optional changes in any of these four banks.

### Deterministic reproduction

1. In a clean isolated workspace with both exact author and original runtime Git commits available, run `python portable_audio_model_only.py --repo <repo> --out <new-empty-dir>` using the same zlib implementation. Compare all four emitted candidate blobs to the model-only column.
2. Copy the four candidate banks into a new isolated directory under `game/terrain/rooms/decor/`. Do not overwrite any checkout or runtime source.
3. Run `python apply_placement_verified_scope.py --input <isolated-model-only-root> --out <new-empty-final-root> --model-lock <model-only-dir>/candidate/model-lock.json`. Confirm exact review output blobs. Missing or mismatched model packets or changed original plan rows abort before writing any bank.
4. Native manager: after final fourth-batch assets and all dependencies are ready, check actual loaded rooms, single visible TV screen, old-item retirement, supporting furniture geometry, routes and real CPU/GPU/FPS. Review the unresolved rows explicitly. Do not merge or promote this branch by itself.

# Fourth batch independent source-fidelity receipt — prototype only

Author lock cd550a02e1cb21732cafb89e80c88a70af2dde3a. Stock lock 865de35a. Grouped sample manifest 136f3b5ee90893c4445a346b5a872b7da3450f7d; grouper c34b168155d94ed442b6743070f60a2b76bcb08d. This receipt is independent static read-only evidence, not a release approval, native rendering/FPS, or all-library conversion proof. No game or author file changed.

## Author texture sharing before/after

Every one of the 11 sample source GLBs matched its Git object exactly. Independently compare original author file against author's shared-texture script 136b35cc473a29d035743b0010a88596c702ba41 output. All 334 non-image buffer views / 1,086,890 bytes identical, metadata identical after only permitted bufferView-index/byte-offset/blob-length remapping. This covers all accessors, UV, nodes, meshes, material keys, sampler/texture indices; 94 material definitions. All 56 texture/image references retain exact source bytes and decode; 33 unique image SHA-256 values. Five embedded image references became four new content-unique textures, beside the 29 original external sources.

| Unique images | Dimensions |
|---:|---|
| 14 | 128×128 |
| 14 | 256×256 |
| 1 each | 512×512, 4×96, 240×16, 80×16, 4×64 |

Exact 56 texture slots: 51 explicit repeat S/T (10497), linear mag9729 and linear-mipmap-linear min9987; 4 source default sampler objects, 1 authored clamp-to-edge33071 and mag/min9729 (linear, no mip) for the fire gradient. In this sample dimensions happen to separate these sampler policies; the full library cannot assume they always do. All sample texture sharing kept source URI semantics and decoded bytes. Native RID/cache grouping/mipmap quality remains independent.

## Actual sampler-aware candidate packet and PBR slot validation

Read the actual grouped binary packet for each of the 11 models, the final group's local native PBR row array and referenced texture-slot files. Compare independently against original pre-extraction GLB source material pbr, texture hashes, sampler, alpha, emissive flag/factor/strength and original UV transform scale. No sample source geometry/material source replaced.

**11/11** model checks; 88 used semantic material signatures; 90 source primitive draws → 26 grouped surfaces; **29,363/29,363 vertices and 35,701/35,701 triangles** per-material count identical. Exact per-material UV multiset preserved, including authored scale and zero UV where absent. All actual material IDs integral, no interpolation across a triangle; all actual group texture slots resolve to expected original image-content SHA and dimensions; no changed PBR factor, alpha class, emission or source sampler policy. 1,369 textured emissive triangles = desk lamp near770/far60 and fireplace539. The source fireplace contains dormant old emissive material definitions with zero triangles, not duplicate live old flame geometry.

These group-packet checks are not proof of an actual native rendered picture/renderer, runtime legacy owner, collision walk or stable frame time. Native array allocation/RID and full-game attachment/LOD/instanced shader still need independent manager proof.

## Textured emissive source calibration

Desk A@Leaf, material8, original 4×96 gradient: base and emissive point to same image index2; base factor .45 and emissive factor .8 independently. RGB min [242,221,180], max/median [255,231,187], alpha 1. Exact IEC sRGB-to-linear RGB×.8 median [.8,.63928219,.39754640]; minimum [.71033849,.57844410,.36512882]. Near/far shade image exact byte-identical. Source fireplace A@Maiqiu material13 (4×64 clamp/no mip) base/emissive same index6, both factors1. RGB min[221,67,36], max[255,240,176], median[253,154.5,54.5]; exact linear median [.98225055,.32549916,.03754691]. Source 539 real textured-emissive triangles of 2131 total; materials5/6 constant glow definitions (1.3/1.4 strengths) unused, 0 primitives, 0 triangles. Preserve sampler and do not multiply emission by base factor or alter old unflagged emission. Source engine native material Compatibility conversion to be checked by shader owner; no screenshot created here.

The independent lamp owner verified all four near/far wall/floor shade images exact bytes. Distinct source paint atlases near/far are intentional; whole-atlas median RGB does not diagnose actual UV-mapped surface color. Compare actual visible mapped areas under same light and view. No invented lamp range/daylight power, no duplicate lights.

## Snow wall-light count correction

Current author note says 1430, while actual nine house-design JSON files contain **1429** exact source wall lamp placements, as independently checked below against the current exact stock snow.bin 5a2d49db90bcceaf86555526ff46b5724f3d5116.

| Source street file | Actual Git blob | House records | Wall-lamp rows |
|---|---|---:|---:|
| 松灯巷 | 8e490f7ba5cb3316f09f909f9361127a43cf315a | 6 | 43 |
| 没有街名 | 7329201e4362ae84242164840d38a20ec8d0e7dd | 40 | 260 |
| 炉火街 | 23f73856feb8509c5c31b068d79f54273b59c938 | 70 | 557 |
| 热可可巷 | e3508ad0afd865f2a205ba295d26ea5bf2dd3628 | 22 | 165 |
| 站前坡 | f7be112b67406dc3ace1ae33016478b3d9c7e8d3 | 3 | 23 |
| 缆车坡 | 31006f8da6bc51cd5ccd42bcc822697fbc1bc92d | 13 | 98 |
| 羊栏路 | cd5fa12f83dd1268b7fd8653b6fa18031d7ff168 | 6 | 55 |
| 铜勺巷 | ac94f11f4dcd2d32981810f91b874a790790dc7c | 4 | 26 |
| 雪檐巷 | 0d8c645f0c3cbd685d0217e05696f97946dfe002 | 25 | 202 |
| Total | nine exact source paths | 189 | 1429 |

All 189 source owner IDs match all 189 stock owner IDs; all 189/189 per-owner wall-lamp counts identical. Source-only IDs = 0, old-only IDs = 0, per-owner count deltas = 0. Thus the 1430 note/catalogue quantity is not an omitted runtime lamp owner; do not add a 1430th lamp. Actual live owner overrides and source light attachment remain separate manager proof, existing unrelated cases untouched. Five author-approved 2–4 cm placement shifts already documented in fourth-batch-visual-qa.json; no geometry, placement or renderer edit here.

# Live texture renderer costs

Windows, 13 December 2026. [#584](https://github.com/yiyousiow000814/little-leaf/pull/584)
merged the opt-in world terrain installer. The foreground stays in Draft #557.
Neither the setting nor an asset pack ships enabled. See [selection and rollback](production.md)
and [benchmark admission](INTEGRITY.md).

## Matched gameplay diagnostics

Main 08e69e8, candidate 6d65cb8, stage
`08e69e8f997bc77cfd71805b5740036e66020a4d/8978fc82e84df50ca36d814a2af457a278157c107b0798f9fd00856583b63379`.
Texture pack SHA-256 `85629072a8c4780e9144fbb73a9667d7fcd84e72159922f9bce318bfdc254f35`.
Terrain SHA-256 `01a816cc924f8820fdc6dff8b7eaf229dead6648dc55e67e4164381d6d653388`.
The staged project overlays the candidate hooks. Both arms use that project,
one with the original renderer. These are local comparisons, without an
independent original-path audit or approved renderer references.

Godot 4.6.3, RTX 3090 OpenGL, 1360 × 880, VSync off, fixed simulation 60.
Separate profiles, 48 warmup frames, two launches per arm in texture,
original, original, texture order. Complete-frame nearest ranks over 300
samples per arm, draw calls and submitted primitives averaged per frame.

| Workload | FPS | P50 ms | P95 ms | P99 ms | >14.17 ms | Calls | Primitives |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| WM 52 original | 14.83 | 67.011 | 78.276 | 88.285 | 300 | 3021.13 | 454435.20 |
| WM 52 texture | 31.99 | 30.665 | 36.619 | 40.215 | 300 | 579.33 | 7614.13 |
| WLM 6 original | 46.09 | 21.126 | 26.084 | 29.257 | 300 | 616.06 | 204988.69 |
| WLM 6 texture | 101.94 | 9.483 | 12.219 | 14.044 | 3 | 240.16 | 5818.22 |

Under pressure the renderer removed 98.32% of submitted primitives. Peak
was 9,751 primitives and 681 calls. Live character dispatch and pose painting
averaged 6.37 ms, excluding motion sampling, ordering and child submission.
This alone exceeds the 1 ms goal. No complete-frame acceptance.

The installed floor replaces tile triangles and native per-edge strokes with
one palette quad. Rigid arm and leg spans replace three segments with one
crop each. The preceding ec17d38 live fixture averaged 13,328 primitives
before those two changes and 7,614 after. The comparison describes the
combined geometry change. Do not attribute the entire time difference to it.

Per pressure launch there were 181 resident builds, 182 bindings and 106
order updates including warmup. Measurement saw 52 new retained world shapes,
8,597 pose callbacks, 87,758 resolved pose layers, 3,300 staff rings,
13,650 item and 9,600 traffic passes. Full-body artist frames were absent.
The W pose solver remains live. Tracked fallback and legacy item calls
were stove 450, sink 150, beverage 150. Service saw 150 per station.
The service wardrobe previously missed 371 torso layers. The complete
shirt palette removed those misses. These counts identify fallback requests.
They do not isolate their milliseconds or account for all painter internals.

## Visual review

Straight blending of premultiplied edges darkened silhouettes. Separate
alpha handling now preserves edge colour and limits filtering to the crop.
Staff arcs use their original four polygons at 128 pixels per unit, with
white transparent RGB and a two-texel margin. Detailed dining and pose
crops improve inspection zoom. Independent fractional edges in W left
coverage valleys. The W underlap is restricted to matching opaque
neighbours. Live wall slots use the compiled planes. The flat-wall test
passed on frame 122 and caught both deliberately injected gaps.

Each renderer repeated its own 150 frame hashes in both workloads.
All 150 cross-renderer hashes differed in each workload. Local replay
digests check consistency only. They are not approved image baselines.
The owner accepted the overall appearance for development. Review contacts,
picking, openings, depth, placement, workstation animations and Moon's
four-direction layers before approving new references or cost ceilings.

## Historical replay

The original b44cea4 E/LE implementation led to the QE/QLE controller at
a03bbfe58a024efc0bec7adee30f8e115be03f10. Replayed in isolation on game
tree fa37d18c6c4411b9e329685a9188fa9fad11cc3f. Means of two launch summaries
per arm, same Windows engine and viewport, historical instrumentation.

| Mode | FPS | P50 ms | P95 ms | P99 ms |
| --- | ---: | ---: | ---: | ---: |
| QM | 7.81 | 125.369 | 181.199 | 211.662 |
| QE | 42.69 | 22.898 | 33.995 | 38.934 |
| QLM | 23.89 | 39.847 | 64.260 | 77.987 |
| QLE | 147.30 | 6.348 | 10.131 | 13.144 |

Pressure dropped from 454,433.87 to 3,191.81 primitives (99.30%) and
3,021.13 to 666.79 calls. The earlier 57 and 175 FPS did not repeat.
That prototype lacked live artwork and interaction coverage. The subsequent
W pressure replay on Main 79660b1 averaged 3,241 primitives and 512 calls
with 23.617 ms P95. Keep both as architecture references only.

[Archived bundled geometry comparisons](https://github.com/yiyousiow000814/little-leaf/blob/c41bcf15b84a6754b3417bce57b8e55b72d80f7e/tools/diagnostics/asset_stage/costs.md)

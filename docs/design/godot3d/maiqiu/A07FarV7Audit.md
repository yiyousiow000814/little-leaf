# A07 / 11082 far model v7 — local Godot review

## Exact candidate and source lock

Latest design: 78b444d7027ad24e337c0bd35348774a7cc55cc9.
Latest runtime after B21: f7a5dc81726b057db23042c1bc74fbdba5ddb82a.
Only candidate path: game/house_11082/far.glb. Runtime blob bd80476ec3822a1c13026d6997199f7b1fb68bb3 (588,108 bytes); authored replacement 30876f4ad99126c94cd330d005ecb5bb6ddfbc14 (514,684 bytes). Both exact hashes reconfirmed on the latest branch; local candidate hash also matches. No other file or door/light behavior is changed. Review was isolated; the owner approved the single far.glb replacement on Jan 2, 2027.

1,168 → 392 triangles: exactly 776 mq_plain triangles removed, no additions or modified retained triangles. The retained oriented triangles' positions, normals, colors, and UVs, materials, textures, and scene metadata match byte by byte.

## Native scoped checks

Godot 4.8, GL Compatibility, Mesa llvmpipe, 1280×720, 14:00. Two runs exited 0 with no ERROR. The actual current author-imported 11082 and three neighboring houses were loaded, with source Wheat Hill regional mesh and height data. The paired A/B used precisely the same camera, time, lighting, house scripts, and regional geometry; the only A/B difference is replacement of the far mesh. This is a scoped native rendering harness, not the full player-world stream: legacy neighbor packet geometry is locally clipped to the four replacement lots and uses the native regional shader path. No full-world traffic, runtime neighborhood correction, hardware FPS, or gameplay acceptance is claimed.

First sweep: 11 A/B distances/views. At near 18m, front 80, 86 and 90m, no pixel differed by more than 2/255 in any channel. At 94m from front, old model loses roof in the sampled transition while new model renders the roof. At front 100m and side approximately 112m, the ghost white shape is gone; actual house and neighbor silhouettes remain. Far side/back and opposite diagonal were inspected.

Second sweep: behind the house, one unchanged variant at a time, 112→102→98→96→94→90→86→80→90→94→96→98→102 m. Checked all 13 paired images: no new whole-house or roof gap in these samples. At 86m going in the new model displays detailed near roof/brick/wall, and from 94 through 98m going away it remains visible and detailed; 102m displays the correct full distant house. This is a sampled path, not a guarantee for every angle or intermediate frame.

Old far AABB center: (7285.93994,66.56499,8525.08984). New: (7290.32910,66.91499,8532.64063). Shift = 8.7408 m from removal of the erroneous outlying mesh, not a changed gameplay range. Both have 90 m begin and 6 m margin, unmodified. Expose this expected shift in the review.

The striking side view and front 100m are unaltered paired native screenshots, with only Before/After labels. Near pair and reverse path are additional verification. Images and evidence record the owner-approved candidate, not full-world gameplay acceptance.

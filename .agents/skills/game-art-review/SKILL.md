---
name: game-art-review
description: Review Little Leaf art changes using actual same-scene normal-scale Before/After, the Art Bible and representative performance evidence. Use for visual assessment, not a generic code review.
---

# Game art review

Read the [Art Bible](../../../docs/art-audio/ART_BIBLE.md) and its relevant
[reference decisions](../../../docs/art-audio/ART_BIBLE.md#reference-and-evidence-registry).
Respect each reference's recorded scope: rejected examples are not approved
baselines, direction images are not paired Before/After, and acceptance of one
screen or asset does not approve others. Missing inspection stays explicit.

Verify source/tree and editable/export/import identities. Follow the Bible's
[evidence requirements](../../../docs/art-audio/ART_BIBLE.md#review-evidence-and-decision)
and inspect matched game pixels before close-ups.

For baked sprites, run the [border check](../../../docs/art-audio/README.md#baked-sprite-borders).
Inspect light silhouettes over the actual floor at normal and minimum zoom,
then inspect the full-size details at maximum zoom. A close-up alone can hide
a halo introduced by downsampling.

Assess structure/joins, silhouette and proportion, material palette/planes,
detail and visible glyph ink, ground/service contact, occlusion and neighboring
interactions. Check relevant rotations, empty/occupied states and first frames
after motion/zoom. Preserve the asset's layered relationships and current
roadmap boundaries. Retain unresolved source-versus-pixel discrepancies as gaps;
a review does not authorize unrelated repairs.

For Occlusion QA, follow the renderer-owned depth contract through the Bible's
[maintained contracts](../../../docs/art-audio/ART_BIBLE.md#authority-and-existing-contracts).
Check actual-order/continuous-frame evidence and explicit open cases, including
relevant actor/prop crossings and affected Decorate rotations. A bounded
observation is not all-scene or user acceptance. Art approval cannot waive a
depth regression.

Use [the appropriate visual gate](../../../docs/art-audio/ART_BIBLE.md#two-different-visual-gates)
for Pixel Parity or intentional upgrades. Apply the
[performance contract](../../../docs/testing/rendering-performance.md) to matched
complete frames and the [memory contract](../../../docs/testing/memory-regression.md)
to lifecycle changes. Report measured surfaces, missing evidence and a scoped
recommendation separately from user approval.

Update Approved/Rejected/Pending reference decisions only from actual user
decisions with scope and source. Follow the Bible's current pilot/refinement and
Golden gates before recording a new standard. Automated checks never grant
visual approval. This skill grants no additional merge, deployment, account or
asset-editing authority.

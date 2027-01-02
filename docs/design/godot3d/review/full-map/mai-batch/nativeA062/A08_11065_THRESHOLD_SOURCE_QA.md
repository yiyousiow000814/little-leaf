# 11065 M1: exact source threshold collision seam

**HOLD for author review; no game changes.** The latest native a062 diagnostic reported a 52.9 cm downward height-query error at world (7317.647, 8681.327), near M1's threshold. The source-level result explains the reported drop exactly; it is separate from the author's southwest exterior walk and does not authorize unlocking the intentionally locked A08 house.

## Source locks

- PR740 5531fc4f, generated f99e4c85, and current actual a062 all return the same game/maiqiu_houses/house_11065/collision.glb Git c6ac9a6d1b12c00f8abbdd4b5824d30810dcf952.
- Current actual a062 game/maiqiu_houses/house_11065/house_11065.tscn is exact author Git 83f53cc38e2ae94900789a4d5b269a0fe8787318; position (7316.42, 68.90, 8682.35), local yaw 219.567 degrees. Front M1 opening center local x=-1.58, width 1.10 m, opens in 90 degrees.
- a062 game/terrain/footpath.gd Git 4723ec55086fdc1c8b8f6813a0d01fc3dbbf8421: ground() queries from at.y+0.295 to at.y-0.62, selects a sufficiently vertical normal, advance() rejects absolute height difference > 0.297 m. No A08 doorway-specific fallback at this coordinate.
- A12 V8 source GLB Git 5c2ac45c4c23b8cab13f6cdf5f061a1e53ecf50e, block 114,135 unchanged from prior source. Exact V8 source collision faces retained by the independent A12 audit. All numbers below derive from original convex collider vertices or original A12 faces, not replacement geometry.

## Exact 2 cm seam

The actual a062 failure position inverse-transforms to local x=-1.5975007, z=+0.00703591 (local +Z is the street/outside). The original A08 floor, sill and step collision are separate convex objects:

| GLB node | Local Z extent at the opening | Top Y at the threshold |
|---|---|---:|
| 13 地板0-convcolonly | -9.95 to -0.05 | 68.90 m |
| 1 墙0S1-convcolonly (below the door opening)| -0.40 to 0.00 | 68.90 m |
| 18 门前S-convcolonly | **+0.02 to +1.00** | 68.90 m at +0.02, slopes to 68.365 m at +1.00 |

The floor-sill overlap covers the apparent 5 cm separation (-0.05 to 0). But the door sill stops at z=0 and the step starts at z=+0.02: the true **2 cm unbridged collision seam** is across the full 1.10 m door opening (local x=-2.13 to -1.03). At the exact failure point no A08 convex hull upper surface covers local z=+0.00703591. The opened M1 leaf's 0.06 m thick box lies near local x=-2.13, not the failure location.

At local x=-1.5975007:
- Sill edge local z=0: world (7317.651482, 8681.332424), top Y68.90.
- Actual step edge local z=+0.02: world (7317.638742, 8681.317006), top Y68.90.
- Manager's (7317.647, 8681.327) lies strictly between these two edges.
- Immediately outside local z=+0.025, world (7317.635557, 8681.313152), step convex hull top 68.897270; source local upward normal (0, 0.8777, 0.4792). The slope is a single pre-existing convex walking surface under the visible external steps.

At the exact reported gap point, A12 块_114_135-colonly has these two real source upward faces:
- **Original face 1266:** Y **68.37117648**, world normal **(0.00891, 0.99980, -0.01799)**.
- Original face 55 below: Y 68.34618038, normal (0.00884, 0.99980, -0.01797).

The production ray from foot Y68.90 spans 69.195 to 68.280 m. With no A08 support in this seam, the exact highest A12 hit is 68.37117648: 68.90 - 68.37117648 = **0.52882352 m (52.882352 cm)**, exactly the reported 52.9 cm. The ground query is behaving as expected for this geometrically missing support. This is not the gate1 starting-height bug and not merely an incorrectly straight hedge-crossing route. Do not increase step height, bypass normal collision, teleport over the seam, or artificially ignore the lower face.

## Scope and native confirmation

- Record exact prior foot XYZ/Y, next target XYZ, native ray endpoints, selected live collider path/face index, world normal/Y and the two source edges. Retain the original failed log. Expected native owner is A12 block 114,135 at approximately Y68.371; confirm it rather than relying on source IDs in the dynamic scene node names.
- A08 11065 has no delivered real interior; M1/M2 are to remain inaccessible in normal play for now. Opening M1 temporarily is a diagnostic only. The original author 3.6 m exterior instruction can be tested independently **from the actual supported exterior step**, proceeding southwest within hedge150 to the existing drive and pavement; keep full movement evidence and restore the original locked door. A pass outside cannot count as crossing the unsupported threshold.
- The previous local native combined route ran only from local z=+0.30 onward and stopped at real hedge150 along the straight route. It did not cross the two-centimeter M1 seam. Prior author A18 v5 threshold fixes were for five doors in the three A18 houses, not this A08 house.
- Ask the author to confirm an exact M1 threshold collision continuation for this one source seam. No game fix or design adjustment was made. The two centimeters of missing support are established with exact original data; the decision about repair remains with the author.

# A11/B50 V3: Dongwang tunnel wall-foot and road joint — source diagnosis

Read-only. Native review PR765 `342701baf98e`; stock `865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38`, candidate A `720968db7abfe10070c63e6e7e7dd68d48800ff9`, B `9b40405dd94bd013dfddff56557c98a93eff80ab`. Author V3 `cd550a02e1cb21732cafb89e80c88a70af2dde3a`. No change to game files, tunnel models, B41/B43, or global lighting.

## Wall-foot shadow: exact gate conflict, confirmed in real native frames

Author V3 adds layer 4 to the land shader's linear-shadow branch. A land blob `b23700b0` line 463 and B blob `4caba443` line 465 both require all three: nonzero `dd_look.x`, layer 0 or 4, and sRGB output. B's added lamp term is **layer 0 only**, not layer 4. Shared tunnel kit script `47c5c36d` line 184 does correctly duplicate the actual streamed land-page material and set layer 4 on the authored cover (not a missing-material connection).

A/B worldlight blob `97d0b0eb`, lines 306/340–345: only Fogport, Dukou, Huwei, Qiaotou, Dongcha, Crane and Cherry get the day gate, with an outside reach of 125 m. Exact 57-region production index blob `fb696b64` gives nearest allowed rectangle Dongcha origin (10428,6582), size (636,558). The four published camera positions in metres and nearest signed gaps:

| Camera | X, Y, Z (m) | Gap (m) | Day 14h / night 20h gate |
|---|---|---:|---|
| dong-west-1 | 14544.8509, 135.497, 6778.0123 | 3480.85 | 0 / 0 |
| dong-west1 | 14541.2677, 135.497, 6782.8249 | 3477.27 | 0 / 0 |
| dong-east-1 | 14975.1336, 175.736, 6847.6768 | 3911.13 | 0 / 0 |
| dong-east1 | 14976.1632, 175.736, 6841.7656 | 3912.16 | 0 / 0 |

Every point is more than 3.4 km from the closest allowed rectangle, so the branch is mathematically disabled at these views. Night also fails the time gate everywhere. Independent actual RTX/Compatibility native records (`measurements.zip` blob b8122c1e) confirm **16/16** A/B views loaded and exact probe: day14 `[0,0,0]`, night20 `[0,1,0]`. First channel is dd_look.x; second is global dd_night, not evidence that the land shader uses it. The land V3 layer-4 branch cannot brighten this slope under the tested conditions. Author's stated daytime/night tunnel fix therefore needs explicit intended scope/activation guidance, not a guessed global change.

Published same-camera collage blob `b4060b83`, west1 right base reduced-pixel median stock/A/B (57,35.5,20) / (54,36,17.5) / (55,37,18). Approximate geometry projections through 10 dark-strip centerline locations in the 408×229 west1 panel (72-degree vertical camera FOV, original 1920×1080): nine hit exact visible authored sand-cover mesh “Cover_18_8” (source actual name `盖土_18_8`, layer 4), one next to the portal hits stone. Across adjacent rows, the upper row hits the left wing-wall stone and lower row hits the cover. The nine cover hits lie approximately X 14544.455–14549.220, Y 132.149–132.705, Z 6797.201–6798.345. This identifies the relevant material owner, not a full pixel-depth or light-caster proof. Do not attribute the dark strip to an old duplicate or delete the wall: casting identity and exact raw pixel shadow contribution require real-game instrumentation after the author confirms intended lighting.

## Road mouth: continuous support in the sampled road corridor, separate material boundary

Current exact west center (14556.695, 133.097, 6790.571), inward axis normalized (0.8021, 0.5972). Decode source bore `51e4a7b2` asphalt, portal `8bc12622`, cover `caf0801f`, shadow-only shell `f879b037`, original kit collision `0b9704b5` and trimmed road collision bridge `e814dc27`. The production H4 paving reader (offset 1342478) applies `dong_road.bin` blob `1e02ac99`: 18,905 original faces, 5,732 retained, 818 exact appended border faces. H4 blob `82c5c491`, paving index `6fc69b02`.

3,205 vertical geometry probes at five lateral offsets −2.6, −1.8, 0, 1.8, 2.6 m; along mouth axis s=−8 to +8 m every 25 mm. Highest visual asphalt from either clipped H4 or authored bore, highest physical support from either author collision or joined walking faces. All 3,205 have both supports. Inner source begins at s≈−0.925 to −0.875 m, outside source ends at s≈−0.025 to 0 m; overlap has differing lower/upper geometry **max 52.2 mm** but no sampled open hole. Maximum highest visual-versus-physical separation 11.69 mm (centerline 1.51 mm); maximum adjacent physical difference 6.17 mm over a 25 mm step, maximum adjacent highest visual difference 3.85 mm. These are measured values, not a tolerance waiver.

A lightweight **actual Godot 4.6.3 headless physics** repeat with exact source subset and original site/bridge transforms obtains 3,205/3,205 support, zero misses, max visual/physical 11.72 mm, max adjacent physical 6.15 mm, visual 3.92 mm. Independent visual geometry is on a diagnostic layer, not production collision. No GPU rendering or complete-world route acceptance.

Outer H4 uses unchanged paving stone shader `dfbb43c0` (asphalt kind 3 base 0.473/0.494/0.508, procedural grain); inner bore uses unchanged original tunnel shader `991e8e23`, source COLOR 0.5451/0.5373/0.5412 around the mouth, baked UV2 sky 0.8000 at center s=0 and 0.4928 at s=4 m, plus tunnel asphalt grid 5 m in kit script. They are different surface/lighting equations; these inputs are **not** equivalent final display RGBs. The visible transverse appearance boundary predates A/B, cannot be called an unfilled geometric/collision crack in the measured lane corridor, and is not addressed by this V3 land condition. The measured overlap and small residual level differences are respectfully recorded for the author, not changed. No claim for every road edge, all 21 highway tunnels or the full-world player route.

**HOLD author decision:** explicitly specify a layer-4 tunnel shadow activation that works beyond the seven day-color zones and, if required, at night without opening the unrelated day-color systems. Confirm whether the existing external/inner road material join and measured overlap are intended. Keep actual tunnel/floor/terrain geometry and B43 independent. Retest exact four directions at 14:00/20:00 with actual dd_look probe and per-owner render/collision diagnostics.

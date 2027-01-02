# B20 Oasis street-lamp follow-up

Design reference: 0fe5057ae3fbee35075bb8181c4c55dbbcbe3e85 (B20 map answer, 12:00). Rechecked against 3a6b72d4beb4b051246b8538b71d2e77962a1fad; the B20 release is unchanged. Game base: ffae21be0ed2cc5397b80ddc9645123325d15d28. Owner approved B20 only on Jan 2, 2027. No B19 low-post change is included.

## Exact scope

- 51 prior holds = 20 obsolete styled station positions + 22 released wall-group positions + 2 unsupported bases + 7 bright-sheet holds. One additional unstyled obsolete station light, 12130, was outside the original 122 style rows.
- Retire exactly 12126–12146 in the existing skip list. All source survey rows and existing baked cuts remain intact. Twenty named baked cuts were already present (171 triangles each, 3,420 total). The original 12130 packet contained 18 glass and 120 bracket/body triangles; replay of the existing B32 clear_old function removed all 138. The candidate removes the remaining dynamic light.
- Replace exactly 22 authored high-type fixtures: 1723, 1724, 1726, 1729, 1730, 1731, 1734, 1737, 1740, 1745, 1748, 1754, 1757, 1759, 1760, 1762, 1764, 1775, 1777, 12171, 12172, 12175. Reuse already shipped B20 v3 model bank. 102 active Oasis fixtures = 93 v3 (80 high, 13 low), 9 old. Existing B32 station-owned fixtures retained; outside-platform lamp 12178 retained.
- Nine holds unchanged: 1750, 1752 require authored sidewalk extension and footing; 12148, 12149, 12154, 12155, 12169, 12173, 12185 have existing bright-sheet issues. Existing wall duplicates and 19120/3576 intrusion not modified. Twelve unconfirmed map position changes were not imported; original coordinates retained. Latest broad B19 position/model changes are a separate task.
- Only four runtime files changed. Raw JSON changed solely by appending 21 skip IDs. B19's lamp_styles.gd SHA is identical to base; neither 834 nor 10560 is switched to low.

## Validation

Removing 21 consecutive effective source rows otherwise shifts switch-on phase for 1,798 retained fixtures. Existing skip pass now retains the prior ordinal for these 21 holes; historic skips and phase formula are unchanged. Native Godot 4.8 Compatibility/llvmpipe instance audit on the isolated combined review candidate: 6,580 -> 6,559 effective fixtures; 5,966 -> 5,946 styled; all 6,559 retained actual distant-dot phase and engine level at three times equal; all 5,946 retained styled shader custom values equal. Non-target collision cells and material routes unchanged. The review also tested two independent, unapproved B19 style overrides; those are not in this commit. The B20 regional images and controls below use that final phase-preserved review; B19 overrides affect only the two Little Leaf IDs, not Oasis. B20-only source comparison verifies unchanged original B19 file, original positions and all non-skip JSON fields.

Actual regional Godot diagnostic scene at 53 Oasis positions (43 authorized, 9 held controls, 1 retained outside-station lamp). All 43 authorized original/candidate cameras exactly match. All 22 new high models exactly one near/far/near instance, three contact cylinders, 0 daytime light slots, 17m nighttime range. All four sectors have visible ON/OFF difference (minimum 2,458 pixels at 8 luma threshold), R+0.5m outside count 0, OFF-repeat difference count 0. All 21 old station lights have no world light index, slot, model or contact; baseline 21 slots and 20 model/collision fixtures. Existing station-owned B32 lights remain. The 9 hold controls preserve the old state, including existing yellow sheets at 12148 and 12149. This is real scoped regional rendering and production manager validation, not whole-world gameplay/continuous player walking or native iGPU FPS acceptance. The diagnostic renderer reports a preexisting shutdown RID leak warning in both modes; exit 0.

## Images

- B20FollowupLamp.jpg: 12171 same camera old/new day and night.
- B20FollowupStation.jpg: 12127 deleted old fixture, B32 lighting retained.
- B20FollowupAll22.jpg: all 22 approved replacements.
- B20FollowupAll21.jpg: all 21 retired station spots.
- B20FollowupControls.jpg: nine held and one retained outside-station fixture.

No global lighting, color, walls, paving, terrain, positions, material bank or B19 low-post override change. No user device accessed for this work.

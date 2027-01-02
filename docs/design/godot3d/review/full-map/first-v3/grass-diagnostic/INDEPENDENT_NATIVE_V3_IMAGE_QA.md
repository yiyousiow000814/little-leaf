# First V3 native image evidence — independent reproduction

**Scope:** read-only review of Clarify's published `e874c452cec012d508c216815f1b251c696cbcd9`, `docs/design/godot3d/review/full-map/first-native-v3`. Stock `865de35a`, A `720968db`, B `9b40405d`. No patch, new render, production edit, or claim of full-world acceptance. B changes only land/tuft/B20 guard relative to A, per the report.

## Station: author numeric acceptance reproduced

Fetched and Git-hash-verified the original author target PNG `1d4b8e9cd0de2bf5d2be03bb1d5c12db6cb55959`, three published 1600x900 native JPEGs (`ade47419ce16b5eb2564f0811f1d6fe559fd2d50`, `5cad65a3072310d13ea4632076781d49f40050de`, `12f8f573a31e4d77b94af3e5885058a5e82e69dc`), raw `roi.json` `f5bde503e789ba2074cc55f5c4967c9c6ea1e2f6`, and original logs ZIP `3cb8dac16acbdf4692fdcbde97494bac5f37631c`. All three image SHA256 values match the published measurements. Ran the unchanged author's original scorer `9b620581e9e13123e9951ee715ec7091c0f906bc` and the raw-JSON scorer `771a9a89fe7fb39d0630881c71bdce06b56c3c64`. **All 30 item records exactly match** the published JSON, including channel median arrays, selected/total counts, unrounded error, thresholds and verdicts. Original numeric2 logs confirm the same values, official Godot 4.6.3 Compatibility RTX 3090, and saved platform frames. Published camera witness is `eye=(21399.5,48.13,13110.6)`, `aim=(21446,47.3,13108.6)`, 15h clear, FOV49.4 degrees, medium, author sun azimuth205/elevation36; numerical re-scoring does not independently observe live camera state.

Metric: the author selects each exact ROI by normalized boxes (green/pink/blue filters when specified, minimum 30 selected pixels), luminance sorts by 0.3R+0.59G+0.11B, takes channel medians in the 10-30%, 40-60%, 70-90% bands, and compares the mean absolute RGB difference over all nine values. Not Euclidean distance. PASS uses unrounded <=20 per item except ceiling board <=25.

| Item | Limit | Stock | A | B |
|---|---:|---:|---:|---:|
| Sky |20|15.056|14.944|15.056|
| Gravel rails |20|10.444|3.333|3.333|
| Sunlit platform stone |20|15.667|15.667|15.667|
| Shaded platform stone |20|3.667|3.667|3.667|
| Side wall stone |20|22.222 FAIL|5.667|5.667|
| Wood post |20|9.889|9.889|9.889|
| Ceiling board |25|22.833|23.278|22.833|
| Grass |20|34.111 FAIL|8.889|9.000|
| Green trees |20|9.333|7.000|7.111|
| Cherry blossom |20|104.222 FAIL|16.944|16.611|

Stock passes 7/10, A and B each pass 10/10. The narrowest A margin is ceiling board 1.722; B 2.167. The original collage visibly improves the rails, side stone, grass and deep-red-to-pink blossom appearance. This is one exact platform view, not complete station or region approval. Grass selected fraction: design 42.400%, stock 43.426%, A 31.301%, B 31.291%; pink cherry: design 16.713%, stock 5.724%, A 10.444%, B 10.541%. These are filter coverage observations, **not extra author thresholds or direct foliage-density estimates**. Sky/cloud arrangement, roof/shading and foreground composition still visibly differ. Logs also show author switch exit 0 active shaders and four petal LOD tiers, but this station evidence does not establish regional palette, roof material, collision, rain/snow, or iGPU acceptance.

## B-only white-ground regression independently reproduced

Inspected the eight original full 1920x1080 lamp JPEGs (not collage-only). Used published normalized boxes, rounded each boundary to nearest pixel, all three RGB channels >=245, and raw decoded JPEG pixels.

| View | Exact pixel box x0,y0,x1,y1 | A near-white | B near-white | A / B crop median RGB |
|---|---|---:|---:|---|
| 2658 day |509,810,672,1048|0/38794|32194/38794 (82.9871%)|(121,157,84) / (255,255,255)|
| 2658 night |509,810,672,1048|0/38794|32029/38794 (82.5617%)|(15,33,24) / (255,255,255)|
| 2659 night |1171,853,1901,1037|0/134320|111195/134320 (82.7837%)|(1,8,3) / (255,255,255)|
| 1749 night |86,367,806,572|1/147600 (0.00068%)|11979/147600 (8.11585%)|(36,44,79) / (43,53,88)|

Every published percentage reproduces at two decimal places. At 2658 the B day/night near-white masks intersect at 31,473 pixels out of the 32,750-pixel union (96.1008% IoU). In full views the same yard/terrace ground becomes white in B by day with apparently unlit lamp head, stays white at night, and remaining green-looking blades silhouette against the white ground. At 2659 the white patch follows the ground/paving boundary; surrounding roofs/walls/road do not all whiten. At 1749 scattered large white regions occur behind the fence/corner and on the slope while much of the street remains normal. A night scene keeps the original localized illumination. These prove a B visual regression under the compared conditions, not whether a land shader, tuft shader, data binding, or B20 specialization is causal. Daytime recurrence is strong reason not to simply lower lamp energy. The report's 536 control has no comparably large patch in its published collage; full separate 536 originals were not provided here. Occluded 1751/1753 views cannot establish clearance or correct light.

Original image blob locks, A then B:
- 2658 day `72a9fe42dbc916bb9d6ed6f2939983bbee14b50e` / `8c1fd02aa139c3c8c3e3483d6d3b119ae4c61f2d`.
- 2658 night `d6a08766c4f1b0cc579242f27363eca0d8a05d88` / `878df623dd0a38e5f1e0981238128d5551454d02`.
- 2659 night `5b7ec534c2b6c8ecc46f708868040707fe6ec84e` / `ef2bb1997af06fddad33b58549c9e394592f9ba3`.
- 1749 night `6c39f0916bc3113f8b61a18e0c87667505db2905` / `5e2572e01467e468c0b52e2c2eed57368ba622f2`.

## Native follow-up (root-cause owner: B19, not this review)

1. Keep same actual player/camera, time, clear weather, seed, resolution, render mode, high quality, and loaded scene. First test 2658 day/night, 2659 night, 1749 night and 536 control. Use full matched JPEGs and four exact boxes; retain the dark/ordinary ground and roads in comparison.
2. Isolate A+B-land-only / A+B-tuft-only / A+B-guard-only, or equivalent one-change B reverts; inspect interactions if individual changes fail to reproduce. Record actual receiver material and land/tuft draw, valid-spec gate, light slot count/time-of-day activity. Distinguish base ground from vegetation, and residual light with day off, without changing artwork/effects.
3. Only after regression resolution, re-score all 10 station ROIs, confirm switch reset outside the authored station range, protected adjacent wheat, B20's existing 93 new lamp designs and 1750/1752 legacy, plus clear alternate views for occluded 1751/1753. Complete pending native seven-region/roof/day/night/rain/snow comparisons with the exact author references. Do not treat the RTX image proof or unrelated fixed-view UHD frame count as whole-world iGPU improvement.

Verdict: **B12 station numerical PASS reproduced for A and B; B overall visual HOLD due to reproduced white-ground regression.** No suggestion to reauthor a material, color, lamp or geometry. 

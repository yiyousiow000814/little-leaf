# Foundation handoff for [#568](https://github.com/yiyousiow000814/little-leaf/issues/568)

Historical evidence branch only. Keep this commit reachable. Do not merge this snapshot into Main. No game, player profile, build or release is needed to inspect the gallery. The dot owns follow-up via #540 and the existing issues. Performance owns #557.

Main 79660b1f3304e0dff2941016c2199bcd5f2e265d, game tree fdaa593e77479eb20d2b2a3730d995e3f8bc3268. [#566](https://github.com/yiyousiow000814/little-leaf/pull/566), [#567](https://github.com/yiyousiow000814/little-leaf/pull/567) and [#573](https://github.com/yiyousiow000814/little-leaf/pull/573) delivered offline tools. Refresh Main and #557 separately before continuation.

## Inspect

Open `review/review.html` from a local copy with its sibling folders intact. The 444 frame pairs include 428 joint guides. The split-arm guides include occluded points. [Readiness ledger](readiness.csv) supersedes the earlier ledger in parts565. Its 125 identities include 76 existing or generated, 24 sampled, 20 component sets and five embedded. The three species and beverage moved from partial to component sets. No blanket readiness claim.

- [Source resolution](resolution.json), [beverage](beverage.json) and [actual optional consumption](consumption.json) distinguish source matches from display. The 104-actor paused Windows witness at 77d686c used 53 of 75 keys including 21 new shirts. Performance confirmed receipt of the complete 28-shirt, three-tail supplement. Rear guest wear and live beverage retain the original path. See the unused keys, profile and custom appearance fallbacks, live effects, steering, equal-depth order and interaction checks before accepting any replacement.
- [Seating](seating.json) records paired symmetric views and the rejected 5 + 4.5 knee. Keep the approved full-tile Cottage top and current silhouette. The 1.6875 seat-to-apron difference is not knee clearance. The hypothetical bent link leaves 0.0763 centerline clearance before thickness and projects 3.06 away from the stroke. Do not adopt it.
- [Drink](review/motion.json), [chef](review/chef.json), [far-arm comparison](review/far.json) and [recorded observations](replay/observed/) are review evidence only. Main overreaches on turns 1 and 2. The isolated equal-link 10.5 trial reduces turn 3 sweep to about 105 degrees and the mirror jump to 1.5 units. A sliding projected grip and unchanged interior pixels do not establish depth, continuous anatomical contact or seam-free release. The chef normally selects idle during preparation and plating. The restored pass proposal reuses the vessel and plate, shifts weight 3.4 units over fixed feet and transfers at step 6544. No approval for these gestures. An initial turn 2 cleanup warning did not recur under verbose capture with additional teardown frames.
- [Earlier evidence](parts565/review.html), [geometry](assets560/landed.json), [historical source hashes](legacy-package.sha256) and the per-batch parts.json, source.json, walls.json and ground.json retain the earlier calibration. Historical links to generated files require regeneration. The receipt hashes below identify archives already delivered. This branch preserves the review frames and manifests directly and excludes regenerated texture pages, alpha streams, mesh binaries, import caches and disposable archives.

## Recovery from a clean clone

Use the pinned branch checkout from #568. From its repository root in a fresh PowerShell process set GODOT_BIN to the Godot 4.6.3 stable console executable. The following restores the original capture commands using a new temporary directory. Use Windows Compatibility graphics for comparison and an independent host slot. The original receipts used a GeForce RTX 3090. No timing result is implied.

```powershell
$e = (Resolve-Path docs/testing/history/foundation-568).Path
$run = Join-Path ([IO.Path]::GetTempPath()) ("leaf568-" + [guid]::NewGuid())
New-Item -ItemType Directory $run | Out-Null
Copy-Item "$e/replay" "$run/replay" -Recurse
$env:LEAF_NATIVE = "$run/replay/native"
$env:APPDATA = $env:LOCALAPPDATA = $env:XDG_DATA_HOME = $env:HOME = "$run/profile"
New-Item -ItemType Directory "$run/profile" | Out-Null
python -c "import os,pathlib; from tools.build.project_layout import stage_project; stage_project(pathlib.Path.cwd(),pathlib.Path(os.environ['LEAF_NATIVE']),tests=True)"
if ($LASTEXITCODE) {throw 'stage failed'}
& $env:GODOT_BIN --headless --editor --path $env:LEAF_NATIVE --import
if ($LASTEXITCODE) {throw 'import failed'}
$art = "$run/artist"
Copy-Item $env:LEAF_NATIVE $art -Recurse
function Invoke-LeafEvidenceCapture($name,$file,$revision,$selection='',$requests='service-demand.json') {
  $env:GEOMETRY_QA_SOURCE_REVISION = $revision
  $env:LEAF_PARTS_DIR = "$run/$name"
  $env:LEAF_PARTS_SET = $selection
  $env:LEAF_BAKE_REQUESTS = Get-Content -Raw "$run/replay/$requests"
  Copy-Item "$run/replay/$file" "$art/tests/geometry_qa/$file"
  & $env:GODOT_BIN --path $art --resolution 640x420 --disable-vsync --fixed-fps 60 --audio-driver Dummy --script "res://tests/geometry_qa/$file"
  if ($LASTEXITCODE) {throw $name}
}
Invoke-LeafEvidenceCapture export4 capture_service_parts.gd 2dcb260efaa15a55baf1d9d64f185adb0e4e959a
Invoke-LeafEvidenceCapture items1 supplement.gd dd87ef12aae16aea5dbea6333d526601ae626c0a
Invoke-LeafEvidenceCapture planes1 capture_wall_planes.gd dd87ef12aae16aea5dbea6333d526601ae626c0a
Invoke-LeafEvidenceCapture ground1 street.gd 6c7bfe65ce4f056c683949876950524c3d7e26b8
$landed = '79660b1f3304e0dff2941016c2199bcd5f2e265d'
Invoke-LeafEvidenceCapture shirts1 appearance.gd $landed appearance shirts.json
Invoke-LeafEvidenceCapture tails1 appearance.gd $landed appearance tails.json
Copy-Item "$run/replay/asset_steam.gd" "$art/scripts/rendering/asset_steam.gd"
Copy-Item "$run/export4/steam-*.res" $art
Invoke-LeafEvidenceCapture steam steamtrial.gd $landed
```

The first four revision arguments refer to the preserved historical producer and game pairs. Use a truthful new revision if modifying them. Steam output is in the artist project root. The original shirt-only prototype ran on a7e3fc28 and tails on efd7eb5e. Use the landed appearance selector for both. Expect changed revision fields and potentially different ordering. Compare per-key pivots, dimensions, PNG digests, source replay and mask slices, never reuse offsets across files. Keep premultiplied RGBA, two-pixel gutters and original scale per entry. The archived demand is distinct from the later parts565 demand. The command transcription has not been rerun as part of closeout.

## Inactive experimental replays

The archived stage driver uses its own directory as the fixture root. Only run against the fresh staged copy above. No edits to the checked-out artist are required. The gallery uses different isolated variants as recorded below. Run serially, retain the profile guards, require exit zero and baseline True, and inspect the generated index and native frames. The original diagnostics in parts565 and the analysis snippets capture context, not additional runtime dependencies.

```powershell
Set-Location "$run/replay"
python stage.py control original roles valid1 valid2 valid3 counter
python stage.py candidate follow roles valid1
python stage.py candidate trial valid2
python stage.py candidate lower valid3
python stage.py candidate lift counter
```

The replay project scripts and synthetic reference timelines are included. The correction sources are continuity.py, trial.py, base_grip.py and service_chef.py with chef_trial.py respectively. Do not apply automatically. Existing clock experiments remain isolated in tests/service/service_clock_replay.gd and tests/service/test_clock_separation.gd. Keep the native routing crash unresolved until actionable fault evidence exists.

## Archived package receipts

- Base 263 sprites, Little-Leaf-a7e3fc28.zip SHA256 `12c2b96cdacae672ee749d8097e7850e41325cd1645da24e7db37aa3bdd6cef6`.
- Additional 31 sprites, appearance-supplement.zip SHA256 `ab71e5718b866107c637272f7ee1baca344938a2a137cea8bd9677cbc3b901fa`.
- Paired gallery, service-review.zip SHA256 `068eeb70ff7419c7a3cebff396eb96d30621acc3117612aa51b4a8c1ad201bc3`.

Performance explicitly excluded measurements overlapping 07:42:53–07:43:07 on 13 December 2026 UTC+8. The later 1f690ed8 series began after 08:04. No benchmark qualification follows from this handoff.

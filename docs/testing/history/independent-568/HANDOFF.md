# Independent handoff for [#568](https://github.com/yiyousiow000814/little-leaf/issues/568)

Keep this branch permanently as evidence only. **Do not merge it.** Its parent is the exact inactive gameplay experiment f8293d70d515035091a10a8018dd3dca720d683e. The patch is against a7e3fc28. Review [the engineering report](README.md), [timings](times.txt), [controls](controls.txt), [native service frame](live575/win-watch_planes_WLM-r/122.png) and [pressure frame](B-pressure-watch0/122.png). Refresh Main and #557 before new work. Performance owns rendering. Coordinate device time and shared files with them. Use #540 for existing follow-up.

## Resume without the original workstation

Use a fresh clone. Python 3.12+ with NumPy and Pillow suffices for offline verification. No Godot, private credentials beyond repository access, saved game, native device or historical branch merge is needed. The script checks the evidence hashes, recorded camera and service state, replay identities, comparisons and existing fault controls. Never use it to admit a new run.

```sh
git clone --single-branch --branch evidence/independent-568 https://github.com/yiyousiow000814/little-leaf.git independent
cd independent
git rev-parse HEAD^
git apply --reverse --check docs/testing/history/independent-568/candidate.patch
python -m pip install numpy pillow
python -B docs/testing/history/independent-568/check.py
```

The [original gate](gate) is from bb9a8f804c01534d2b26cc42aec193276611c893. [The corrected live gate](gate575) is from 1f690ed8aef6038006407f9d2a024be9946a2e61. Both are archived verbatim for offline checking. Use the current authoritative tools/diagnostics/asset_stage for new work. Follow [the admission protocol](gate575/INTEGRITY.md) including independent artwork review, reviewed reference digest, separate visual runs and paired.py --witnesses. Reference hashes in witnesses.json identify only these archived inputs. A matching hash alone cannot prove the art is correct. Never include setup, hidden service, baking, warmup, suppression, visual readback or faults in timings.

The dedicated pan_GEi negative control set uses live577 on the same source as live575 but a different scenario. It does not validate the optional sprite pack. The four additional Windows and Chrome zoom pairs passed compare_live and inspect on existing captures. [600 paired frame hashes](zoom-hashes.json) preserve source, camera, nonce and receipt digests without another set of bulky films. Zoom does not qualify a timed pan. The full original review packages for Windows service and the integrity controls are included. See [Foundation](https://github.com/yiyousiow000814/little-leaf/tree/13cf49f1f198efcfb660c4f442ec3880994bd831/docs/testing/history/foundation-568) for production inputs.

## Historical reproduction only

No repeat of obsolete experiments is requested. For an explicitly needed reproduction, use PowerShell from the clone root with a fresh external scratch directory and GODOT_BIN set to the absolute Godot 4.6.3 console path. Use an exclusive Windows display, RTX 3090, 1360 × 880, uncapped presentation and fixed delta 1/60. The renderer clone must contain the full history. The runner creates isolated profiles. Keep old receipts immutable. Fresh generated metadata can change source stamps, so do not combine fresh launches with archived witnesses.

```powershell
$env:PYTHONUTF8 = '1'
$env:LEAF_REPO = (Get-Location).Path
$e = Join-Path $env:LEAF_REPO 'docs/testing/history/independent-568'
$tmp = Join-Path $env:TEMP ('leaf-' + [guid]::NewGuid())
New-Item -ItemType Directory $tmp
git clone --no-checkout https://github.com/yiyousiow000814/little-leaf.git "$tmp/render"
git -C "$tmp/render" fetch origin refs/pull/557/head
git -C "$tmp/render" switch --detach 0387ab260cdeafa46d9539bf41f11095c3dffa77
$env:LEAF_STAGE = "$tmp/v2"
Push-Location "$tmp/render/tools/diagnostics/asset_stage"
python -B -c "import stage,os,pathlib; stage.stage(pathlib.Path(os.environ['LEAF_STAGE']))"
Pop-Location
Copy-Item "$e/run.py" "$tmp/run.py"
python -B "$tmp/run.py" prepare benchimport import work_claim_policy manual_ground_cleanup order_reach
python -B "$tmp/run.py" A-ordinary-0 B-ordinary-1 B-ordinary-2 A-ordinary-3 B-pressure-0 A-pressure-1 A-pressure-2 B-pressure-3
python -B "$tmp/run.py" A-ordinary-watch0 B-ordinary-watch0 A-pressure-watch0 B-pressure-watch0 B-ordinary-watch1 A-ordinary-watch1 B-pressure-watch1 A-pressure-watch1
python -B "$tmp/run.py" B-ordinary-4 A-ordinary-5 A-ordinary-6 B-ordinary-7
git -C "$tmp/render" switch --detach 1f690ed8aef6038006407f9d2a024be9946a2e61
$stage = "$tmp/render/tools/diagnostics/asset_stage/stage.py"
$pack = "$e/live575/stage/game"
python -B $stage "$tmp/wall" WLM planes_WLM WM planes_WM watch_WLM watch_planes_WLM W104Z planes_W104Z --planes "$pack/cafe_planes.bin" --steam "$pack/steam.bin"
```

The last command shows the exact live switches. Repeat with separate fresh destinations for reversed order and independent witnesses. Do not substitute captured animation or enable a default renderer. The CPU runner uses WM/WLM only and does not consume baked asset bundles. The separate fault fixture needs the matching pressure bake per the gate protocol.

## Decisions transferred to Performance

- [#562](https://github.com/yiyousiow000814/little-leaf/pull/562) e6dff4c3, [#563](https://github.com/yiyousiow000814/little-leaf/pull/563) 5090bf2c and f8293d7 are experimental. No proven complete-frame benefit. Keep #563 Draft. Preserve the [unsuccessful floor trial](history/trial.patch) separately. [Counts](history/assignment.md) use C for control, D for #563 and P for the assignment index. [Tails](history/tails.txt) retain the adverse comparisons.
- Historical 52-actor D exclusive means in ms from the 3768730 staging study were 2.553 for illustrated_cafe.live_rows, 1.576 for the rig excluding pose solve, 1.418 for illustrated_cafe.update_motion, 0.561 for directional_character_art.solve and 0.422 for street pedestrians. See game/scripts/rendering/illustrated_cafe.gd lines 483 and 383 on a7e3fc28, the staged perf_web.gd animate and stage.py extraction, and [historical counters](history/cpu.csv) from the earlier C/D study. Periodic main.gd _update_ui appeared every 13 steps. Service is inside controller time. These historical numbers are not current shipping costs.
- Character pass-through and temporary overlap are permitted. Keep 1.8 cells/s and all static obstacles, docking, contact timing, ownership and payment rules. Three coincident positions and six interpolated crossings are historical observations. Collision avoidance is closed. No added detours, reservations, body checks or alternate clock.
- **Hardware still needed** for Windows native interactive replay, input and audio lifecycle, actual Chrome GPU execution, and device-specific frame, memory, cold-start and long-session teardown checks on the next complete build. Software rendering uses an isolated software backend and does not represent a physical low-end device. Check actual low-end and mobile devices including iOS Safari on Apple hardware for device acceptance. No new Safari setup is part of this handoff. Confirm every action, contact, first frame, wall and modular join, rings, effects and furniture at the same renderer, asset digests and camera as timing. Neither 14.17 ms complete-frame P95 nor 1 ms character CPU was established.

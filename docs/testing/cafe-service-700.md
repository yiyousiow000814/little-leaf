# Café service integration review

Baseline 7083a8d4. Runtime changes from f8abe799 include the Daybook worker from
97d95210. The browser and cloud storage fix in ac01f99e accepts a purchased
record player in either inventory. The native game code is identical on
those revisions. See [music controls](../design/music-catalog-config.md)
and the [Blender source](../art-audio/blender/vinyl/README.md).

## Reproduction

Use disposable profiles, an empty café save and normal entry at 1360 × 880.
Choose Skip & open in the tutorial. Leave default staffing and rates intact.
Watch the first seating, order, cooking, plate delivery, water delivery,
eating, Daybook transaction, departure, cup recall, dirty plate pickup,
washing and the next guest. Check one customer and dish identity per job.
Compare total earned separately from the wallet, which includes wages.

| Run | Observed result |
| --- | --- |
| Godot 4.6.3 Windows Compatibility, movie mode 30 Hz | Guest 1, chair 7, one payment of 200, one wash, guest 6 seated on chair 7 |
| Single-threaded Web, Chrome 156, separate profile | Same sequence and totals, including the next guest ordering on chair 7 |

Repeat with separate copies from waiter delivery, payment in progress and
immediately after payment. Use the café pause and resume control after load.
Check that payment remains 0 until checkout and never exceeds 200 for that
guest. The native fresh-service test also exercises interrupted handoff,
order tokens, held dishes and cashier resumption. In Chrome the copied
snapshots came from revisions 15, 24 and 25 of the above run. Treat revision
numbers as observations, not stable phase identifiers.

Buy the Basic cabinet for 65 coins under Decor. Tap the artwork, pause,
resume and rotate through all four facings. Move, store and place it again.
After reload expect exactly one copy, unchanged purchase basis, no extra
playback and controls available only when placed. Reopen a prior save with
a rug on the floor or in Storage. Check removal without a balance change.

## Evidence boundaries

[First engine run](https://github.com/yiyousiow000814/little-leaf/actions/runs/50773790233)
verified all nine native archives on tree a1beec45. Its tooling preflight
failed before the current UI receipts were reconciled. The separate
`tests/rendering/test_daybook_preload.gd` probe passed 3,373 checks on
a threaded build. Web uses synchronous fallback. The script
`tests/geometry_qa/preview_record_player.gd` needs a disposable saveguard
profile, a graphical renderer, `--visual-qa --fresh-review --skip-intro
--skip-tutorial` and a writable WALL_OUT directory for snapshots.

The movies show one layout. They do not measure live frame rate or all
camera angles. Browser capture is silent. Quitting the initial desktop
movie mid-service reported an ObjectDB warning. No live customer account,
remote cloud deployment or release was used.

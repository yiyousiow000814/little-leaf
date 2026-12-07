# Desktop janitor sweep closeout

Issue #307: newly swept waste still caused a throw animation after the bin requirement was removed.

On desktop, the live service controller settles fresh guest-floor debris or standalone litter at sweep contact. A spill still needs mopping. A save already holding waste or partway through disposal keeps the existing ownership and finishes that stage once. The floor task state machine, stage numbers, manual cleanup, economy, bin ownership and non-desktop behavior remain unchanged.

## Verification

- Direct service regression covers both fresh paths, a legacy disposal reloaded at 0.70 seconds, manual idempotence and optional bins.
- Role and shared-work tests check that a desktop cleaner sweeps and mops without throwing or reblocking table work. The old held-litter and obstructed-claim roundtrips still exercise actual saved hands, clocks and ownership.
- Synthetic 0.05-second steps remove 18 disposal steps from both fresh paths. This is 0.90 seconds of a gameplay animation, not render or CPU time.
- The atlas provenance and PNGs are unchanged. Stock and fixed native framebuffer captures remain an independent gate.

[Workflow diagram](janitor-cleanup.mmd) · [Comparison workbook](janitor-cleanup.xlsx)

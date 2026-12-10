# Historical evidence directory

Historical review notes, test evidence and source-recovery records. Statements about versions, candidate status and test results describe the work at the time; use the [development guide](../../development/README.md) for current instructions.

- [Source recovery and original checksums](../../development/history/repository-notes.md) · [manifest](../../development/history/SOURCE_MANIFEST.json)
- Feature folders retain the original fix notes and their evidence files
- The [art/audio history](../../art-audio/README.md) contains the original HUD and cancel-button reviews

## Historical design and source studies

- [0.1.11 approval provenance](../../design/history/design-011-approved-plan.md): original agreed directions and dated implementation assumptions. Use the [roadmap](../../roadmap.md) for current state and the current design contracts linked from the developer guide.
- [Chair contact study](../../art-audio/history/chair-ground-contact.md), [cleaning CPU study](cleaning-performance-010.md), [previous camera-range request](../../art-audio/history/shared-play-camera-range.md), [fresh arrival review](fresh-arrival-review.md).
- [Environment source history](../../art-audio/history/environment-010-source-history.md), [environment slice](../../art-audio/history/environment-010.md) and its unchanged [capture evidence](../../art-audio/history/environment-010).

- [Original10a/11 coverage index](10a-011-pr-coverage.md) retains all76 original review homes and integration/count rules.

## October 10a/11 implementation PR coverage

- [Coordinator CI confirmation](010a-coordinator-ci-confirmation-2026-10-10.md#october-10a-coordinator-ci-confirmation) records the exact source and CI scope.
- The original [branching decision and PR reconciliation](https://github.com/yiyousiow000814/little-leaf/blob/b5e21e919142f902cfcc66feaf8d0cad43611228/docs/roadmap.md#latest-explicit-workflow-decision-one-principal-pr-per-related-item) and [implementation coverage inventory](https://github.com/yiyousiow000814/little-leaf/blob/b5e21e919142f902cfcc66feaf8d0cad43611228/docs/roadmap.md#required-10a11-implementation-pr-coverage) preserve the October PR statuses, ownership and evidence. Use the [current roadmap](../../roadmap.md#current-state) for maintained status.

## October 10a candidate draft records

The rows below are the original pre-merge records of [PR #123](https://github.com/yiyousiow000814/little-leaf/pull/123), [PR #124](https://github.com/yiyousiow000814/little-leaf/pull/124) and [PR #128](https://github.com/yiyousiow000814/little-leaf/pull/128), all verified merged. Their recorded requirements, observations and owner constraints remain evidence; merge does not establish hosted, device, performance or release acceptance. The original closing paragraph below describes [the full four-row snapshot](https://github.com/yiyousiow000814/little-leaf/blob/a0ac04860377aa881d538946827d344ada1dabf4/docs/roadmap.md#L1052-L1061); the still-open #126 remains in the [roadmap subsection](../../roadmap.md#player-facing-additions-staged-on10a-base113--each-separate-from-the76-outcome11-list).

| Player-facing candidate change | Principal implementation PR | Verified status / source | Remaining acceptance |
| --- | --- | --- | --- |
| Square64x64 overview and correct minimum zoom/panning; dependable overview input | [#123](https://github.com/yiyousiow000814/little-leaf/pull/123) | Open draft based on113; last reported head64055b7;215 browser input checks reported | Atlas/production art parity and exact integrated native/Web overview acceptance; not released |
| itch local/account entry, with Google account shell opened in a new tab | [#124](https://github.com/yiyousiow000814/little-leaf/pull/124) | Open draft based on113; latest headcd28a9c; shell/account handoff candidate, no automatic save migration | Actual hosted sign-in/recovery/user-flow acceptance; preserve local saves and explicitly decide migration; not released |
| Smoother rendering through two related optimizations while preserving identical pixels | [#128](https://github.com/yiyousiow000814/little-leaf/pull/128) | Open draft based on113; latest head833e3d5; owner reports1232 vs1394 draw calls and pixel-identical output; both related optimizations in one PR | USER-OWNED from02:45UTC; combined timing UNMEASURED; await user result, no assistant implementation/measurements;60/120FPS unpassed; not released |

These four are open implementation drafts, not absent PR coverage and not separate completed milestones. Their release allocation remains explicitly coordinated; listing their10a dependency does not silently approve all four as released10a scope. Firebase-related skipped CI stages must be called skipped, never passed. Main/document merges cannot substitute for their runtime exact-head acceptance.

## Historical integration and ownership records

- [CrazyGames slice](../../release/history/crazygames-split-ledger.md), [performance extraction](../../development/history/performance-split-ledger.md), [release metadata ownership](../../release/history/split-draft-ownership.md), [QA ownership](../../development/history/split-qa-ownership.md).
- [0.1.10a overlay provenance](../../release/history/010a-release-overlay-provenance.json) retains the original file hashes and source paths; it is not a current-tree manifest.

Paths in recorded commands and JSON are relative to the repository or original capture environment. The manifest describes the original published source, not the current tree.

The retained `docs/testing/litter-remnants-visibility/` and `docs/testing/role-boundaries/` placeholders provide the output locations used by the QA scripts.

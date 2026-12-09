# Preserved 0.1.11 integration readiness audit

This is the unchanged historical audit previously embedded in the [roadmap](https://github.com/yiyousiow000814/little-leaf/blob/7eaa4fb8398366b437662b62ec99f829e8102397/docs/roadmap.md#L2725-L2844). Its PR states, gate results and integration advice are observations for the sources recorded below, not current status. For the maintained plan, use [current scope and acceptance](../../roadmap.md#current-state).

## Little Leaf 0.1.11 integration readiness audit

Not ready for integrated acceptance or release. The editor and pickup candidates have successful exact-head CI, but the requested 76 outcomes are not 76 implemented features. The acceptance PRs do not add runtime code. This report is read-only integration advice; no branches were merged, no PRs or active owner files edited, and no game/profile/browser/Firebase access occurred.

### Most urgent findings

1. Preserve the released baseline, not a historical candidate tree. #91/#94/#100/#103/#104/#106 share release merge base 8ddd464f30149a5868423defa9c05898131fced9. Released b8b80ee additionally contains b7394d4 (#82 bin-free janitor cleanup), e579fd6 (#87 tutorial Next explanations), f30200e (#86 account/status Settings), and release docs. Candidate snapshots therefore omit those release changes. Copying a whole candidate tree or applying its full difference against release would undo them. A proper ancestry-aware merge would normally retain release-only commits; this audit did not perform or certify a merge. The narrower dependency-relative deltas are the integration units below.

2. Stacked changes must appear once. #106 contains #103 and #91; #100/#103/#104 contain #91. #91 contains grounded-stove work 340e2b3, 10be07b, 7c09163 and cabinet commits. Do not add #85/#91 again through another stack or replay #103 when taking #106's full branch. #94 is an alternative scale study with shared stove ancestry, not a required dependency or approved default.

3. Pickup has a concrete release-context conflict. #104's _service_target hunk was written without #82's local floor_disposal branch. Integrating pickup must retain that release branch, generation/token invalidation, role-safe cleanup, bin-independent disposal and test_direct_janitor_cleanup.gd. The direct pickup codec adds station-slot duplicate rejection; preserve existing legacy-counter ownership and all old readers. Its fresh counter removal is separate from trash-bin removal.

4. Historical door normalization is still missing. #103 makes new doors width 1.0 and accepts historical .76 doors without changing them. Width-compatible parsing is not a migration. Moving/selling shell walls adds removed-segment tombstones and payment provenance; all save consumers must accept those states before release. Door/missing-wall/unowned-land routing needs integrated tests after active routing arrives.

5. Reception and eight-direction routing are contracts in this PR set. cafe_outside_queue.gd implements existing outside FIFO, not enter-first reception. cafe_model.gd still declares four cardinal directions. #112's 50 cases are a plan. Frozen active-owner source/tests must supply reception, corner cutting guards, soft avoidance, endpoint ownership and persistence evidence.

6. UI and exterior gaps are real code gaps. Current Settings uses Inbox, Help & Updates and a separate Log entry; its Close control is a button. Distinct Updates/Help ordering, Log-in-Help, X-close and full sign-in centering are not implemented by #120. The audit confirms static draw_bus(a,BUS_POSITION) remains in #106; vehicle hiding does not add trips or lane behavior. #106 explicitly excludes a separate Settings commit. Requested seam/bench/sign/curb refinements lack a source delta in the audited set.

7. Furniture/character studies are not blanket approval. #93 is a standard document. #94's 1.40 rabbit height 100.8 exceeds a 97-unit door and has no approved ratio. #100 exact-head Web and paired-render workflows both failed with Invalid polygon data, triangulation failed; treat this as a production rendering blocker. Its head/flower delta adds rounded polygons, but the exact offending polygon remains unproven. #91 failed on inconclusive OCR for Door; the later #103/#104/#106 OCR fix and their successful Web gates are relevant successor evidence. #94's export guard rejected previous evidence containing failure/engine errors; the underlying suite remains unverified. Existing sink action/geometry tests do not establish native/browser rim, hand and plate occlusion across a full wash cycle. Preserve the original isometric art and no-chair-ground-shadow direction.

### Minimal safe integration sequence

This is a proposed sequence for a later authorized integrator, not work performed here.

1. Start from released b8b80eea57ac3cb141cb5c771b375207a284436a in a disposable integration checkout. Pin HEAD/tree and freeze the #82/#87/#86 behavior assertions first. Do not integrate separate save/startup #101/#113 or diagnostics #115/#116 as incidental 0.1.11 dependencies. Keep #114 audio paused.

2. Review/port the shared stove + #91 cabinet delta once, relative to 8ddd464, retaining all release-owned files. Resolve the integration-runner registration collision by taking the union of suites; never replace it with the historical runner that drops direct_janitor_cleanup or cloud_settings. Before broader work, run targeted cabinet/stove/sink/contact and released cleanup tests. #91's historical Web failure can be superseded only by an accepted new exact-source combined result, not ignored.

3. Port #103's delta relative to #91 (104bcf1..fc3e584), including transaction/paint scripts, IDs and narrow QA repairs. Verify removed-shell tombstones, paid/refund provenance, old .76 door fixtures, original/purchased Move/Sell and atomic stale/cancel/no-partial-payment cases. Retain released tutorial Next and cloud status/account controls unchanged.

4. Port #106's delta relative to #103 (fc3e584..0669d2c). This avoids reapplying the editor or cabinet stack. Verify three floor materials, continuous perimeter, selected-card resize and actual quantity/coin/Cancel ink centering. #106's inherited editor capture success does not by itself reproduce its dedicated optical measurements.

5. Port #104's delta relative to #91 (104bcf1..ae7ca9a). Resolve shared cafe_model.gd, illustrated_cafe.gd, runner and wall/OCR fixtures against the current integrated source. Keep released _service_target floor-disposal handling while adding ChefPickup. Deduplicate the identical PR99 OCR changes already supplied by #103. Confirm old reserved counter handoffs finish, one output slot/owner per stove, blocked paths retain dishes, pause clocks stop, chefs yield, stored output locks furniture and owned counter resale value survives.

6. Defer optional #100 head/flower work until its failed production capture and Web tutorial gate are resolved; if selected, add only 104bcf1..aea0742, not its cabinet ancestors. Do not turn #94 into a default scale. Character/staff/outfit/shoes owner changes and broader shared-depth acceptance must be reviewed together at fixed world contacts.

7. Obtain active-owner frozen results through the parent for staff UI, customer outfits, shoes, eight-direction routing/reception and square 64×64 overview. Establish coordinated codec/readers and fixture ordering before adding their deltas. Add missing fresh-bin, Settings and bus/art work as separate scoped candidates, not as assumed effects of acceptance documents.

8. Only after resolved source composition, run one focused synthetic integrated matrix: released cleanup/tutorial/account/save recovery, old/new wall provenance, edit/pickup/routing interaction, service/dishwashing, native/Firebase/Web/CrazyGames serialization and browser compatibility. Then capture production native/browser frames at relevant rotations and viewports. Actual FPS and hosted sign-in/hidden-page/camera acceptance remain separate owner gates. The historical general pause has expired. Only PR114 music QA remains paused; FPS128 is exclusively user-owned. Other authorized work continues with symptom-specific checks, never blanket diagnostics.

### Focused verification and limitations

This historical audit performed no engine/browser tests, exports, renders or FPS sampling. Its evidence establishes pinned-source code/test presence, ancestry and narrow applicability findings, not combined runtime acceptance. Use the developer instructions for disposable generated profiles; engine checks, browser storage and rendered evidence are separate.

Patch applicability checks use git apply --cached --check against the untouched released index; they do not apply changes. #91/#100/#103 fail only at runner registration on that baseline. #104 additionally requires the cabinet dependency and conflicts at released service-target context; #106 requires #103's new files and context. #94 applies as a patch but remains an unaccepted opt-in study. These are direct-baseline checks, not a simulated composed merge. File overlap lists flag review surfaces, not proven textual merge conflicts. Earlier working-tree checks were affected by Windows newline conversion and are superseded by the LF-patch index checks.

The report references tests present in source, with remote exact-head workflow results listed below. Passing tests on separate heads do not accept the combined tree. CI success is independently fetched; visual-inspection assertions and local pixel/check counts in PR bodies remain owner-reported, and this audit did not download or inspect those PNGs.

Active owners provide frozen source and evidence through the integration coordinator. Confirm ownership before implementation; do not duplicate work or edit an active owner checkout.

### Exact PR inventory

| PR | Head / tree | Delta base | Ancestors already included | Runtime? |
| --- | --- | --- | --- | --- |
| [#91](https://github.com/yiyousiow000814/little-leaf/pull/91) | 104bcf116745f6496ca4dfb4853bc6b9e7f240a7<br>049fb510b386f5504d7070061284fed612b0bd15 | 8ddd464f30149a5868423defa9c05898131fced9 | none from requested inventory | implementation/study |
| [#93](https://github.com/yiyousiow000814/little-leaf/pull/93) | 196f20a48240687de4da9d84cdd4ca32f6a58ca1<br>0a6869e50d883d6b7a6a25a1c6eda17106565022 | f30200e6979eda549d6d925300bc40c347a42e48 | none from requested inventory | documentation only |
| [#94](https://github.com/yiyousiow000814/little-leaf/pull/94) | a473ff69818b789642f091594d283f122a8734f5<br>bc883595bcc30bb61f859578569bd8225b5ba008 | 8ddd464f30149a5868423defa9c05898131fced9 | none from requested inventory | implementation/study |
| [#100](https://github.com/yiyousiow000814/little-leaf/pull/100) | aea07424f55a996003e9230b098615392af65114<br>e6d4447f6da632b8d50526b0ba7f435d6266b8c3 | 104bcf116745f6496ca4dfb4853bc6b9e7f240a7 | #91 | implementation/study |
| [#103](https://github.com/yiyousiow000814/little-leaf/pull/103) | fc3e584b08b25de48503bc64d17d17778af13d41<br>fa225e085c74f66161a1444e7e51713fcd734406 | 104bcf116745f6496ca4dfb4853bc6b9e7f240a7 | #91 | implementation/study |
| [#104](https://github.com/yiyousiow000814/little-leaf/pull/104) | ae7ca9aeaf7ecde707494276682950d55dcb1ced<br>f1a31126631f765c7b0d79688ac4b8193983d4cd | 104bcf116745f6496ca4dfb4853bc6b9e7f240a7 | #91 | implementation/study |
| [#106](https://github.com/yiyousiow000814/little-leaf/pull/106) | 0669d2ca54007c03595ecfc1e72d360ab9103b15<br>c68b43917f026255c41753e1e29e5bb400284446 | fc3e584b08b25de48503bc64d17d17778af13d41 | #91, #103 | implementation/study |
| [#112](https://github.com/yiyousiow000814/little-leaf/pull/112) | 8114fc32845ba7c4f4b34a98c1ffc1a3640880fc<br>fd6ba7d998735f463bd7488be8bd458d54f58e60 | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |
| [#117](https://github.com/yiyousiow000814/little-leaf/pull/117) | a0737ee935d1d6b1351c7d441e8cb15d6990371d<br>31d1f55566806605ae68f6274b71c4a9d036bb00 | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |
| [#118](https://github.com/yiyousiow000814/little-leaf/pull/118) | 97f5891e25c527b46c5b1023ec86e98275366a35<br>58b62989a28ab09efec786ce4f5ffafc10483ade | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |
| [#119](https://github.com/yiyousiow000814/little-leaf/pull/119) | a452e2fbe37c7373c7e43e79b8ee74ba1a3e1605<br>a06773739dedaf8cb18f870494a54a5a7780e9c1 | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |
| [#120](https://github.com/yiyousiow000814/little-leaf/pull/120) | 06e45438118aa6ac831c0da3b43581cf7fc69598<br>c6068b54b28074705d1ee4a2089583011900fe4a | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |
| [#121](https://github.com/yiyousiow000814/little-leaf/pull/121) | ebd62db4f070f059ae2a28cfd9c066e123e85d69<br>db4cca8f3fb4c6da97054fbba6827c4e15410d3a | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |
| [#122](https://github.com/yiyousiow000814/little-leaf/pull/122) | ef3d76af11f3dd9a4d8cedfda1c4a7eec145be92<br>54a488b04bad4a2b863f464d572ea5db97b16ff1 | b8b80eea57ac3cb141cb5c771b375207a284436a | none from requested inventory | documentation only |

Historical dependency-relative commit sequences and applicability findings are recorded below with pinned public source links. Passing historical or independent branches does not accept a composed release.

### Exact-head remote CI

| PR | Workflow | Terminal status | Evidence |
| --- | --- | --- | --- |
| #91 | Check and build Web | completed: failure | [run 37887734330](https://github.com/yiyousiow000814/little-leaf/actions/runs/37887734330) |
| #91 | Modular cabinet paired visuals | completed: success | [run 37887734077](https://github.com/yiyousiow000814/little-leaf/actions/runs/37887734077) |
| #94 | Check and build Web | completed: failure | [run 37880986781](https://github.com/yiyousiow000814/little-leaf/actions/runs/37880986781) |
| #94 | Whole character scale study | completed: success | [run 37880986654](https://github.com/yiyousiow000814/little-leaf/actions/runs/37880986654) |
| #100 | Check and build Web | completed: failure | [run 37891355290](https://github.com/yiyousiow000814/little-leaf/actions/runs/37891355290) |
| #100 | Head and flower paired visuals | completed: failure | [run 37891355111](https://github.com/yiyousiow000814/little-leaf/actions/runs/37891355111) |
| #103 | Check and build Web | completed: success | [run 37895673201](https://github.com/yiyousiow000814/little-leaf/actions/runs/37895673201) |
| #103 | Editor acceptance native visuals | completed: success | [run 37895672810](https://github.com/yiyousiow000814/little-leaf/actions/runs/37895672810) |
| #104 | Modular cabinet paired visuals | completed: skipped | [run 37905976225](https://github.com/yiyousiow000814/little-leaf/actions/runs/37905976225) |
| #104 | Chef pickup production visuals | completed: success | [run 37905976275](https://github.com/yiyousiow000814/little-leaf/actions/runs/37905976275) |
| #104 | Check and build Web | completed: success | [run 37905976643](https://github.com/yiyousiow000814/little-leaf/actions/runs/37905976643) |
| #106 | Editor acceptance native visuals | completed: success | [run 37901688769](https://github.com/yiyousiow000814/little-leaf/actions/runs/37901688769) |
| #106 | Check and build Web | completed: success | [run 37901689348](https://github.com/yiyousiow000814/little-leaf/actions/runs/37901689348) |

Failed steps (exact cause remains in retained logs):

- [37887734330](https://github.com/yiyousiow000814/little-leaf/actions/runs/37887734330): web / build: Verify actual old and new Web save compatibility

- [37880986781](https://github.com/yiyousiow000814/little-leaf/actions/runs/37880986781): web / build: Export exact source and verify packed resources

- [37891355290](https://github.com/yiyousiow000814/little-leaf/actions/runs/37891355290): web / build: Verify fresh tutorial and natural first payment in ordinary Web

- [37891355111](https://github.com/yiyousiow000814/little-leaf/actions/runs/37891355111): capture: Render paired exact-source generated scenes

### Shared integration surfaces

- 103/104: scripts/cafe_model.gd, scripts/illustrated_cafe.gd, tests/run_integration_candidate.py, tests/wall_compatibility_layout.gd, tests/wall_compatibility_ocr_test.js

- 104/106: scripts/illustrated_cafe.gd, tests/run_integration_candidate.py

- 100/103: scripts/illustrated_cafe.gd, tests/run_integration_candidate.py

- 100/104: scripts/directional_character_art.gd, scripts/illustrated_cafe.gd, tests/run_integration_candidate.py

- 100/106: scripts/illustrated_cafe.gd, tests/run_integration_candidate.py

- release/91: tests/run_integration_candidate.py

### Product checklist and evidence

PART IV contains all76 outcomes and their pinned source/test/visual evidence. Historical source-bound audit group counts:9/7/6/7/3/11/5/5/5/3/7/8. No separate CSV or private artifact is required to navigate the product checklist.

The four #121 gates are outside 76: actual hosted itch Google sign-in; ownership-safe hidden-page progress excluding closed-page catch-up; measured 60/120 FPS; square 64×64 overview/minimum zoom/pan bounds. None is accepted by this audit. Their active owner results must bind source, fixtures and actual surface evidence.

This historical audit did no merge and certifies no composed release. Main93a4221 includes merged contracts only. Before integrating, pin current source, preserve release-only commits, consolidate related PR stacks once, retain floor-disposal and old readers, union test registration, then run focused synthetic interactions before production visual/Web/hardware acceptance.

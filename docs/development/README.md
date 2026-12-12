# Development

See [Geometry QA](geometry-qa.md) for the offline geometry checks and coverage ledger.

## Roadmap and documentation

Codex contributors start with the root [AGENTS.md](../../AGENTS.md); it links this guide without duplicating the detailed instructions.

The [roadmap](../roadmap.md#current-state) is the single canonical editing home for product scope, dependencies and status. Read its current-state section before consulting historical evidence. Library master v3 remains a historical snapshot and has not been synchronized to the merged repository roadmap; a refreshed document export is a separate requested action, not another editable plan.

This page contains developer instructions and the technical reference directory. Feature contracts describe their stated source/date; they do not maintain competing release status. The [archive](../testing/history/README.md) preserves historical approvals, failed evidence and source recovery.

## Run

Open `game/project.godot` in the [pinned Godot version](../../tools/ci/toolchain.json) and press **F5**. The project already selects **GL Compatibility**; leave that setting unchanged. From the repository root, `godot --path game` also starts the game.

Normal play reads and writes local saves. Use a separate profile and copied saves for experiments.

## Test

The [CI verification and efficiency record](ci-verification-backlog.md) covers platform QA, Atlas parity, the music-panel benchmark, Main timing and retired diagnostics.

With Python 3 and the [pinned Godot version](../../tools/ci/toolchain.json) on Linux or macOS:

```sh
python3 tests/run_integration_candidate.py --help
```

Choose the smallest suite that observes the affected behavior. Adapt the [focused engine example](../../tests/README.md#verification) to that suite ID and a fresh disposable output directory. Set `GODOT_BIN` if the executable is not named `godot`, and use `python` instead of `python3` where it is the Python 3 command.

Deeper diagnostics must answer a specific symptom or hypothesis; deeper does not mean enabling every test, profiler or recording. Expand only for a failure, dependency interaction or unresolved concern. Preserve important save-integrity checks and follow required release gates separately. Once relevant checks pass, continue the task instead of blanket reruns.

The runner uses a disposable project and generated saves. It checks engine behavior, not browser storage or rendered visuals.

The [verification entrypoint](../../tests/README.md) separates regression checks,
tooling guards, fixtures and manual diagnostics. The [CI command guide](../../tools/README.md)
classifies recurring checks, on-demand tools and historical investigations.

Follow the [character presentation plan](../roadmap.md#character-and-music-presentation-plan) for current character and wardrobe scope. Preserve the original 2D isometric game presentation. Candidate clothing code and tests do not substitute for source-bound visual evidence or approval of actual game pixels. Coordinate active owners through the integration lead. FPS PR128 follows the latest user-authorized closeout scope in the [canonical roadmap](../roadmap.md#current-state); do not start competing FPS experiments. Apply the [rendering/performance contract](../testing/rendering-performance.md) during feature design and verification.

## Build

For automated builds and publishing, see [GitHub Web builds and releases](../release/README.md).

Run the [checked Web exporter](../../tools/build/build_web.py) from the repository root. It verifies the toolchain receipt, exact-source engine report and license notices, and builds in a disposable project. See the release guide for the matching non-threaded template, `GODOT_TEMPLATE` and receipt setup.

```sh
python3 tests/run_integration_candidate.py --output /tmp/little-leaf-engine-evidence
python3 tools/build/build_web.py --output /tmp/little-leaf-web-build --test-report /tmp/little-leaf-engine-evidence/summary.json
```

Serve the exported folder over HTTP to test it. Keep the license notice, custom HTML shell and export include/exclude rules.

## Repository boundaries

- `game/`: Godot project, scene, export presets, scripts, assets, data and shaders. Gameplay/UI/rendering and engine-side adapters stay under `game/scripts/`; Script UIDs remain stable; update runtime and preload consumers atomically when resource paths move. Keep game rules independent of publishing tools; route platform-specific behavior through the existing adapters.
- `platform/web/`: browser shells and JavaScript storage/platform bridges. Keep browser persistence and SDK integration here rather than in release scripts.
- `tests/`: repeatable regression suites and browser harnesses; `tooling/` holds CI contracts, `fixtures/` holds synthetic source-bound inputs, and `diagnostics/` holds reusable captures, audits and profiling helpers. State whether a check covers engine behavior, browser behavior, or rendered output. Generated screenshots, traces, logs, exports and disposable profiles belong in ignored output directories.
- `tools/`: build, validation, release-metadata, and publishing helpers. Build/test success is separate from permission to publish.
- `.github/workflows/`: orchestration of checks, builds, GitHub Releases, and platform publication. Keep release creation and platform deployment as distinct operations.
- `docs/`: this developer guide, one roadmap, release guidance and licenses. `design/`, `development/`, `art-audio/`, `testing/` and `release/` group guidance by reader purpose. Each area keeps its dated evidence in `history/`; the roadmap alone maintains current product status. Keep current roadmap status in one place.
- `assets/`, `shaders/` and `data/`: preserve source/import identity, licensing and release metadata; documentation cleanup does not relocate runtime resources.
- `platform/firebase/`: rules and emulator contracts; use synthetic fixtures, never player data or live rules without separate authorization.

## Code-health review

Review touched code while editing and perform a focused code-health review at each small-version closeout. Record the inspected scope, confirmed findings, related PRs and remaining gaps; this checklist requires a review, not an automatic scheduled run.

- Keep names and control flow readable, responsibilities coherent, and shared semantic UI styles consistent. Separate actual bug fixes from cleanup so each change's behavior is reviewable.
- Look for dead or obsolete code, duplication and layers of patches. Prefer removing or simplifying them before adding another path or compatibility layer.
- Check excessive defensive code and scattered hardcoded policy. Keep meaningful save/security guards; share configuration or functions only where callers truly express the same rule.
- Identify real extension needs. Reuse existing boundaries and justified shared functions instead of speculative abstractions or frameworks.
- Check per-frame cost, retained memory, resource ownership and cache invalidation against the existing performance and memory contracts; preserve actual rendered behavior.
- Target net deletion across the complete cleanup diff, including tests and helpers. Do not use code golf, drop required behavior or add a large test/helper framework to claim a small cleanup.
- Preserve player saves, assets, imports, licenses and active owner boundaries. Use the minimum relevant existing targeted checks and source-bound visual evidence where affected; required release gates still apply.

Focused0.1.11 cleanup review covered the canonical suite resolver, family resource consumers, shared native runner and CI/build/release/qualification/diagnostic imports. [PR201](https://github.com/yiyousiow000814/little-leaf/pull/201) removed170 production lines by sharing the two native flows while retaining both14-line CLI wrappers and ten mock scenarios. The existing HUD dead-branch cleanup remains in [PR180](https://github.com/yiyousiow000814/little-leaf/pull/180). Renderer callback-state readability and UI child/theme/error contracts stay with their existing owners. Current service steps and historical codec job/payment validation require separate save-version-aware review before sharing policy. Current merge/check status belongs only in the [roadmap](../roadmap.md#current-state); stable CLI orchestrators, the canonical runner and source resolver remain entrypoints.

Open or update one coherent PR for each confirmed related finding. Reviewed cleanup, organization and optimization may merge under explicit user authority; gameplay and artwork acceptance remain separate. Report actual verification, merge and release inclusion independently.

## Branch and review hygiene

Run the [local preflight](../../tools/README.md#local-preflight-before-opening-a-pr)
before opening a PR and record its result in the PR body.

Keep each work branch tied to a focused PR. State its purpose, base, scope, validation, and any dependent PRs. Retire completed or superseded branches after their source and useful evidence are durably preserved.

Temporary QA stays local by default. If CI requires a remote ref, record its owner, purpose, exact tip, corresponding PR and retirement condition. Retire it after validation once its source and evidence are independently recoverable and no active run or branch-name consumer needs it. Preserve genuine changes in the corresponding principal PR; do not create empty or duplicate PRs merely to account for a diagnostic ref.

One coherent related feature/change uses one principal PR, including its code, tests and fixes. Do not open successor experiment PRs for the same feature. Audit and consolidate existing overlaps with history and evidence preserved; include each dependency-relative delta once. Historical PR links are evidence, not additional completed features.

A temporary integration or preview branch with meaningful implementation changes needs a clearly marked tracking draft with pinned source references and an explicit retirement plan. It does not replace separately reviewed feature or platform PRs, and must not become a bundled merge shortcut.

Keep runtime changes, platform integration, test-only repairs, and deployment changes independently reviewable. Prefer a small documentation update to an unrelated cleanup or file move. Preserve asset inputs, history, and recovery evidence before removing obsolete material.

At task closeout, enumerate every remote branch page and every open, closed and merged PR page. Record each branch's exact tip, PR/dependencies and disposition. Resolve refs without a PR by preserving useful approved work once in the corresponding coherent Draft, or retiring obsolete refs after full-history backup and independent restored commit/tree verification. Check actual named dependencies and active edits/runs; ancestry alone does not require a remote branch name. Protect main, platform refs, active work and dirty local checkouts. Immediately before retirement, recheck the remote tip and named consumers; retire only the verified unchanged ref within explicit user-authorized scope. For a blocked retirement, record the exact ref/tip, owner, consumer, blocker and next action, then finish reconciliation when the blocker clears.

## Project files

Keep asset inputs, `.import` settings and script `.uid` files tracked. Some fonts and HUD assets use `importer="keep"`; preserve those settings. Generated `.godot/` files, exports and player saves stay out of Git.

See [assets and licenses](../art-audio/README.md) before reusing or distributing content. Older review notes and recovery records are in the [archive](../testing/history/README.md).

## Technical references

### Gameplay, service and persistence

- [Dishwashing](dishwashing.md), [meal patience](single-guest-patience.md), [stove work-space reservations](stove-work-reservation.md).
- [Outside FIFO queue](outside-queue.md), [parking](parking.md), [street pedestrians](street-pedestrians.md).
- [Baseline economy](economy-019.md), [furniture refunds](decoration-refund-010.md), [Build refunds](decoration-build-refund-010.md). Furniture and Build transaction semantics are distinct; neither document replaces the other.
- [Save diagnostics/recovery](save-log.md), [retained diagnostic eligibility](retained-cloud-diagnostic.md).

### Character, routing and building contracts

- [Character authoring/accessory contract](../design/cute-staff-accessories-011.md), [routing design](../design/rc-inspired-routing-011.md), [routing QA cases](../testing/rc-inspired-routing-011-qa.md).
- [Starter wall design](../design/starter-wall-grid-segments.md), [implementation review](../design/starter-wall-implementation-review.md).
- Scoped acceptance: [characters/wardrobes](../testing/acceptance/011-characters-wardrobes.md), [furniture/depth](../testing/acceptance/011-furniture-depth.md), [land/reception/routing](../testing/acceptance/011-land-reception-routing.md), [street/starter/interface](../testing/acceptance/011-street-starter-interface.md), [four separate gates](../testing/acceptance/10a-011-additional-gates.md).

### Startup, browser and publication

- [Branded startup](branded-startup-010.md), [Welcome entry motion](entry-motion-010.md).
- [Fresh tutorial browser gate](../testing/fresh-tutorial-browser-gate.md), [wall-save browser compatibility](../testing/wall-web-compatibility.md), [CrazyGames adapter/export contract](../release/crazygames-variant.md).
- [Trusted itch preview](../release/itch-trusted-preview-candidate.md): preparation and identity restrictions; preview is not deployed or hosted-accepted.
- [Interactive tutorial](../testing/interactive-tutorial.md), [compensation Inbox](../testing/compensation-inbox.md), [builds/releases](../release/README.md), [assets/licenses](../art-audio/README.md).

## Maintaining the documentation

Keep every unique requirement in the roadmap or a clearly linked technical contract. Before removing duplication, check inbound links, workflows/export manifests, runtime resource readers, QA output paths and private recovery dependencies. Move one coherent set at a time, preserve historical source/failed evidence, and update links atomically. Do not move runtime folders or shipped notices for cosmetic tidiness. Generated profiles, private reference images, account data and operational handoffs stay outside public documentation.

QA output placeholders live under `docs/testing/litter-remnants-visibility/` and `docs/testing/role-boundaries/`. Build/export notices live under `docs/art-audio/third-party/`; update their executable consumers atomically when moving them.

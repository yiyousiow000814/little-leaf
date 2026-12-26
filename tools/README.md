# CI commands and contracts

Start with `.github/workflows/ci.yml` for ordinary validation. It calls
`build-web.yml`, which owns the full native/export/browser save gates. Select
deeper diagnostics only for the symptom being investigated; the table below is
an inventory, not a checklist to run after every edit.

## Local preflight before opening a PR

From the repository root in a full Git checkout, run:

```sh
python3 tools/ci/preflight.py
```

Have Python 3.11 or newer, Git, Bash, Node.js and GNU `timeout` (from
coreutils) on `PATH`, and install PyYAML for the Python interpreter running
the command.

On macOS, [install GNU coreutils with Homebrew](https://formulae.brew.sh/formula/coreutils)
(`brew install coreutils`). If only `gtimeout` is on `PATH`, expose the
unprefixed command for this invocation without changing your shell settings:

```sh
PATH="$(brew --prefix coreutils)/libexec/gnubin:$PATH" python3 tools/ci/preflight.py
```

On Windows, use a Linux shell such as Ubuntu under
[WSL](https://learn.microsoft.com/en-us/windows/wsl/install) for full local
preflight coverage. Native Windows `timeout.exe` is not GNU `timeout` and
does not satisfy the Linux shell check.

The [preflight script](ci/preflight.py) runs the same fast checks as ordinary CI.
It prints `Preflight passed` and exits 0 after every check succeeds. A missing
tool, missing checkout data or failed check exits nonzero. A downloaded archive
without Git metadata or a sparse checkout missing tracked files is blocked.
Use a full checkout or record the preflight as blocked if one is unavailable.

The fast checks cover source and tooling contracts. Engine, export, browser
and release qualification have separate gates. The `--release` option remains
available for focused release diagnostics. The ordinary command already
includes those tooling contracts.

Keep failures at the boundary they identify: API run/attempt views and fetched
main history are coordinator contracts; a changed atlas source closure still
needs fresh canonical RGBA evidence before manifest updates. Do not bypass the
guard or rerun an old workflow to pick up a source fix. Keep regression coverage
with the fix; a reminder-only skill or installed Git hook is not a substitute.

Only this README and `.gdignore` remain at the tools root. The latter keeps the
tooling tree excluded from Godot resource scanning. Build, CI, qualification,
diagnostic and release implementations live in their existing packages; direct
CLI commands remain callable from the repository root or another directory.

## Ordinary PR scope

[The scope checker](ci/pr_ci_scope.py) classifies the exact clean PR merge diff, not the filename extension alone. Regular-file additions or modifications to root `README.md` and eligible `docs/**/*.md` can use the lightweight route; `AGENTS.md`, `tools/README.md`, and `docs/art-audio/third-party/` cannot. A deletion, rename, or unrecognized scope falls back to full validation. Main pushes are not lightweight PRs.

Both routes run the ordinary preflight. On the lightweight route it runs in the guard and the heavy jobs are skipped; the gate produces no build artifact or release qualification. A full ordinary PR runs preflight in a separate job and requires the matching evidence before export. See [the reusable workflow](../.github/workflows/build-web.yml) for the actual gates.

### Historical client in ordinary CI

[Historical native evidence](ci/historical_native.py) covers the 42 native test processes from wall-format-1 client `9110ebd9` only. Main pushes can populate the weekly cache after an exact match. Ordinary PRs can read it. Every fresh qualification, release and manual dispatch runs the original suite. Cache transfer failure, non-exact key, unknown digest, excess files or a changed toolchain force a new test run. Each attempt still exports from the pinned source, runs the packed smoke, generates the layout and executes both browser cases with the current game. Workflow permissions remain unchanged.

The verifier hashes every file name and payload in the old engine directory, normalizing only process durations and the isolated profile nonce. The two accepted fingerprints came from successful main runs [51380228257](https://github.com/yiyousiow000814/little-leaf/actions/runs/51380228257) (artifact 17683477768, SHA-256 `2a90f87323b460fc5082e0b7a5ee051989cf63369f4c42fe622e5fa936747b34`) and [51459296977](https://github.com/yiyousiow000814/little-leaf/actions/runs/51459296977) (artifact 17716336192, SHA-256 `8e22087e59ebe1f30107651dc7b2868a4ef01e4e88fc56606a2541b6eb96b01a`). Both recorded 189,358 checks. The second captured an ObjectDB warning in the cancel-icon test. Its diagnostics stay distinct. To review a replacement fingerprint, verify the successful main archive's digest, extract its `old-engine-evidence` directory into an isolated temporary location and compare all changed bytes and diagnostics before updating the pins.

These jobs took 253 and 212 seconds respectively, including 199 and 150 seconds for native tests plus export. Measure warm hits separately using `old-web-build/evidence/historical-native.json` and runner timings. A reference run identifies the matching canonical input. Timings from reused test logs do not measure this attempt.

## Recurring validation and build commands

| Command | Responsibility |
| --- | --- |
| `ci/install_tools.py` | Install checksum-pinned tools into a disposable location. |
| `qualification/verify_prebaked_atlases.py` | Check checked-in atlas inputs before export. |
| `build/build_web.py` | Export the source already checked by the complete native gate. |
| `build/build_crazygames.py` | Build the separate platform variant after the Web gate. |
| `qualification/run_firebase_focused.py` | Run one named Firebase gate and bind its log to this source/run. |
| `qualification/prepare_browser_qa.py wall` | Prepare each source's native layout once, then authenticate the shared old/new coordinates for both browser cases. |
| `qualification/prepare_browser_qa.py cloud` | Derive six synthetic cloud recovery layouts for compiled browser checks. |

The cloud scenario also serves the historical retained-artifact diagnostic. The
ordinary Web workflow selects it only for its optional Firebase preview gates.
The wall scenario remains required by the ordinary save compatibility gate.

## Parallel complete CI

For full runs, the [reusable Web workflow](../.github/workflows/build-web.yml)
selects native-engine fanout in `engine_plan`. Full ordinary Web CI uses nine
shards, including main pushes and PRs. Specialized staging uses five, and
lightweight PRs do not launch engine shards. The
engine shards and historical client build follow the guard.
[`ci/engine_shards.py`](ci/engine_shards.py) assigns every canonical suite and all
five staff-start cases using measured suite times; new suites receive a default
weight and remain mandatory. Each runner keeps its own lock, project and
disposable profile. The merger rejects missing, duplicate, failed or mismatched
source/run/attempt reports before the unchanged full-suite export validator
permits one ordinary export and one CrazyGames variant.

The browser jobs cover tutorial, two old/new compatibility cases, and
recovery (IndexedDB, save log and WebKit). The shorter compatibility case also
runs the original Inbox check. Each existing export producer prepares its native
compatibility layout once
with the same pinned Godot toolchain. Both compatibility runners validate and
consume identical source/tree/run/attempt-bound coordinate receipts, without
downloading generated projects or installing Godot again. Optional Firebase
staging still receives the candidate project and all required browser evidence;
its freshness validator remains unchanged.
Every Chrome lane in the reusable build (play, recovery, compatibility and
optional fresh Firebase) installs the same checksum-pinned official package from
`ci/chrome.json` and verifies Playwright's actual Chrome-channel binary before
browser checks. WebKit remains a separate pinned Playwright recovery target.
This does not change historical diagnostic environments or the released-source
Firebase staging workflow.
Artifacts are scoped to this run, attempt and source. Profiles are never uploaded.
The final `gate` exposes release outputs only after every required job succeeds;
failed, cancelled or skipped mandatory jobs cannot qualify an export.

The tutorial runs alone, preserving its original first-autosave deadline. Each
old/new compatibility case has its own runner, Chromium process, X display and
loopback origin. Its causal save/retry/reload steps stay sequential. The merged
receipt requires both cases and identical input, tool and export bindings.
Missing, changed or stale native layout receipts fail before browser execution;
producer work is reused only inside its original CI run and attempt.
Play/recovery do not wait for the historical build; compatibility still does.

Only the paused toolbar-help and environment-camera-access native suites opt
into fixed 60 Hz simulation without real-time frame delays. Their unchanged
frame-order/input assertions still run. Lifecycle, save, service, startup and
FPS suites keep their existing pacing; ordinary Web timing remains natural.

The original main `af61a3f` run `38058638557` took 26m18s. The four-shard
composition on FPS main `d2910b4` passed in 9m23s (`38065262070`), retaining all
120 groups and 1,235,480 assertions. Treat those timings as historical, not as a
current runner configuration or timing guarantee. The workflow is the authority
for runner counts; the shard planner selects weights for the chosen count.
All gates and exports remain fresh; no cached test results or historical exports
are substituted. Extra setup/import and artifact transport can increase total
runner minutes even while reducing elapsed time.

## Explicit staging, publication, and diagnostics

| Command | Class | Responsibility |
| --- | --- | --- |
| `build/build_firebase.py` | On demand staging | Stage an unpublished Firebase variant with complete fresh source/run evidence. |
| `release/release_metadata.py` | Release preparation | Validate version/tag/release notes and main ancestry; also provide version ordering. |
| `qualification/reuse_main_ci.py` | Release qualification | Reuse a successful exact-main Web package with complete source and artifact checks. |
| `qualification/reuse_released_web.py` | Staging qualification | Pin the original completed publication's CI run, attempt, artifact and manifest. |
| `release/publish_itch.py` | Authorized publication | Validate the tested release artifact and approved itch channel before publication. |
| `release/deploy_firebase_hosting.py` | Authorized publication | Verify/stage or deploy an exact Firebase variant; preserve WIF and hosting contracts. |
| `release/github_latest.py` | Release completion | Reconcile Latest after publication without creating a tag or release. |
| `qualification/reuse_welcome_web.py` | Manual diagnostic | Bind a retained Web artifact to its exact/equivalent full source tree. |
| `diagnostics/capture_cloud_recovery_ui.py` | On demand visual diagnostic | Capture paired historical/current frames with isolated profiles and retained receipts. |
| `diagnostics/cloud_flow_diagnostic.py` | Historical branch diagnostic | Validate eligibility and retained compiled artifacts for the branch-specific cloud flow investigation. |

Welcome audio and startup comparison are manual. Paired cloud visuals have scoped PR paths plus manual dispatch. The [retained cloud flow workflow](../.github/workflows/cloud-save-flow-diagnostic.yml) declares PR path filters, but its retained diagnostic jobs require manual dispatch on repository `main` with the matching reviewed admission. A PR event alone does not run those jobs. These diagnostics do not authorize publication or deployment.

## Shared implementations and tests

`qualification/artifacts.py` owns file hashing, payload verification, and the complete Web
source gate. Firebase and CrazyGames call that contract directly; neither variant
depends on the other. Variant-specific provenance, staging, namespace and release
policy remain in their respective commands. `ci/toolchain.json` pins the installer;
`release/release_metadata.py` is the single version ordering implementation.
`build/build_itch_trusted_preview.py` is a shared preparation module used by the
explicit Firebase preview option; it does not add a standalone launch command
or authorize deployment.

Offline contracts live in `tests/tooling/`; select affected cases using the
[verification guide](../tests/README.md), rather than running every suite.
`test_prepare_browser_qa.py` uses synthetic results to check scenario selection,
disposable profiles and measured-layout failures; ordinary CI retains save gates.
`build/project_layout.py` and `tests/tooling/source_paths.js` resolve repository source paths;
staged resource labels can differ. Source-hash keys follow actual source files,
while historical exports and source-bound receipts retain their original paths.

The old `prepare_wall_compatibility.py` and `prepare_cloud_geometry.py` entrypoints
are retired in this source. Use the two scenarios above. Historical exports run
their own checked-out scripts; their old source files and evidence are retained
in Git history.

## Design tooling

[World map generator](world_map/README.md) draws the zoomable world map and writes
its data for later scenes. The game, CI and releases do not use it.

# CI verification and efficiency backlog

Baseline `main` is `521593cd160d7975c70e3751e2ae6a246c6254f0` at tree `86e131d4799e97d24f3462ddf327321ade78c1f3`. The release team owns the package suppliers and delivery flows in [draft #494](https://github.com/yiyousiow000814/little-leaf/pull/494).

## CI03 platform QA

| Target | Harness and evidence | Status |
| --- | --- | --- |
| Windows x64 native desktop | `tools/qualification/desktop_smoke.py` at corrected #494 source `0e96110e3eccc13f051f5089c9006b7a515957ba`, tree `a8d5452c4d80c85d318d80542f1096af45c7586f`. The tested ZIP SHA-256 was `182f180c3b1ef311ced8494068b923aaf26b300c664b6084ee2640ebae2d7ecf`. Fresh startup and cold reopen of a synthetic save rendered 69 and 71 frames. [Run 48234835596, job 148067225756](https://github.com/yiyousiow000814/little-leaf/actions/runs/48234835596/job/148067225756) | Passed for this #494 package only. No exact #496 Windows package has been tested. |
| macOS ARM64 native desktop | `tools/qualification/macos_arm64_smoke.py` at the same #494 source and tree. The tested ZIP SHA-256 was `e626f8dd2fe2b2b79d5ba76836ccb5ea9e4d4d18e2f66e7593680ec9517393ec`. Fresh startup and cold reopen of a synthetic save rendered 134 and 137 frames. The ARM64 ad hoc signature was verified; notarization was not requested. [Run 48234835484, job 148067224658](https://github.com/yiyousiow000814/little-leaf/actions/runs/48234835484/job/148067224658) | Passed for this #494 package only. No exact #496 macOS package or Apple Safari runtime has been tested by this job. |
| iPhone Apple Simulator Safari | Existing Appium stage check and SafariDriver probe both reported `SIM_iphone_SIM_SESSION_CREATE_FAILED`. [Run 47949296528](https://github.com/yiyousiow000814/little-leaf/actions/runs/47949296528/job/147082862777) · [Run 47950496823](https://github.com/yiyousiow000814/little-leaf/actions/runs/47950496823/job/147087011983) | Blocked at Safari session creation, before game startup, touch or save. |
| iPad Apple Simulator Safari | Existing Appium matrix reported `SIM_ipad_SAFARI_HARNESS_FAILED`; its retained log does not identify the failing substage. [Run 47946665997](https://github.com/yiyousiow000814/little-leaf/actions/runs/47946665997/job/147073822168) | Blocked pending the stage-only probe on a working approved runner. |
| Browser engine and emulation | Ordinary Recovery uses Linux Playwright WebKit with a page reload. A touch viewport or user agent selected in a desktop browser is browser emulation. [Main run 48233804058](https://github.com/yiyousiow000814/little-leaf/actions/runs/48233804058) | Retained Linux WebKit recovery coverage. Apple Safari acceptance requires its own run. |
| Physical iPhone and iPad Safari | Requires a separately approved lab device and isolated synthetic profile. | Unavailable in this task. |

The new local diagnostic adapts the existing [Appium stage harness](https://github.com/yiyousiow000814/little-leaf/commit/feffa27c891ecd6242a7f43ad973fda3ead9d39f). It checks manifest identity and hashes the bytes it serves, verifies readable WebGL2 pixels on loopback, waits for the game canvas and a fresh controller boot, and requires a trusted canvas touch followed by a durable synthetic save. Reopen requires Safari to report a stopped state, a distinct launch, a new document and an authority boot of the same profile with the changed state. The source-only workflow history and its app-switch observations remain available in the original refs.

The cold-reopen test requires a vault confirmation paired with controller acceptance for the synthetic save, then the authority acknowledgement from the first cold boot rather than a later read of mutable boot JSON. A matching revision must also match the payload digest. If the first restored authority reports a newer valid revision, the test checks the same synthetic profile, the café's Open state and expected tutorial progress, and labels that result semantics-only; it does not prove an exact payload match. These are acceptance requirements. No Apple Simulator or device run has passed them for this branch.

The failed Simulator runs selected ordinary Main Web source `f8d11df88c110dc8f2c8f3f0006d0cc5f0032dd5` and tree `df471bea583e5369d37c90c31fafa9e4c30cc26e` from run 47874025961, attempt 1, artifact 16086085017. The historical harness expected archive SHA-256 `68ae8fa362df1e684063acd8d2dcf1a9f8293c987a78591c84e04eb825a9ac33`. The failures establish the automation boundary for that setup.

Start with the separate, opt-in native-first session preflight. Both iPhone runs stopped within session creation, but the Appium browser-mode request also tries to attach Safari WebKit and navigate before returning. The historical iPad failure had no exact substage. This diagnostic starts a native Home-screen session, opens Mobile Safari, selects one context with the exact Safari bundle ID, starts WebKit automation, and reads a synthetic loopback page. It does not acquire a game build, run WebGL2, touch a game canvas, access an account, or prove Safari save compatibility.

For a separately approved run, use one clean standard GitHub-hosted `macos-15` ARM64 job, no pre-booted simulator, read-only checkout with persistent credentials disabled, no secrets or personal devices, and the pinned Xcode 26.2 build 17C52 and installed iOS 26.2 Simulator runtime. This is the runner class that reached session setup in the earlier jobs, not proof of current image or capacity. Provision Appium 3.4.0 and XCUITest 12.12.2 using the [reviewed, checksum-locked installation](https://github.com/yiyousiow000814/little-leaf/blob/670a1bf58b7200518d759ef60a7a3d2529ac7dab/.github/workflows/qa-ci496-safari-cold-reopen.yml#L42-L63) in job-private `RUNNER_TEMP`. [This Apple job](https://github.com/yiyousiow000814/little-leaf/actions/runs/48831684135/job/150147481398) verified installation but failed before a native session; it is not a Safari pass. Retain installer integrity and resolved dependency evidence; the preflight's version checks do not verify registry provenance. Use the provisioned paths below. The flag is for running inside the approved job, not for granting approval to dispatch it. Start with `iphone`; run the same command in a separately isolated job with `ipad` only after the iPhone setup can be characterized.

```sh
export DEVELOPER_DIR=/Applications/Xcode_26.2.app/Contents/Developer
export APPIUM_HOME="$RUNNER_TEMP/little-leaf-ci03/appium"
python3 tools/qualification/safari_session_preflight.py \
  --appium "$APPIUM_HOME/node_modules/.bin/appium" \
  --platform iphone --approve-disposable-simulator
```

The preflight owns and disposes its newly created Simulator and uses loopback for Appium and the synthetic page. Keep only its sanitized JSON stage and classification; do not retain raw WebDriver replies. A successful `LOOPBACK_STAGE_ONLY` is one setup observation, not game acceptance. After it passes, start a fresh simulator for the separate game `--probe-only` command below (Safari, local navigation and WebGL2), and run the full game test only after that passes. No updated Apple Simulator or physical Safari run has yet been verified.

Use the ordinary Web ZIP from Main run 48233804058, attempt 1, artifact 16251742651 while available. Read the Actions run and artifact metadata and verify the downloaded archive SHA-256 `fd5b0d41b0b86e482941588934d501d9c8e512ce4859f2c63842a3bcb17c25ec` before extracting into a new scratch directory. The diagnostic rechecks the manifest and every served file. Collect the JSON receipt and sanitized failure stage. Dispose only of the simulator created for the test. [Exact Web archive](https://github.com/yiyousiow000814/little-leaf/actions/runs/48233804058/artifacts/16251742651)

```sh
python3 tools/qualification/safari_simulator_smoke.py \
  --web "$web" --sha 521593cd160d7975c70e3751e2ae6a246c6254f0 \
  --tree 86e131d4799e97d24f3462ddf327321ade78c1f3 --run 48233804058 --attempt 1 \
  --udid "$simulator_udid" --platform "$target" --probe-only
```

## CI06 Atlas comment proof

The diagnostic builds on [#456 and run 48074954181](https://github.com/yiyousiow000814/little-leaf/actions/runs/48074954181). It accepts only an ordinary trailing comment on the exact first `extends` line. The rest of the source is byte-identical, including indentation, newlines, strings and annotations. The 84 other reviewed dependency hashes must match. The pinned official Godot 4.6.3 editor exports uncompressed token buffers for both inputs. A separate render uses the full inherited implementation in a disposable staging tree and checks regenerated, imported, runtime and saved/source PNG evidence. The raw source receipt and mandatory source guard are independent.

On Linux x86-64 with Xvfb and Mesa llvmpipe, three clean repetitions on diagnostic commit `02deb113425c36262d45da61e21f9d7b1b753ff1` produced the same token buffer SHA-256 `316bcff38e1710ce8415cc5aeb00021eb443cf5f4461f8427f8fadf10e785c29`. The furniture painter changed from raw SHA-256 `1bd3172a4ffc00c492a5364458ed7b6a9f4f66550de185cbf188e5902b637632` to `874792f10939cd7022df47f171db23245b35bca2b29a615bdbb371e6b4ccf1f2` in staging. The reviewed manifest remained at `faf545583c523baf7413fc2ed47fd65038319a851f544bb84f751a966387fc93`.

| Atlas | Exact RGBA SHA-256 |
| --- | --- |
| Furniture | `ba615c7535d6e3806d1b6b27abf2c50575e59486c8b9ab8c08d4eadff401b5ac` |
| Moving | `6dc71a1bde51fc5c514356e5188736d24b6edc54acfa15185091b31cfce69bbc` |
| Heads | `d16a8ea4064eb3aa5fa1daa90f61731e1288aa1e5089b0a8b3d9b381b106c1d7` |

| Sample | Raw guard | Token comparison with export | Full rendered check | Token and rendered checks |
| --- | ---: | ---: | ---: | ---: |
| 1 | 0.084 s | 6.138 s | 33.287 s | 39.425 s |
| 2 | 0.089 s | 7.849 s | 32.359 s | 40.208 s |
| 3 | 0.085 s | 7.242 s | 34.266 s | 41.508 s |

The token probe added 18–24% to the rendered check on this host. Keep it opt-in and keep the full verifier mandatory for every verdict. Missing, changed or out-of-scope inputs cannot confer equivalence. With the reviewed input gate, a caller-supplied candidate outside the allowed opening-line edit is refused before Godot executes it. This restriction depends on that gate landing with the diagnostic. An older version reported `unknown` and exit 1 after 33.699 seconds of full render parity when given an EOF comment. That is a historical observation, not a supported command for the revised diagnostic.

```sh
python3 -m unittest tests.tooling.test_atlas_comment_proof tests.tooling.test_safari_simulator_smoke -v
PYTHONPATH=tools xvfb-run -a -s '-screen 0 1600x1000x24' \
  python3 tools/diagnostics/atlas_comment_proof.py --godot "$godot" --output "$evidence"
```

## CI09 Music panel

The candidate counts every rectangle comparison and keeps the original `Rect2.intersection().has_area()` predicate, including on boundary cases. It keeps the original ink and control traversal, containment checks, ordered failure messages and sound and visual assertions. The candidate uses typed ink and moves accounting for misses outside the inner loop. The spatial candidates from [#458](https://github.com/yiyousiow000814/little-leaf/pull/458) and [#460](https://github.com/yiyousiow000814/little-leaf/pull/460) were studied and remain separate.

The author captured 174 observations from the full music-panel test, covering 47,300,136 ink/control pairs. The recorded geometry SHA-256 was `0dec2431796ca041c3f2f055696ed8a5384a9364ec9cac956c23b7edb35c7667`. The reported replays used the same `Rect2` values, including fractional bounds, and preserved 48,738,492 rectangle and containment checks. A separate replay fixture matched ordered failures for overlaps, an edge, zero area and multiple hits. The instrumented capture reported one Default-edition animation assertion failure. Its cause was not established. The uninstrumented suite results are separate.

On the reported AMD EPYC 7763 host, the author used pinned Godot 4.6.3, headless Dummy audio, CPU affinity 1–2 and isolated synthetic profiles. Six alternating paired replays after two warmups were reported at 7.020–8.110 s for the old kernel and 3.533–3.920 s for the candidate. The two uninstrumented full-suite pairs without a concurrent replay were reported at 77.417 → 74.330 s (candidate first) and 77.38 → 73.42 s (baseline first), a local improvement of about 3.1–4.0 s. An earlier 80.001 → 75.065 s pair overlapped a replay during its baseline and is excluded from that range. The author reports that all six uninstrumented runs passed 48,755,358 checks. The raw local timing logs were not available for independent review.

[Ordinary PR run 48237784151, shard 0](https://github.com/yiyousiow000814/little-leaf/actions/runs/48237784151/job/148077255667) independently passed all 48,755,358 checks without failures or diagnostics in 59.27 s. It ran the merge of PR head `35030d8edcebf240384f39639d69d87a5183f56e` into the baseline above. This single hosted run verifies correctness, not a paired speed gain.

The suite is on shard 0 in both the five- and nine-shard plans. Shard 0 was outside the Main critical path in the six-run sample below. The reported local gain does not establish a Main wall-time improvement. The commands below record the invocation; the geometry file and replay script are local inputs not included in this checkout.

```sh
GODOT_BIN="$godot" taskset -c 1,2 python3 tests/run_integration_candidate.py \
  --unpaced-ui --only test_music_panel --output "$scratch/music-canonical-candidate"
LL_MUSIC_FRAMES="$scratch/music-frames.var" taskset -c 1,2 "$godot" \
  --headless --audio-driver Dummy --path "$scratch/replay" --script res://compare.gd
```

## CI10 Main duration

Six latest successful `push` runs for `Check and build Web`. Each completed the guard, historical client, all five native shards, current export, Play, recovery, both compatibility cases and the final gate. The critical path in all six runs was guard → last native shard → build → Play → gate. Historical and compatibility were parallel siblings. Initial queue is creation to first executing job. Handoffs are the sum from each predecessor's completion to its successor's actual start, including scheduling. Job columns are start to completion. Tool time sums successful installation and activation steps on that path, including the engine and Web tool installations. Tools, native assertions and browser assertions are subdivisions of the jobs.

| Main run | Total | Initial queue / handoffs | Guard | Native shard | Build | Play | Gate | Tools | Native test step | Play test step |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [48233804058](https://github.com/yiyousiow000814/little-leaf/actions/runs/48233804058) | 11:09 | 2 / 8 s | 0:46 | 3:43 (2) | 1:16 | 4:54 | 0:19 | 1:03 | 3:11 | 3:19 |
| [48226013261](https://github.com/yiyousiow000814/little-leaf/actions/runs/48226013261) | 12:00 | 2 / 10 s | 0:48 | 4:04 (2) | 1:36 | 5:00 | 0:19 | 1:10 | 3:11 | 3:20 |
| [48224363524](https://github.com/yiyousiow000814/little-leaf/actions/runs/48224363524) | 12:02 | 3 / 10 s | 0:50 | 3:40 (2) | 1:26 | 5:37 | 0:15 | 1:07 | 3:09 | 3:18 |
| [48220670155](https://github.com/yiyousiow000814/little-leaf/actions/runs/48220670155) | 11:16 | 2 / 8 s | 0:41 | 4:00 (4) | 1:37 | 4:12 | 0:35 | 0:47 | 3:38 | 3:08 |
| [48218847758](https://github.com/yiyousiow000814/little-leaf/actions/runs/48218847758) | 13:04 | 35 / 9 s | 0:46 | 4:23 (3) | 2:16 | 4:44 | 0:10 | 1:19 | 3:55 | 3:20 |
| [48212609274](https://github.com/yiyousiow000814/little-leaf/actions/runs/48212609274) | 11:55 | 3 / 10 s | 0:47 | 3:46 (1) | 1:41 | 4:47 | 0:40 | 0:43 | 3:09 | 3:51 |

Play checkout was 16–68 seconds and its real tutorial and natural-payment check was 188–231 seconds. Recovery took 3:22–4:51 and the longer compatibility case took 3:16–3:35 in these runs. Main still misses the sub-10-minute goal. The measured #407 checkout-scope candidate reduced Play checkout from 18 to 4 seconds, but Play validation took 226 versus 188 seconds and total wall time rose from 9:12 to 9:37 in that pair. That pair is historical and has route/settings differences from current Main. It supplies no repeatable full-run speedup for current Main. This PR keeps the existing schedule, checks, setup and timeouts. A normal PR uses nine shards and PR-specific browser setup, so its wall time gives PR-route evidence only. [Sparse control 45278589668](https://github.com/yiyousiow000814/little-leaf/actions/runs/45278589668) · [Sparse candidate 45278589258](https://github.com/yiyousiow000814/little-leaf/actions/runs/45278589258)

```sh
repo=yiyousiow000814/little-leaf
gh run list -R "$repo" -w 'Check and build Web' -b main -e push -s success -L 6 \
  --json databaseId,createdAt,startedAt,updatedAt,headSha
gh api --paginate "repos/$repo/actions/runs/$run_id/jobs" --jq '.jobs[]'
```

The optional `python3 tools/ci/engine_shards.py compare-main5-timing` command compares plans only when the current inventory exactly matches the 157 entries at [521593cd](https://github.com/yiyousiow000814/little-leaf/blob/521593cd160d7975c70e3751e2ae6a246c6254f0/tests/run_integration_candidate.py). New or removed suite IDs must reject this historical calibration. The offline regression replays the original inventory separately, without assigning invented timings to new suites. It does not launch tests, change any default assignment, create qualification evidence or establish a live Main time gain.

## CI11 Retired QA inventory

The repository's CI maintainer owns historical timing experiments. The cloud-save QA owner and current workflow maintainers own the retained handoff replay; the native validation owners own its shared native helper dependencies. Repository actor on the timing branch runs is `yiyousiow000814`. At the baseline, searching main workflows, tests, tools and docs for the named timing refs returned no live caller. GitHub's listed runs for these refs were complete. The branch-specific workflow entry points are consumers in each historical tree. Ordinary CI still checks the live route and helper files listed below. The actual cloud replay runs only through its branch-scoped or manually triggered diagnostic route.

| Retained diagnostic ref | Exact head | Equivalent tree | Historical run |
| --- | --- | --- | --- |
| `qa/main-10min-ci-405-once` | `40e09d4bcfb7565aafd259bbfcc9402acec74106` | `340086e20b16dc27d08f585b0c46cea3420a51d5` | [Control 45211049541](https://github.com/yiyousiow000814/little-leaf/actions/runs/45211049541) · [Candidate 45211049572](https://github.com/yiyousiow000814/little-leaf/actions/runs/45211049572) |
| `qa/main-10min-ci-407-sparse-control` | `c1d3b6002ba1860e6e92cf3cda723423c3ed98f6` | `bcc2f90ad8c1c61c0412ef4b169ebc748b553b88` | [45278589668](https://github.com/yiyousiow000814/little-leaf/actions/runs/45278589668) |
| `qa/main-10min-ci-407-sparse-candidate` | `cefa5d96bfa21b4205c7ce2c8c298c999b71d97b` | `8712d679a7f4a0c0a71a2d6263d110f175913b38` | [45278589258](https://github.com/yiyousiow000814/little-leaf/actions/runs/45278589258) |
| `qa/main-10min-ci-407-stability2-control` | `2defdb080ad536828cdd5a761bd7e0a6258795c0` | `773cec2f9996b2fa9c8c35c07b6cd6f995ab8f18` | [45272004040](https://github.com/yiyousiow000814/little-leaf/actions/runs/45272004040) |
| `qa/main-10min-ci-407-stability2-optimized` | `30e7e824d4fc4b4ca18545abf4c399999c38cf56` | `b937c71680e2917389ecf7a9c167cbf9bb5b3839` | [45272004034](https://github.com/yiyousiow000814/little-leaf/actions/runs/45272004034) |

The #405 timing overlay touches 13 paths. The author recorded binary diff SHA-256 `e5c35731f3b89b54bdf327ef8fb11446df8c361ba6567134c92135801ba75281`. An independent review recomputed all five tree hashes listed above from complete Git objects and retained parents. It did not independently reproduce the author's binary diff bytes. The #405 rebuild uses parent `335715c3f74845fba3fbf3373b3692e19afcfa6c`; the four #407 timing refs use retained parent `bc6ede982a7dfbeef55fad1bb658bc7016200f63`. These results establish tree equivalence, not independently restorable full-history backups. The six timing runs' artifact API results returned no current artifacts; the reason was not established. Run IDs, timing metadata and branch objects remain historical evidence.

The original merged PR heads still resolve separately as `refs/pull/405/head` at `283052090c8b9573d7e9b053303374d58a420267` (tree `5c4e0742eed0fce8540d96c666c9c6339dc7c7f8`) and `refs/pull/407/head` at `089328b0dbce60895470e2bf9447bec702e4b707` (tree `9405d74db891090fc8c82a2e254a9d70829fc316`). Branch-name backups and original PR source have their own identities.

| Tool at baseline | Git blob | Live callers |
| --- | --- | --- |
| `tools/diagnostics/cloud_flow_diagnostic.py` | `5b282a2f1dcdf6ef37f0b465c2eb8da87cd6647a` | `.github/workflows/cloud-save-flow-diagnostic.yml` invokes its branch-scoped prechecks and compiled replay. |
| `tools/diagnostics/retained_handoff_route.py` | `d3064d287241e368d716f58444cc8cdc89d23f3c` | The coordinator and current handoff route import it. Ordinary tooling discovery validates the route and pinned source. |
| `tools/diagnostics/current_handoff_route.py` | `2b0c05dfac356aef712c9ac4e7bd38f6143f6e8a` | The coordinator and `tests/tooling/test_retained_handoff_route.py` consume it and its frozen driver and observer variants. |
| `tools/diagnostics/storage_native_review.py` | `e339298fd10b4dc88b559c5a52904c2bb50019a2` | The native Storage, Mail, Standby, wall retention and atlas paths share its native helpers. CI06 also uses its canonical parity verifier. |

Repeat the #405 tree restore in a disposable clone with the exact retained objects and a new index. Save the overlay and verify its digest before using it. The commands leave the original working tree and refs intact.

```sh
parent=335715c3f74845fba3fbf3373b3692e19afcfa6c
tip=40e09d4bcfb7565aafd259bbfcc9402acec74106
git diff --full-index --binary --no-renames "$parent" "$tip" > "$scratch/qa-405-overlay.patch"
test "$(sha256sum "$scratch/qa-405-overlay.patch" | awk '{print $1}')" = \
  e5c35731f3b89b54bdf327ef8fb11446df8c361ba6567134c92135801ba75281 || exit 1
(
  export GIT_INDEX_FILE="$scratch/qa-405-rebuild.index"
  git read-tree "$parent"
  git apply --cached --binary "$scratch/qa-405-overlay.patch"
  test "$(git write-tree)" = 340086e20b16dc27d08f585b0c46cea3420a51d5
)
```

Retirement remains gated on an independently restored full-history backup, fresh branch and caller checks, retained evidence and separate approval.

# GitHub Web builds and releases

## Unified tag delivery candidate

The supported entry point after qualification and separate release approval is
one new existing-format version tag on the exact reviewed commit in `main`.
The unified candidate covers both Web destinations and Windows x64, macOS ARM64
and Linux x64. iPhone and iPad Safari are Web acceptance surfaces. A source
Release, a successful upload, and a verified destination are different stages.

**Activation is pending.** Keep `LITTLE_LEAF_UNIFIED_RELEASE` unset while
reviewing the candidate. Only the release owner may enable it after the reviewed
main workflow, all package and public-entry readbacks, and the activation scope
are approved. The current production route remains available while the
candidate is disabled. A SHA prerelease or release with prerelease metadata is
ineligible for the unified stable route. An isolated Preview needs approved,
independently verified itch.io and Firebase destinations and matching desktop
distribution. Those routes are unavailable. Stop before creating a tag for
that scope. GitHub's prerelease flag controls GitHub metadata only.

1. The release owner reviews version metadata, target scope, prior provider
   baselines and the exact main commit. Wait for ordinary **Check and build
   Web** and **Qualify exact-main desktop downloads** on that commit. The
   latter exports once per platform, runs the extracted ZIP with two fresh
   process launches against a synthetic profile, and retains the original ZIP
   with its validation record. The Windows and Linux PR smoke runs only test
   the package on their runners. Main is the release supplier.
2. After approval, push that one tag. The common tag job verifies the existing
   tag grammar, immutable ref and peeled commit, main history, mandatory CI,
   exact tree, and original Web ZIP. It seals a plan for all five targets.
   The desktop evidence must have completed before the tag workflow and must
   still be available. The existing Firebase qualification then runs its full
   focused and compiled save/cloud gates from the same Web package.
3. The approved itch and Firebase jobs can run independently from that sole
   qualified packet. Each keeps its version and source guards. The unified
   Hosting route uses the original packet without the legacy itch-order
   projection. Its deployed entry is independently read back. The selected
   itch wrapper also depends on the matching hosted `/itch/` entry for play,
   so verification can be pending even when the wrapper upload has succeeded.
   GitHub attaches the retained desktop ZIPs to the existing source Release
   and checks the exact bytes from the public URLs. The archive manifest and
   SHA-256 list are attached once all three download checks succeed. The macOS
   smoke checks the ARM64 executable and ad hoc signature. Developer ID
   signing, notarization and distribution acceptance require separate evidence.
4. Inspect the **Create GitHub Release** delivery summary for the tag, source,
   verified URLs and blockers. A pending or failed required target keeps the
   overall outcome incomplete. Run the approved Safari and browser acceptance
   separately, with synthetic and copied-save profiles under their existing
   gates. Exact HTTP entry readback does not establish that visual, runtime or
   account acceptance passed.

### Unified recovery and ownership

- **GitHub downloads.** Release engineering supplies the exact common tag run.
  Use **Create GitHub Release** on `main` with `tag`, `desktop_run_id` and one
  `desktop_target` set to `windows-x64`, `macos-arm64` or `linux-x64`. The
  retry reads the originally selected archive, validates it, and only touches
  that target. Existing same bytes are verified with no additional write.
  A conflicting or uncertain asset requires inspection. A separate
  `desktop_target=manifest` request checks all three existing downloads and
  writes only the manifest and checksums. Expired or missing evidence stops
  recovery. Never rebuild or replace a download for the original tag.
- **itch.io.** The itch owner checks the exact qualified run and prior Butler
  operation. **Release Web to itch.io** with its `qualified_run_id` and
  `verify_only=true` checks the selected public entry without credentials or
  publication. Change `verify_only` to false only for an approved, inspected
  pre-upload failure. Processing or uncertain uploads require reconciliation
  before any further write.
- **Firebase.** The Hosting owner reviews the original qualifying run,
  artifact ID and manifest digest, and records the current release, finalized
  version and configuration digest. Use **Deploy reviewed Firebase test
  build** in `qualified-firebase-live` with those exact inputs and the
  original source. The retry affects Firebase only. Live chronology, drift
  and rollback fences remain in force. An uncertain mutation requires
  read-only reconciliation first.
- **Acceptance.** QA owns the Safari and browser evidence. Release engineering
  owns retained receipts and verifies every required target. The release owner
  closes the plan only after evidence is complete. A reviewed repair or
  separately approved later release is required when an immutable attempt
  cannot be safely resumed.

The Windows attachment checks build on [draft PR #459](https://github.com/yiyousiow000814/little-leaf/pull/459).
The summary state model builds on [draft PR #465](https://github.com/yiyousiow000814/little-leaf/pull/465).
The common tag plan and desktop preset definitions come from main.

## Shared tag qualification and independent platforms

The following records the existing production workflow, which remains in use
until the unified candidate is qualified and approved.

An authenticated same-build `queued` or `processing` response counts as successful
itch upload acceptance. Its receipt is `accepted-processing`, carries no fabricated
completed channel order and claims no live/playable acceptance. Rejected uploads,
uncertain build identity and actual processing failures remain failures; inspect
the same build instead of uploading again. A later status/selected-entry check owns
actual provider completion and live smoke. Hosting may authenticate this acceptance
and consume the unchanged independently qualified Firebase packet; only an actual
completed itch receipt permits the existing channel-order metadata projection.

Manual `qualified-firebase-live` uses the same exact qualified run/artifact/source/
manifest inputs, plus the approved previous release/version/configuration digest.
It uses the existing Hosting-only identity after all package gates. If a confirmed
candidate publication fails smoke, opt-in recovery restores only that recorded
previous finalized version while the candidate still owns live and both inventories
are unchanged. Restore is one POST, uncertain/concurrent outcomes are GET-only,
and recovery preserves the original failed outcome. Default modes do not gain
automatic rollback. A Hosting restore changes static content, not cloud save data.

The current source candidate follows the2026-10-12 user requirement: one
immutable approved tag consumes one successful exact-main CI build and complete
ordinary qualification; its common tag job runs final packed startup once and
retains one package. The Firebase qualification workflow derives the frozen
source's `/itch/` entry and trusted wrapper, then runs all focused gates and the
complete compiled same-page flow against those exact runtime bytes. Both
platforms consume that qualified packet. The itch publisher uploads the exact
`itch-wrapper` inventory from this same-page qualification to the existing
`html5` channel. Google account play stays in the official `/itch/` frame; the
local choice retains its separate browser save. No outward itch-specific export
or second chooser is generated. The direct Firebase ROOT game remains a supported
standalone entry, with its existing frame rejection and save/account guards.

This embedded-only routing cleanup follows the2026-10-14 user decision. Source
verification does not switch the currently selected itch upload or publish a new
prerelease. Confirm the provider's actual selected browser entry separately;
upload completion alone does not update project embed settings. Retain the prior
Hosting version and selected upload for rollback. Fresh real Google SSO and
hosted game/save/reload acceptance remain separate from compiled synthetic gates.
Earlier after-itch/manual contracts below are historical; their archived evidence
and failed outcomes are preserved.

The common receipt pins source/tree/version/tag, original main run/attempt and
archive digest, common run/attempt1 and payload hashes. Both consumers fetch and
authenticate those exact API objects and runtime bytes; they never pick a
newest artifact or rerun engine/export/ordinary browser tests. The shared
same-page qualification runs all ten focused checks and its compiled cloud flow
once before either publisher receives credentials. Hosting then authenticates
the completed same-source embedded-wrapper receipt and adds its actual Butler channel
sequence beside the unchanged main first-parent order in both loaded markers.
This bounded metadata projection retains the original qualified manifest and
entry bytes; runtime, source and evidence bytes stay unchanged. It lets legacy
channel-order clients and current main-order clients compare their own authority,
without inventing an itch sequence. A currently loaded client with no order
still cannot receive a same-family prerelease notice from metadata alone.
Hosting activation
uses the existing deployment workflow identity and Hosting-only scope after
fresh common/Firebase/source/artifact checks. Its complete current configuration
and rollback version are preserved; public receipts contain its configuration
digest rather than the raw configuration. No Auth/rules/IAM change is included.

Each target serializes its own publication. Both refuse a source that is older
or unrelated to the current target's known immutable source. The qualified
source order is an exact main first-parent ordinal, repository/root authority
and immutable chain digest; it is not a SHA comparison or upload timestamp.
Firebase's loaded marker and update endpoint bind that order. Local
itch play has no Firebase updater; its completed publication receipt records the
same common identity. Legacy Butler order remains a distinct authority and is
never compared numerically with common order. Already-open legacy SHA clients
cannot be claimed to receive this new notice format; their transition remains
separate acceptance work.

A partial outcome stays partial: inspect each platform's receipt separately.
An inspected platform-only retry reuses the original common run/attempt and
archive; there is no internal upload/deploy retry or common rebuild. Failed or
uncertain mutations require reconciliation first. Firebase recognizes an exact
already-current marker without requesting a Google token; itch retains its
strict completed-build/duplicate safeguards. Missing, expired or changed
common/original qualification evidence stops delivery. The common package has
30-day retention, but the original main evidence's shorter lifetime still
limits eligibility; retention is not a promise of continuing qualification.

After an inspected pre-upload failure and a reviewed coordinator repair, the
existing **Release Web to itch.io** manual request can take one exact
`qualified_run_id`. An empty value still runs status diagnosis only. The named
`Retry qualified itch <run ID>` job authenticates the completed original
Firebase attempt and all immutable inputs before credentials, then uses the
unchanged publisher. Hosting accepts its completed first-attempt publication
only when its receipt binds that same qualified run; ordinary status requests
cannot activate Hosting. Use the fresh reviewed main workflow for this scoped
retry: rerunning an old job retains its old SHA and does not load a repair.

Only a newly created valid version tag from reviewed main history can create a
common qualification. PRs, main pushes, manual status requests and synthetic
test packages cannot create qualification or publish via this route. A named
platform retry consumes existing qualification and never rebuilds it.

The tag job records one release plan in its existing `common.json` receipt.
The plan binds the tag, exact main commit and tree, original qualification
archive digest, Web manifest hash and final packed startup log hash. Both Web
consumers verify that binding. itch.io and Firebase Hosting still require their
existing platform gates. Windows x64, macOS and Linux are unavailable for tagged
delivery. The Windows export preset has smoke coverage and still needs
release-specific desktop qualification. Desktop release asset attachment is
tracked separately under REL05.

GitHub source Releases/Latest,
hosted Google acceptance and gameplay acceptance remain separate facts. See
[GitHub workflow-run semantics](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run)
for default-main execution; upstream data and artifacts are verified before
platform credentials.

## One-time setup

In this repository, open **Settings → Secrets and variables → Actions → New repository secret**. Name it **`BUTLER_API_KEY`**, then personally paste the existing authorized itch Butler/wharf credential and save it. Never send its value in chat, commit it, or print it in logs.

No extra enable switch, new token, or paid service is needed. Saving a secret does not verify its validity; Butler checks access before uploading. See [GitHub Secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) and [Butler CI authentication](https://itch.io/docs/butler/login.html).

## Daily development

Pull requests, pushes to `main`, and **Actions → Check and build Web → Run workflow** run the engine tests and produce a downloadable Web build. They do not receive the itch secret or publish the game. Merging the workflow does not publish anything.

Downloadable builds and test evidence stay in Actions for **7 days**. Keep any release artifact needed longer. Standard GitHub-hosted runners are free for public repositories; [billing rules](https://docs.github.com/en/billing/concepts/product-billing/github-actions) differ for private repositories or changed runner/storage settings.

## Urgent 0.1.11 prereleases

Approved user policy on 2026-10-11: independently verified urgent fixes may ship before the complete 0.1.11 scope is finished. Use **`0.1.11-pre.<shortSHA>`** (tag **`v0.1.11-pre.<shortSHA>`**) to identify one frozen exact source. A short SHA identifies source; it does not encode release age. Preserve immutable source/tag/package identity, retain prior tags and the frozen 0.1.10d release, and qualify matching Firebase and itch deliveries. A platform upload, a GitHub source release and user gameplay acceptance remain separate facts. Cleanup merge authority does not accept new gameplay or authorize deployment.

Mark each such GitHub Release as a **prerelease** and preserve stable Latest. Update chronology must use independently qualified monotonic publication information; never compare SHA text lexically or interpret an all-digit hash as a release counter. Deriving the display version from the frozen source at build time must preserve exact artifact binding and avoid a commit referring to its own hash. Retain the ordinary save/account, atlas, browser, source/package and platform qualification gates for the actual urgent fix.

Historical support gap: main `d30115b6932af1ab28e30672996eae09becaef16` rejected this format. Merged PR176/181 added source-derived metadata and prerelease publication; exact-e0 delivery and PR186 are recorded in the roadmap. That delivery does not qualify a new source or the independent common-tag candidate above. Frozen0.1.10d ignores this format, and legacy SHA clients do not understand common ordering; do not claim those clients receive its notices.

## Update-note style

- Use one short English sentence per bullet. Describe one player-visible change.
- Aim for 5–12 words per bullet. Split a long sentence instead of joining fixes.
- Prefer Added, Improved and Fixed. Use Changed or Removed for actual changes or removals, not a misleading Fixed.
- Reuse the same names and words for the same features. Repetition is clearer than synonyms.
- Describe what players notice. Keep internal implementation details out unless they explain an important limit.
- Keep source hashes, test results and verification details in PRs.
- Put important limits and preserved behavior in separate short sentences. Do not lose facts to shorten the text.
- Keep game Updates and GitHub Release copy in the shared `game/data/release_notes.json`. Preserve historical notes and release metadata during wording-only changes.

Examples:
- Added multi-cell floor and wall painting.
- Improved saving feedback in the Save button.
- Fixed decorations shifting when panning over a parcel.

### Next unified release note candidate

The current wording revision is based on checked source
`1263d8d4ef6c7f46a9cedce0a74fb1820e668fd7`. It shortens the existing cumulative
notes and includes merged [PR333](https://github.com/yiyousiow000814/little-leaf/pull/333),
[PR334](https://github.com/yiyousiow000814/little-leaf/pull/334) and
[PR336](https://github.com/yiyousiow000814/little-leaf/pull/336). These are
next-release candidate notes, pending final release-scope reconciliation.
They are not a record of a new deployment. The existing schema, English language,
history and release metadata remain intact; no final release version or date is
chosen here. Important existing limits remain: local/account progress stays
separate, older meals keep their durations, existing stoves keep their value,
and Decorate Cancel covers the whole session. Direct Firebase play, original
wall refunds, existing parking and bin rights, painting price preview/charge-free
Cancel, and all save/ownership guards are unchanged in source. Technical details
remain in the associated PRs.

Game Updates and GitHub Releases still consume the same JSON. This candidate
reaches players only through a separately approved release. Existing GitHub
Release bodies and itch pages are untouched; uploading an itch build does not
automatically publish a devlog.

The wording candidate is now reconciled with main
`d95449bf5b3d990e64ec84a374adc7608d3e78c9`. The JSON is unchanged from the
reviewed wording revision. This composition preserves main's PR337 picking and
PR340 runtime/test/atlas changes without adding new completed-note claims for
either. Its new combined source requires its own ordinary CI; the earlier
natural-payment failure remains retained evidence, not an established cause.

## Publish an approved version

These steps can update the live [itch.io channel](../../.github/workflows/release-itch.yml)
and [Firebase Hosting](../../.github/workflows/deploy-firebase.yml), even for an
exact-source prerelease tag. The GitHub prerelease flag does not isolate those
sites from players. See the [single-tag Preview plan](../roadmap.md#current-state).
If the approval is for an isolated Preview or any approved target has no
verified delivery route, stop before creating the tag. A live Web-only release
does not meet that scope.

1. Update [the game version](../../game/project.godot) and [release notes](../../game/data/release_notes.json) in a reviewed PR. Both versions must match; release notes must be marked `released`, describe the changes, and have a nonfuture date.
2. Wait for **Check and build Web** to pass on the intended commit. Review the Web build in a fresh browser profile and a separate copied-save profile. Leave real player data untouched.
3. Only after publication is approved, create and push one new tag, such as **`v0.1.6`**, at that exact reviewed commit already in `main` history. Later changes on `main` do not block this fixed tag. Never move or reuse a release tag.
4. With the reviewed common-tag route enabled, watch **Check and build Web** produce the common tag receipt, then **Qualify Firebase release** produce the complete packet with the trusted embedded itch wrapper and qualified Firebase surfaces. **Release Web to itch.io** publishes that exact `itch-wrapper`; Hosting uses the completed qualification receipt for compatible update metadata and publishes the qualified Root and `/itch/` surfaces. Verify that the intended wrapper is actually selected for browser play on itch.io. Common source/atlas/packed-startup qualification occurs once. Each platform retains its own outcome; one platform success does not establish the other delivery. See [qualified artifact reuse](qualified-artifact-reuse.md).
5. Verify [the live game](https://siowyiyou.itch.io/little-leaf), including fresh and copied-save startup. Successful upload processing does not replace browser, persistence, rendering or audio checks.

Only a newly created normal `vX.Y.Z`, single-lowercase hotfix `vX.Y.Z[a-z]`, or exact-source `vX.Y.Z-pre.<8 lowercase hex digits>` tag can qualify. The SHA form requires the committed `X.Y.Z-pre` family, explicit prerelease flag and exact full source; an all-digit hash remains opaque. Normal/hotfix versions retain numeric/base-letter ordering. Uppercase, multiple-letter and build-metadata tags are rejected. Common publication additionally requires a known immutable current baseline tag and forward source ancestry; unknown legacy labels stop for inspection. Ordinary merges, PRs and manual status/build runs cannot publish. No workflow creates a tag or changes itch embed settings.

## Checks and safety

- The [CI toolchain lock](../../tools/ci/toolchain.json) is the source of truth for the pinned versions of official Godot and Butler and for the matching non-threaded Web template. GitHub Actions are also pinned. Downloads are SHA-256 checked before use. An installer receipt binds the extracted engine and template hashes to those archives.
- Engine tests use disposable copies and synthetic profiles. Local `--local-tools` smoke exports are explicitly ineligible for publication. The export uses unchanged tracked game inputs and gets a packed-resource startup check
- Each Web artifact includes source/test/file hashes in `release-manifest.json`. The publisher downloads that run's exact artifact ID and checks its digest and files
- The required notice at `docs/art-audio/third-party/GODOT-AA-LICENSE.txt` is copied to the Web artifact as `GODOT-AA-LICENSE.txt` and included in its hashes
- The [itch workflow](../../.github/workflows/release-itch.yml) grants repository read access. It scopes the Butler key to the approved publishing step or the [read-only channel status check](#read-only-itch-diagnosis); the diagnostic version and help probe runs without credentials. Raw Butler output is suppressed.
- One release runs at a time. Avoid simultaneous manual itch uploads or multiple queued release tags; GitHub keeps only one pending run by default

## Memory acceptance for affected releases

Renderer, export/runtime, cache and lifecycle changes require the
[memory regression standard](../testing/memory-regression.md). Ordinary CI runs
the fast deterministic lifecycle check; a focused browser soak, relevant repeated
scene/reload/resource cycles and post-GC memory/capacity trends are a separate
release gate. Use a matched control and justified budgets, record exact hashes
and live-versus-retained counts, and retain unsupported paths as gaps. A short
three-minute pass supports a candidate without proving every leak absent.
Keep this work proportionate; do not add long soaks to every PR or weaken the
existing CI/toolchain/atlas/save gates. An urgent shorter diagnostic must remain
explicitly unqualified against the longer gate.

## If a release stops

- **Missing/invalid secret:** review its name and permissions personally; never print the value
- **Version mismatch or unmerged commit:** correct metadata or merge the reviewed source first
- **Pending itch build or unknown live version:** inspect the existing upload before trying again
- **Same/newer version already exists:** no upload occurs. An intentionally approved recovery needs a separately reviewed release; there is no automatic rollback override
- **Upload error or timeout:** the build may already be on itch. Check its build ID and channel before retrying; the script never retries an upload automatically

Status requests have a 60-second limit, the upload attempt ten minutes, and processing observation another ten minutes within a 30-minute job. Protect repository write/tag access: workflow code cannot defend against a compromised maintainer. Optional protected tags/reviewer settings are not changed by this pipeline.

[Godot export](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html) · [Exact Godot, Web template, and Butler download URLs](../../tools/ci/toolchain.json) · [Butler uploads](https://itch.io/docs/butler/pushing.html)

## Latest reconciliation

Each tag publishes its own source-only GitHub Release independently, initially without changing Latest. A separate promotion job rereads all release API pages and qualifies the highest normal numeric/single-letter release against main ancestry and exact tagged metadata. Delayed older runs therefore cannot downgrade Latest. Unknown Latest, API failures or moved tags stop promotion. Existing release content remains unchanged; an idempotent rerun may repair Latest through this separate verified reconciliation.

Only promotion uses the shared concurrency group, with `cancel-in-progress: false` and GitHub's documented `queue: max` (up to 100 pending jobs, not unlimited). If an excess pending promotion is canceled, another reconciliation sees all already-published releases; tag publication itself is independent. This serialization does not lock manual maintainer edits outside the workflow.

Reference: https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency

## Platform boundaries and historical records

- [Firebase release staging alignment](firebase-release-alignment.md): completed itch receipt selects the exact released runtime; automatic qualification is separate from production cutover.
- [CrazyGames adapter/export contract](crazygames-variant.md)
- [Trusted itch preview](itch-trusted-preview-candidate.md): preparation is separate from hosted acceptance and publication
- Historical [CrazyGames slice](history/crazygames-split-ledger.md), [release-metadata ownership](history/split-draft-ownership.md) and [10a overlay provenance](history/010a-release-overlay-provenance.json)
- [Asset permissions and required notices](../art-audio/README.md)

Use the [roadmap](../roadmap.md) for current readiness and authorization. Historical ledgers describe their pinned source/date, not the current shipped tree.

### Read-only itch diagnosis

In the [itch workflow](../../.github/workflows/release-itch.yml), leave `qualified_run_id` empty for a read-only status check on `main`. A nonempty ID requests a publishing retry, not a diagnosis. Use that path only with release approval; a successful retry can enter the existing Hosting qualification. See [Shared tag qualification and independent platforms](#shared-tag-qualification-and-independent-platforms) for the required receipts. Neither request confirms player delivery. The diagnostic first runs checksum-pinned Butler `--version` and `status --help` without credentials, then uses the existing credential solely for `--json status siowyiyou/little-leaf:html5`. The artifact records numeric exit codes, whitelisted error categories and verified channel identity, without raw command output, headers, URLs or credential values. HTTP debug is stripped. A successful diagnostic job does not establish publication or authorize a publisher retry. Preserve its exact workflow run/attempt alongside the original failed release evidence.

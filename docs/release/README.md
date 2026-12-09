# GitHub Web builds and releases

## Unified tag delivery candidate

**Draft. Unified delivery is unavailable.** The candidate can inspect and
qualify evidence, but it cannot publish unified Web builds or attach desktop
downloads. Enabling `LITTLE_LEAF_UNIFIED_RELEASE` does not enable these writes.
Keep it unset during review. The existing separately approved legacy stable
Web route is unchanged. Do not push a tag to test the candidate, dispatch a
legacy retry as a substitute, or mark the unified release ready.

The future goal is one separately approved version tag on an exact eligible
commit in `main`, delivering all five required targets: itch.io, Firebase,
Windows x64, macOS ARM64 and Linux x64. iPhone and iPad Safari remain Web
acceptance surfaces, not additional downloads. A source Release, an upload,
a public byte match and actual player acceptance are distinct results. A
qualified packet, a green PR or approval to review or merge is not approval
to activate publishing, create a tag, retry a write or roll back.

A Preview may have unfinished features, but the delivered build must be
stable and playable and pass the normal gameplay, stability and save checks.
A Preview may be public when separately approved. Preview scope, release
channel, GitHub Latest promotion and approved destinations are separate
decisions. Staging or isolation describes a destination, not what Preview
means. Neither a Preview label nor a prerelease flag authorizes a change to
any live destination, staging route or Latest.

The unified Preview route is currently unavailable. An isolated rollout
would need approved and verified separate Web destinations and matching
desktop distribution. A SHA prerelease does not enter the unified stable
plan, and GitHub's prerelease flag does not isolate the legacy live Web
destinations. Stop before creating a tag for an unsupported scope.

### Candidate evidence and approval boundary

- **Exact source and retained packages.** The ordinary **Check and build
  Web** run binds the integrated source and original Web package. A successful
  **Qualify exact-main desktop downloads** push run on that same commit must
  supply all three original ZIPs and their validation records. PR smokes on
  all three platforms are test evidence only, not retained release suppliers.
  The macOS ARM64 ad hoc signature proves neither Developer ID signing and
  notarization nor Gatekeeper acceptance of a downloaded app.
- **Read-only desktop plan.** The candidate inspects the existing Release,
  revalidates the tag, exact source and tree, qualified run and retained
  archives, and checks existing asset identities and public hashes. It emits
  a canonical plan with a digest, not a delivery receipt. The plan binds the
  release ID, requested scope, exact targets and package digests, supplier
  run and attempt, and expected existing asset state. A conflict or expired
  artifact blocks inspection; do not rebuild or replace the original bytes.
  A manifest-only plan requires all three downloads already verified.
  A public hash check of an existing download does not restore an expired
  supplier archive or qualify replacement bytes.
- **Approval signatures.** Unified common qualification checks the pre-tag
  owner signature carried by the annotated tag against the exact source,
  proposed version, stable destinations and supplier identities. The tag
  message has three lines: `little-leaf-release-authorization-v1`, the
  base64-encoded canonical approval JSON, and the base64-encoded detached SSH
  signature. Candidate code also verifies a separate publication signature
  before an absent desktop asset can be uploaded. The published asset scope
  includes the Release ID, tag object, source, package identity and expected
  absence. Both scopes expire within 24 hours and use distinct signature
  namespaces and reviewed signer files. A workflow input, feature flag,
  token or candidate-generated plan cannot grant approval by itself.
  The release owner still needs to enroll the public keys through a reviewed
  policy change and protect that policy and the writer workflow on main.
  On the exact clean eligible checkout with full history and freshly fetched
  main, `common_tag.py pre-tag` inspects the unused proposed tag and existing
  suppliers and writes the canonical scope. Supplying the corresponding
  detached approval also emits the annotation for a protected tag creator.
  The command never writes a Git ref. The common tag check revalidates the
  annotation before issuing qualification evidence.
  Before mutation the publisher must recheck the approved snapshot and stop
  on drift. A manually retried asset or manifest is separate scope and needs
  fresh explicit approval bound to that exact operation. The attachment
  command accepts a signed approval for one exact operation from the
  reviewed main Release workflow. macOS additionally requires the exact
  signed, notarized and stapled ZIP from its qualified supplier.
- **Unified GitHub operations.** In the existing GitHub Release workflow,
  `source-plan` reads the exact common run, rendered notes hash, tag object and
  current Latest for review. It lists all five destinations, identifies the
  qualified common Web packet and reads the original three desktop archives
  for their SHA-256, member inventory and runtime evidence. Prepare the
  Firebase and itch plans separately to establish their exact provider states.
  The protected `source` operation requires a matching
  signed grant and reads back the Release without changing Latest. The protected
  `desktop-write` operation accepts one owner-approved target or manifest
  attachment. The write job requires the owner-reviewed
  `little-leaf-release-publication` Environment, the pinned owner key
  and the separate `LITTLE_LEAF_GITHUB_WRITER` enablement. It authenticates the
  owner's Environment approval for that workflow run before executing the
  signed operation. The legacy reconciler excludes unified tags from Latest
  promotion, including when a legacy run arrives afterwards.
- **Latest review.** `latest-plan` verifies public downloads on the exact
  candidate Release before it becomes Latest. Use `latest-custody-plan` to
  produce the signed promotion scope from an approved custody summary bundle.
  The plan requires all five
  current delivery and runtime checks, including both verified desktop
  manifest attachments and the separate iPhone and iPad results for each
  Web target. It also requires readback of the common snapshot, the original
  Web packet and all three desktop storage generations. The signed scope
  binds the candidate Release ID, source and
  notes, five destination identities, package fingerprints, acceptance
  runs, custody generations and the observed current Latest. The protected `latest-publish`
  operation repeats those checks under the same release queue. It requires
  matching approval, a newer stable version and eligible source history,
  and independently reads back the resulting Latest. Supply the same custody
  bundle with the promotion approval.
- **Web cutover.** The legacy wrapper still loads `/itch/`. Unified staging
  binds the wrapper and its compiled Firebase frame to
  `/itch/releases/<tag>/<source>/`. The shared packet validates the exact
  tested path, files and frame headers. Future Hosting overlays preserve
  existing fixed directories and reject conflicting contents before creating
  a provider version. The fixed entry must be published and verified before
  itch selects its wrapper. This preparation, hosted verification and
  recovery still need isolated delivery evidence. Unified writers remain
  disarmed and the legacy workflow retains its prior order and gates.
- **Unified Hosting dispatch.** `unified-firebase-plan` reads the active
  release, version, files and configuration and emits the exact publication
  scope without sending writes. `unified-firebase-write` requires that scope
  signed by the enrolled owner, an owner-approved first attempt
  in `little-leaf-release-publication` and the separate
  `LITTLE_LEAF_UNIFIED_WEB_WRITER` switch. A current marker with matching
  provider files and configuration skips publication. Web runtime and
  device acceptance remain separate.
- **Unified itch dispatch.** In the itch workflow, `fixed-plan` reads the
  complete fixed directory, verifies its public bytes against the qualified
  packet and produces the fixed manifest and unsigned readback scope. The
  signed scope is bound to the observed Hosting release and version.
  Then `plan` reads the signed fixed-entry manifest, the current Butler
  channel and the game iframe selected by the public itch page. The protected
  `write` operation verifies a separate signature over that scope and rechecks
  both provider revisions and public iframe selection before the one permitted
  upload. An inaccessible page or ambiguous iframe stops the operation.
  The workflow requires an approved short-lived Hosting
  reader identity in the repository variable `LITTLE_LEAF_ITCH_HOSTING_READER`. The separate
  `verify_only` request reads the publicly selected wrapper and its hosted
  entry after upload or when investigating an uncertain outcome.
- **Delivery status refresh.** Dispatch the GitHub release workflow with
  `unified_operation: summary` and the existing common tag run ID to read
  delivery evidence without writes. The Web report selects the newest completed
  protected publication request for each platform, checks the approval history and
  qualification identities, and links the original attempt. Firebase public
  readback checks the exact provider release, version, inventory and configuration.
  itch public readback checks the expected upload slot and selected build. These
  observations describe that attempt. Current Web runtime and device acceptance
  require fresh evidence.
- **Uncertain itch upload.** Use `reconcile` in the itch workflow with the
  original protected publication run and qualification run. It reads the
  authoritative upload slot, queued and selected build, and the publicly served
  package. If the original response supplied a build ID, a verified match
  resolves that attempt. If the response was lost, the settled approved slot,
  exact selected version and matching public bytes can establish current
  delivery with upload attribution still open. The summary reads the same
  provider revision and bytes again before accepting current delivery.
  Physical Safari acceptance still binds to that revision. Reconciliation sends no
  upload, including when the current channel differs or the old baseline remains.
- **Read-only fixed-entry evidence.** The [fixed-entry verifier](../../tools/release/fixed_entry_evidence.py)
  is not a publishing command and has no trusted approval reader wired by
  default. The qualified reader downloads the authentic common supplier
  variant, matches the signed fixed manifest to its embedded inventory and
  observes the exact entry, asset bytes and effective headers against one
  active Hosting release. That observation is not an authorization, a
  browser pass or a promise of future availability. Unified Web and desktop
  publishing stay disabled until the relevant trusted approval issuer and
  scoped delivery checks are reviewed and verified. Fixed Web delivery also
  requires actual browser startup and save readback on the approved route.
- **Player evidence.** Exact public entry bytes alone do not establish
  startup, rendering, audio, save or account behavior. Keep iPhone and iPad
  Safari checks separate and use approved isolated test profiles. A missing
  required destination or acceptance result leaves overall delivery
  incomplete.
- **Current desktop readback.** The summary independently checks the
  requested stable Release is still GitHub Latest, reads each original
  public download, and verifies its asset ID and digest. A newer release
  leaves the earlier observations historical. Successful byte readback is
  reported separately from downloaded-package runtime acceptance. When
  all three packages match, the summary also reconstructs the expected
  manifest and SHA-256 list and checks both public attachments.
- **Web public readback.** The Firebase and itch workflows check the selected
  entry against the qualified manifest, including the fixed Firebase directory
  alias and every served asset in the selected release surfaces. Receipts
  retain the asset digests and effective response headers. Firebase verifies
  `no-cache` on `/index.html` and `no-store` on `/hosting-release.json`, with
  the root alias recorded separately. For itch, the
  verifier rereads the selected iframe after checking the bytes. The summary
  shows the inventory fingerprint as evidence from that publication attempt.
- **Current Web readback.** A manual `summary` refresh independently checks
  each current provider selection, reads the original qualified Web packet
  and verifies the current public assets and headers again. The optional
  `LITTLE_LEAF_WEB_CURRENT_READBACK` switch uses the approved short-lived
  Hosting reader and the existing Butler key for `status`. The report
  retains fresh readback evidence for each independently verified target.
  Its `report.json` includes a row for each of the five destinations, even
  when evidence is incomplete. Qualification, scoped approval, upload
  confirmation, processing, public readback, runtime acceptance and workflow
  outcome are reported separately. A failed workflow can still have an
  unconfirmed provider outcome.
  Overall delivery passes once both current Web targets have reviewed iPhone
  and iPad Safari results, all three current desktop downloads have runtime
  acceptance, and both desktop manifest attachments verify.

### Physical Safari observations

For each Web destination, run Safari on a physical iPhone and a physical
iPad with approved synthetic test profiles. From the public launch page,
record startup, create a disposable save, close Safari fully, reopen and
verify that the same save loads. The recording should identify the device,
OS and Safari versions, launch URL, loaded runtime entry and release marker.
Use the fixed Firebase frame entry for the itch runtime. Keep real accounts
and saves out of screenshots, recordings and disposable profiles.

In the GitHub release workflow, `safari-plan` takes the exact tag and its
common run ID with one Base64-encoded JSON observation. Supply
`target` (`web-firebase` or `web-itch`), `device` (`iPhone` or `iPad`),
`device_model`, `os_version`, `safari_version`, `method`
(`manual-physical-safari`), `profile` (`synthetic-test`), UTC `observed_at`,
`launch_url`, `runtime_entry`, `loaded_tag`, `loaded_source_commit`,
`checks` (boolean `startup`, `synthetic_save` and `cold_reopen`),
`evidence_url` (a GitHub attachment or repository Actions artifact URL),
and the recording or archive's `evidence_sha256`.
The workflow derives the scope from the latest authenticated publication
receipt containing the provider revision and public inventory. An Actions
artifact link is checked against its repository run, artifact ID and
authenticated archive digest.

The owner checks the original recording and its SHA-256, signs the scope
and approves the exact run in the `safari-accept` Environment. The operation is gated by
`LITTLE_LEAF_SAFARI_ATTESTATION` and uses only read permissions. Summary
refreshes show the newest verified device observation for each destination
separately. Historical device evidence does not certify a newer provider
selection or replace fresh Web readback. Simulator and desktop WebKit
results stay with browser CI.

### Unified recovery and ownership

Firebase, itch and GitHub attachment writers record the pending operation
before sending it. Each receipt update replaces the previous file only after
the new bytes have been flushed. If the update fails, use the last complete
receipt to inspect provider state before considering a separately approved
retry.

GitHub source Release creation also retains its exact approved scope before
the create request. If the response is lost, the workflow independently
checks the Release ID, tag, title, notes and Latest baseline. An exact
match records a verified Release with the original create response
unconfirmed. A missing or conflicting Release keeps the pending receipt
for inspection.

Configure `little-leaf-release-publication` to require review by the repository
owner alone, allow the owner to review a run they opened, disable administrator
bypass and limit deployments to `main`. The owner manually approves the exact
run in GitHub. An agent may prepare scopes and request a run. Only the owner can
give the signed grant and approve the Environment job.

The owner keeps one dedicated SSH private key offline. Review its public key
and record it on `main` in `tools/release/allowed-signers` as
`little-leaf-release <SSH public key>`. Separate namespaces
`little-leaf-pre-tag-v1` and `little-leaf-publish-v1` and separately signed
scopes keep tagging and publication approvals distinct. Keys and credentials
stay with the owner or in their designated protected secret storage.

Once the Environment and owner public key are enrolled, dispatch
`authority-plan` on main to download the two read-only probe scopes. Each
scope binds the exact workflow source and tree and uses the
`verify-release-authority` operation. Sign each with its existing stage and
namespace, then pass the canonical envelope and detached signature to
`authority-pre-tag` or `authority-publish` on that same main commit. Before
the protected job starts, the first job uses GitHub's approval history to
verify that the exact run is rejected for missing Environment approval. It
retains that result in `scopes.json`. The protected job authenticates the
owner's approval of the same run and records acceptance of the correct grant
and rejection of missing signatures, a different source, changed scope, the
other stage, tampered signed bytes and the expiry boundary. It uses only read
permissions and needs no release tag, provider credentials or writer switch.
Keep the two original workflow attempts as authority evidence. The owner
can reject a separate probe request to exercise the Environment denial.

In the GitHub release workflow, `tag-plan` accepts an explicitly proposed
stable tag and the full eligible main commit SHA. It reads the existing Web
and desktop qualifications and emits the precise pre-tag scope for review.
The separate `tag-create` operation requires the owner's Environment approval
and the matching signed pre-tag scope. It checks the original
supplier artifacts and tag availability again before a single push, then
reads back the tag object, annotation and commit.
Tag qualification then uses the exact signed Web and desktop supplier
attempts, even when another qualification starts on the same commit.

The workflow uses a separately approved GitHub App installation, scoped to
the repository and Contents write access, to let the normal tag-push
qualification start. The App ID and private key are configured through
`LITTLE_LEAF_TAG_APP_ID` and the protected
`LITTLE_LEAF_TAG_APP_PRIVATE_KEY`. `LITTLE_LEAF_TAG_WRITER` separately gates
that operation. Before enabling it, protect release refs so only the
approved tag App may create them and updates or deletions are blocked.
A failed push retains the proposed object and unconfirmed
status for operator readback. Tag creation leaves publication for a separate
signature and approval.

The exact-main macOS distribution supplier has a separate
`little-leaf-macos-signing` Environment. An enabled
`LITTLE_LEAF_MACOS_DISTRIBUTION_SIGNER` selects that job on the first main
push attempt. The job checks the owner's Environment approval for the source
commit before handling Apple credentials. Configure this Environment for
owner-only review and `main` using the same settings as publication. The signing configuration
binds the fingerprint and team with `LITTLE_LEAF_MACOS_DEVELOPER_ID_SHA1`
and `LITTLE_LEAF_MACOS_DEVELOPER_TEAM_ID`, and the App Store Connect key
and issuer with `LITTLE_LEAF_MACOS_NOTARY_KEY_ID` and
`LITTLE_LEAF_MACOS_NOTARY_ISSUER_ID`. The corresponding protected secrets
are `LITTLE_LEAF_MACOS_SIGNING_P12_BASE64`,
`LITTLE_LEAF_MACOS_SIGNING_P12_PASSWORD`, and
`LITTLE_LEAF_MACOS_NOTARY_KEY_BASE64`. The signing job uses an ephemeral
keychain on a hosted ARM64 runner. It records the submission ID and the
submitted ZIP digest before waiting for Apple, then staples and tests the
final archive. Unified tag preparation requires the protected supplier
attempt. Activation and real Apple validation require owner approval.

Desktop custody planning reads the original supplier artifact and prepares an
exact, destination-bound approval scope. Approved capture copies the existing
Actions ZIP and checks the bytes returned by the custody provider before
issuing evidence. Recovery checks the sealed receipt and the exact Release,
then restores only a missing target from those original bytes. An attachment
requires its own publication approval. Capture the common snapshot while its
Actions packet is still readable. A desktop recovery can read the signed
snapshot after expiry and recheck the original tag, source, run and jobs.
The custody workflow can retain the originals as soon as the tag is
qualified, including before a GitHub Release exists. The signed recovery and
publication scopes identify the approved
Release when one is available. GitHub Release dispatch
`custody-plan` emits a scope for review. Select `none` to plan the common
snapshot or pick one desktop platform to plan that supplier's original ZIP.
The protected `custody-retain` request requires that signed scope and the
separate `LITTLE_LEAF_CUSTODY_WRITER` switch. Its short-lived identity comes
from the approved `LITTLE_LEAF_CUSTODY_WIF_PROVIDER` and
`LITTLE_LEAF_CUSTODY_SERVICE_ACCOUNT`.

An owner supplies `LITTLE_LEAF_CUSTODY_DESTINATION` as
`gcs.<project-number>.<minimum-retention-seconds>.<bucket-name>`. The bucket
must enforce private access and a locked retention period beyond the original
30-day Actions retention. The writer creates content-addressed objects with
a create-only precondition, reads back the exact generation and verifies the
byte length and SHA-256. It retains the verified receipt in the same bucket
and reports its locator. Desktop and common snapshot receipts retain the
original capture grant, signature, approval time and owner review.
Recovery authenticates the original completed capture job and verifies the
signed scope at its original approval time before reading the stored packet.
The bucket and identity still require owner approval and real qualification.

Web custody uses the same bucket and create-only transport. With the exact
tag and common run, pass Base64 JSON containing `qualification_run` to
`web-custody-plan`. Its scope identifies the original first-attempt Firebase
qualification archive, source, tree and manifest. `web-custody-retain`
requires the signed scope and protected approval, copies the Actions ZIP
before expiry, and reads back the bytes and receipt at their exact storage
generations.

To check recoverability for one Web destination, pass `qualification_run`,
`target` (`web-firebase` or `web-itch`), `common_receipt` and `web_receipt`
to `web-custody-restore-plan`. The pointers use the recorded `id`, `digest`
and `bytes` of each receipt. Add the signed `read_grant` and `read_signature`
for that scope and the signed `common_grant` and `common_signature` from
the common snapshot before dispatching `web-custody-restore`. The protected
reader checks the original capture approval, verifies the exact retrieved ZIP
and revalidates both the common and Web qualification. This yields one
target's recovery evidence.

To use those original bytes in a provider operation, pass the same signed
bundle as `web_custody_inputs` plus its exact `tag` and `common_run_id`.
Firebase uses its existing unified plan or write operation with the original
artifact ID, manifest hash and expected Hosting baseline. itch uses its
existing fixed-entry plan, publication plan, write or reconciliation. Each
provider workflow authenticates its protected review and the target-bound
read scope before retrieving the original ZIP. The existing provider
current-state, fixed-entry, publication approval and readback checks apply
to a retry using custody.

Desktop recovery uses the retained common and platform receipt pointers.
Dispatch `custody-restore-plan` with the tag, common run and one desktop
target. Supply `custody_recovery_inputs` as base64 JSON with `release_id`,
`common_receipt`, and `desktop_receipt`. Each pointer carries the reported
receipt generation ID, digest, and byte length as `id`, `digest`, and `bytes`.
For `custody-restore`, add the base64 signed recovery scope and signature as
`read_grant` and `read_signature`, and the signed common read scope from
the snapshot capture as `common_grant` and `common_signature`.
The protected reader identity comes from
`LITTLE_LEAF_CUSTODY_READER_SERVICE_ACCOUNT`. The workflow revalidates the
original archive and current Release, then emits an exact attachment scope
for an absent asset or verifies an already-present download.

To deliver an absent asset, `custody-publish` reads the same approved
generations again and requires the owner's Environment approval, the GitHub
writer switch, and the separately signed attachment scope. Existing identical
assets are verified without another upload. Conflicting bytes or a changed
Release stop recovery for inspection.

`summary` finds the latest protected publication or custody run for each
desktop target and authenticates its receipt against the exact common
qualification and reviewer evidence. A fresh public readback checks the
stable Latest Release, attachment ID, byte length and SHA-256. This path can
verify current download bytes when the original supplier ZIP is unavailable.
Downloaded-package runtime acceptance remains separate.

Before either desktop writer sends an attachment request, it records the exact
signed scope and protected review in the workflow artifact. If the response or
readback is lost, the next summary can use that journal from the newest
protected attempt. The writer records a confirmed attachment ID before public
readback. Without a response, matching provider metadata and downloaded bytes
verify the attachment without attributing it to a particular upload. An absent
asset leaves the current outcome unconfirmed. Recheck the selected Release and
request separate approval before any retry.

After a scoped desktop publication, dispatch `desktop-download-accept`
with the exact tag, common run and platform. The protected, read-only job
authenticates the publication receipt and hashes the actual public download
before starting it on a native runner. It checks startup, a synthetic save
and cold reopen. macOS additionally verifies Developer ID, the stapled
notarization ticket, and Gatekeeper distribution assessment against the
downloaded application. No export or repackaging is involved. The report
refresh uses this runtime receipt only while the current Release ID, asset
ID, package size and SHA-256 still match.
When the common Actions packet has expired, include its retained
`common_receipt` and signed `common_grant` and `common_signature` in
`custody_recovery_inputs`. Also include the `acceptance_grant` and
`acceptance_signature` for the selected platform's `download_acceptance_scopes`
entry emitted by the common snapshot capture. The workflow reads private
custody in preparation and passes only the publicly downloaded ZIP and its
verification receipt to the native runner.

If the common Actions packet expired, use the protected read-only
`custody-summary` dispatch. Supply the original run and tag, and pass the
`common_receipt` pointer with `common_grant` and `common_signature` for the
snapshot, and `summary_grant` and `summary_signature` for the
`summary_read_scope` emitted by common snapshot retention.
For full release custody readback, include `desktop_receipts` keyed by
`windows-x64`, `macos-arm64` and `linux-x64`, with an exact retained receipt
pointer for each. Use `custody-summary-plan` with the common and desktop
pointers to obtain the combined scope to sign as `summary_grant` and
`summary_signature`. The summary verifies each original capture receipt and
locked archive generation. Its package SHA-256 must match any verified
public ZIP for that target.
To use the original Web ZIP too, include `qualification_run` and
`web_receipt`. Run `web-custody-summary-plan` with the receipt pointers to
derive a separate Web summary read scope, then include the signed
`web_summary_grant` and `web_summary_signature` in the summary bundle.
The refresh authenticates that archive once and reuses it for both current
Web readbacks. Each provider's publication and runtime receipts are still
required.

Before the delivery and runtime receipt artifacts expire, run
`evidence-custody-plan` for the exact stable tag and common run with
`custody_recovery_inputs` containing an `evidence` list of `run_id` and
artifact `name` pairs. Select the original Firebase, itch, desktop, and
device acceptance receipts needed for the report. The protected
`evidence-custody-retain` operation uses its own signed scope to copy each
original Actions receipt ZIP and confirm its exact storage generation.
Preserve the returned catalog pointer.

For a protected `custody-summary`, add that pointer as `evidence_receipt`
and use `evidence-custody-summary-plan` to derive the catalog read scope.
When receipts were captured at different times, use `evidence_receipts` with
the original catalog pointers in the summary plan. This lets a report use
earlier accepted targets and a later recovered target after their Actions
receipts expire. Each catalog is authenticated separately. Overlapping
catalogs must agree on the same run, artifact and storage generation.
Include its signed `evidence_summary_grant` and `evidence_summary_signature`
alongside the common snapshot and optional Web packet grants. The report
still selects the applicable runs through the current GitHub inventory.
The catalog supplies bytes only for the exact selected runs, and the
existing provider, desktop and device verifiers revalidate their contents.
The historical receipts still require independent current provider readback.
Before issuing the summary or Latest plan, the report rechecks which
protected request is newest for each Web target. A newly queued write leaves
the earlier receipt available as historical evidence and withholds current
verification for that target. The signed Latest scope records the original
publication runs, including when readback came from a later reconciliation.
The protected writer checks both runs again immediately before promotion.
It also reads the current provider revisions and re-downloads the selected
public entries to compare their hashes and effective headers with the signed
scope. The unchanged Latest baseline and a still-valid approval are required
after these reads.
Missing records and conflicts leave the affected destination unverified.

If the original itch upload receipt expired, use
`evidence-custody-itch-reconcile-plan` with the tag, common run,
`evidence_receipt`, `qualification_run` and `original_publication_run`.
Provide the signed scope as `itch_reconciliation_grant` and
`itch_reconciliation_signature` alongside the catalog pointer in
`evidence_custody_inputs` on the protected itch `reconcile` dispatch.
Use the separate `web_custody_inputs` grant if the Web packet expired too.
Reconciliation binds the archived receipt to the exact protected upload and
checks the current provider build and public bytes. A newer write attempt
before or during readback prevents verification of the older receipt.

For a Firebase write with an uncertain outcome, run
`unified-firebase-reconcile` with the original qualification and publication
run IDs. The protected workflow uses the approved Hosting reader. It checks
the live release and finalized version, configuration, file inventory and
public assets against the original prepared packet. It reports a matching
original version separately from a confirmed write response. When a rollback
response is lost, it checks the originally approved baseline configuration,
file inventory and public marker. An exact old version can be observed under
a new release ID without attributing the rollback to the original request.
A still-current baseline also triggers a read of the original staged version
ID, when known. The report distinguishes incomplete or unavailable staging
from an exact finalized candidate or a conflicting finalized candidate. An
unconfirmed creation with no ID stays unresolved. These observations remain
read-only and never count as publication or authorize a retry.
A changed baseline or newer publication requires inspection.
If reconciliation finds an exact finalized candidate while the original
baseline is still current, supply its original write run as
`original_publication_run` on `unified-firebase-plan`. The recovery scope
includes the original receipt hash and finalized Hosting version. Once the
owner signs and approves it, submit that scope with the same original
run on `unified-firebase-write`. The writer confirms that this is the newest
request and that the original attempt immediately precedes it. It rechecks
the finalized configuration and complete inventory, then activates that
version in one request. It skips new version creation, file upload and
finalization and retains the existing smoke, rollback and public readback
checks.
If the original receipt expired, use `evidence-custody-firebase-reconcile-plan`
to sign a catalog read scoped to that exact write, and supply
`firebase_reconciliation_grant` and `firebase_reconciliation_signature`
with the pointer as `evidence_custody_inputs` for reconciliation or protected
finalized-version recovery. The separate
`web_custody_inputs` grant can restore an expired qualification packet.

Only read-only inspection is available for this unified candidate. For an
authenticated unified packet, **Release Web to itch.io** on `main` can read
back the public selected wrapper and matching tag-bound Firebase entry.
Choose the original exact `qualified_run_id` and `verify_only=true` on a
first-attempt request. Require the retained matching verification receipt;
a missing or mismatching receipt fails, even if another job is green.
The distinct **Verify qualified itch** run title does not enter the legacy
Hosting publication bridge. This check does not use Butler publication
credentials or write to either provider. A mismatch calls for inspection,
not a repeated upload or a deployment workaround.

Release engineering owns the retained evidence, QA owns browser/device
acceptance, and the release owner reviews exact scope and authorization.
Nothing here approves an isolated Preview, broader publication, or live
recovery. For a separately authorized legacy release only, use the existing
procedures below.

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
The steps below are for a separately approved legacy release only. They do
not activate or qualify the unavailable unified path. If the approval is
for an isolated Preview or any approved target has no verified delivery
route, stop before creating the tag. A live Web-only release does not meet
that scope.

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

In the [itch workflow](../../.github/workflows/release-itch.yml), leave `qualified_run_id` empty and `verify_only` false for the existing read-only status check on `main`. A nonempty legacy ID with `verify_only=false` requests a publishing retry, not a diagnosis. Use that path only with specific release approval; a successful retry can enter the existing Hosting qualification. See [Shared tag qualification and independent platforms](#shared-tag-qualification-and-independent-platforms) for the required receipts. Neither legacy request confirms player delivery. The [unified readback](#unified-recovery-and-ownership) is a separate exact-packet check; it does not enter that publishing bridge. The diagnostic first runs checksum-pinned Butler `--version` and `status --help` without credentials, then uses the existing credential solely for `--json status siowyiyou/little-leaf:html5`. The artifact records numeric exit codes, whitelisted error categories and verified channel identity, without raw command output, headers, URLs or credential values. HTTP debug is stripped. A successful diagnostic job does not establish publication or authorize a publisher retry. Preserve its exact workflow run/attempt alongside the original failed release evidence.

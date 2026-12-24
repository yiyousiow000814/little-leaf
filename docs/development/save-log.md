# Save diagnostics and connection recovery

## Validated import and unfinished work

The save contract accepts versions 1–13 and 15–17. Version 14 is foreign.
The model validates ownership, inventory, actors and receipts before replacing
live state. All native, Web and explicit imports must pass the same checks.
Keep original bytes for recovery. A rejected import cannot replace the live
café or trigger a fresh start.

- Wall formats 1 and 2 use the original shell receipts and hosted openings
  only during decoding. The building codec checks the full-height supports
  against the same decoded segments, then projects them to installed edges.
  Formats 3 and 4 read the grid directly. The host resolver still serves old
  inputs and authored previews. It is not a second live wall inventory.
- Before v7, infer dining pairs from occupied seats and adjacent loose pieces.
  From v7, require the recorded membership ledger. Keep owned benches and the
  original cost basis, including historical oak prices, when regrouping.
- A normal new café includes its cashier. Pre-v13 visits have no ticket.
  While included checkout is pending, each new visit also retains direct
  payment until it leaves. Placing the register affects future arrivals only.
  Storing a deployed register does not grant direct payment. Both payment
  paths post once through the same ledger. Only a valid cashier token may
  complete a register visit.
- Pre-ledger sink jobs convert to queue entries before runtime attachment.
  A cleaner retains the fraction washed. Carried dishes and started gestures
  stay with their owner until handoff or the next step boundary. A new
  tabletop task belongs to a waiter. Restoring a current queue cannot enqueue
  the same dish again or reset its progress.

## Google cloud startup policy (2026-10-15)

The user-approved Google startup policy always loads the validated server save.
An old pending or damaged device journal must not block the cloud read, upload
itself, open a local/cloud chooser, or become an offline fallback. A failed cloud
read is an explicit error; a confirmed absent document is the separate fresh
account case. Guest/local play retains its existing independent save policy.

Google uses UID-scoped working rows in `little-leaf.firebase-cloud-journal.v2`,
with its own archive, recovery and choice keys. Earlier account rows
and their original archive bytes remain untouched. Each new Google startup,
including takeover, replaces its working baseline only after server validation,
account/ownership checks and local CAS. Pending working progress is not restored
on a later startup. Ordinary saves after startup still use revision/digest CAS,
writer epoch fencing and exact archive checks. A modern validated cloud origin
needs no invented migration archive; an actual later legacy-to-grid migration
protects the exact loaded cloud record through the existing archive writer.


Open **Settings → Log**. **Copy log** copies this session's bounded diagnostic
history. Copy it **before refreshing or closing**, then copy the new session's
log after reopening. Logs are kept only in memory and are never sent anywhere.
If clipboard access fails, the read-only text is selected for manual copying.

The log distinguishes these stages:

- `read_result`: browser storage supplied a source, opaque profile fingerprint,
  and revision. `read_accepted`: the game validated and loaded that result.
- `save_requested` / `save_validated`: requested and passed the existing checks.
- `save_submitted`: submitted and still pending; this is **not success**.
- `save_confirmed` (vault): IndexedDB completed the write transaction.
- `save_accepted` (controller): the game accepted the durable acknowledgement.
- `save_failure`, `read_failure`, `save_skipped`, and `save_queued` distinguish
  failures, suppression, and waiting behind another request.

A completed transaction does not guarantee a browser will keep storage forever.
Comparing the source, fingerprint, revision, and origin before and after a reset
helps identify what happened. The latest read remains in the header after older
history rolls off the 240-event limit. Native builds identify codec acceptance
separately and do not claim browser durability.

Only bounded event types, error categories, timestamps, app version, revisions,
and opaque fingerprints are recorded. Web context includes only the current
origin, top-level/embedded status, referrer origin if available, and a bounded
browser name/version. No save payload, wallet amount, full profile identifier,
URL path/query/hash, raw error message, credentials, or external telemetry is
included. There is no clear-save control or additional persistent storage.

A closed connection can be reopened once only when transaction creation fails
before any write transaction exists. The existing schema, profile identity,
revision, checksum and complete prior state must still match. The original
pending save is then committed with another atomic conflict check. A failure
after a transaction starts is never replayed. Reopening never creates a missing
authority, changes a save schema, or clears progress.

Ordinary save results, storage bytes and operation order are checked against
reviewed pre-diagnostic main e9fcf09. Historical 0.1.8 compatibility remains a
separate real-browser gate. Diagnostics and Inbox projection do not grant coins;
Inbox reflects a receipt only after the accepted durable revision.

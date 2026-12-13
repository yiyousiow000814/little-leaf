# Gameplay benchmark admission

Run the controls once per source, renderer and device. The qualified path in
`paired.py --witnesses` runs them automatically before pooling. A diagnostic
report provides costs only. Retain the independent original-path review and
the approval for each exact renderer configuration separately.

Use the same staged project, pressure bake, device, viewport and engine for
four independent launches into fresh directories. Set PERF_SCENE to
`pan_GEi` for the timing run, `watch_pan_GEi` for each of two replay runs,
and `fault_pan_GEi` for the negative run. Preserve the suppression receipt
and film even when the fault launch exits unsuccessfully. Never include that
launch, baking, preparation or a replay in a timing pool. Preserve all three
full checkpoints, the montage and result.json for each visual witness.

Obtain the SHA-256 of the reviewed reference package with
`verify_frames.reference_digest(reference_directory)` during review. Pin that
value in the manifest. Recomputing it from unreviewed input on each run
would discard the review boundary. To check the controls alone, from this
directory with Pillow and NumPy installed, run

```sh
python test_integrity.py timing replay reference fault --reviewed-sha256 "$REVIEWED_SHA256"
```

The manifest for paired.py contains a controls object with keys
`measured`, `replay`, `reference`, `fault` (directories relative to the
manifest) and `reviewed_sha256`. Its timing object maps each unique timing
directory name to its own replay, reference, reviewed_sha256,
independent_review and artwork. Only record accepted reviews after actual
review. Supply paths ending in result.json to --control and --trial.

A successful control requires an intact positive triplet and a matching
fault run. Eight actual captured frames independently replace the corresponding
clean replay frames in temporary copies. This prevents a blank world from
masking a missing vehicle, chair, actor, wall, terrain, ring or motion defect. A
separate digest-only substitution checks changes between thumbnail samples.
The eight numbers in faults_rejected count changed thumbnail pixels.
Ten receipt mutations cover configuration, coverage, camera, assets,
preparation, suppression, duration count, clock, visibility and run reuse.

All readbacks and injected faults belong to visual runs. A replay cannot
exclude a transient failure unique to the timed run. A defect common to both
witnesses still needs original-art comparison. No output here grants approval
for an incomplete action set or replaces device, interaction and lifecycle QA.

## Reviewed texture budgets

Use `test_geometry_budget.py` for synthetic rejection checks. A sheets timing
entry in the independent witness manifest also requires `geometry` (a path
relative to the manifest) and `geometry_sha256`. That digest covers the
reviewed JSON file. Its review must be accepted. Bind reference to the exact
reviewed_sha256, scenario and assets to the timing supervision record, camera
to camera_digest, and adapter to the measured GPU. The limits object has the
same keys as one geometry_runs entry from diagnostic pooling. Counts for each
coverage field must match. The two asset dictionaries contain individual
ceilings. A missing asset in the budget grants zero fallback calls. Changes in
the expected workload, geometry, cost ceilings or identities need review.
Do not convert diagnostic output into an accepted budget automatically.

World shape builds count new retained world-shape nodes during measurement.
Builds, binds and sorts include warmup. Poses count the live solver callbacks,
pose_layers count requests resolved from the W part atlas, and actors counts
full-body sheet passes. Character CPU covers sheet selection, character
dispatch and deferred native pose callbacks. It excludes motion sampling,
ordering, child draw submission and GPU work. A zero replay-adapter phase on
the native backend does not establish a zero character cost.

Review sampling, antialiasing and intentional artist changes separately from
defects. Lost layers, frozen motion, clipping, seams, physical contact and
interaction errors remain blockers. The wall test uses solid interior
witnesses and injected gaps. It grants no authority to replace references.

Station passes are part of the reviewed coverage inventory. The budget
rejects legacy and fallback keys for stove, sink and beverage even if a
counter disappears or a limit attempts to allow the effect. Older receipts
without station coverage belong with their original verifier. Run
`python test_geometry_budget.py` for synthetic mutations.

For exclusive diagnostics run `python trace_live.py SOURCE_STAGE NEW_STAGE`
outside the project data tree with a fresh disposable destination. Run the
same isolated WM texture command against NEW_STAGE and rank its receipt
with `python trace_live.py PATH/TO/result.json`. Nested timers subtract child
scopes. The per-frame sum must reconcile to within 100 microseconds. Keep
traces separate from speed samples, witness references and acceptance.

## Native controller and sustained service

Use the imported, isolated Windows W stage from the fixed comparison.
Never point a stage or output at a working project or a player profile.
Leave the machine foreground and unrecorded. The runner creates a private
profile per launch, uses --fresh-review and verifies suppressed writes.
Keep the original SyntheticMain fixture unchanged for historical comparison.

    python service_stage.py SOURCE_STAGE NEW_STAGE --sustained --run NEW_RESULTS
    python service_curves.py NEW_RESULTS NEW_CURVES

Set GODOT_BIN to the pinned console engine. Use fresh paths. Add --events to
the first command for a separate diagnostic round with nested timers.
The four coarse scopes and the additional event scopes measure wall time.
Never combine the rounds. Omit --sustained and --run for fixed-step native
replay. Use that stage with trace_live.py SOURCE NEW --deep to audit the
idle scan. Supply --fixed-fps 60 only on fixed runs, and -- --fresh-review
on all native launches. A deep trace changes overhead and gets its own hash.

An open shift ends on the first frame at or beyond 300 real seconds.
The camera repeats every 30 real seconds. Initial staff/guest counts are
4/2, 22/30 and 74/30. Guests can leave. Samples begin on frame index 0 and
repeat on the first frame at least 250 ms later. The verifier checks elapsed
time, simulation clock, guest identities and staff totals against each
expected tick, and requires evidence of each service stage and turnover.
No fixed population refill or artificial tick compensation is applied.

CSV frames are one-based. Tick means Godot process frame. Simulation time
is the game clock. FPS uses frames per elapsed second. The trailing line
includes the entire frame crossing the one-second boundary. Percentiles
use nearest rank. Low FPS is the reciprocal mean duration of the slowest
ceil(N/100) or ceil(N/1000) frames. The longest streak sums consecutive
frames over 1/60 second. Counts use strict thresholds in microseconds.
Outputs remain available when final coverage checks reject a round.
Only exit code zero passes these diagnostics. Independent gameplay,
reference, platform and performance gates still apply.

## Layout routing and resident inventory

Set LEAF_ROUTES=1 for both arms of a routed comparison. Remove it for both
arms of the old profile. LEAF_ROUTE_REPLAY=1 records SHA-256 digests of
serialized worker and guest state each frame, for separate fixed replays
only. Timing admission rejects replay instrumentation. Run check_routes.gd
with the pinned debug engine against an imported candidate to exercise the
original searches as an independent oracle, including mid-cell movement,
Cancel, wall changes and workface rotation.

Unchanged routed interiors must retain one graph, packed profiles and
unchanged legacy cache counts. Inspect fallback_searches separately from
setup and unsupported cases. Settled pressure keeps static builds, bindings
and dirty counts unchanged. Real service can move chairs. Both require one
live presentation update per measured frame and a nonempty installed world.

## Scaling diagnostics

Use the same fixed native stage recipe from service_stage.py for each revision.
The axes in scaling.py resize the *diagnostic* roster after installing the
same closing layout. The setup block describes the seed. Verify the live
counts before, after and on every frame. Synthetic runs deliberately share
starts and exceed admission. The existing 64-ring display limit remains.
Neither synthetic nor resized cases certify visual coverage.

```sh
python scaling.py OLD_NATIVE OLD_PROBED --run OLD_RUNS
python scaling.py NEW_NATIVE NEW_PROBED --run NEW_RUNS
python scaling_report.py OLD_RUNS NEW_RUNS comparison.json
python scope_pair.py NEW_NATIVE NEW_WHOLE
python -m unittest discover -s . -p 'test_*.py'
```

Use fresh external directories. Each repeat reverses order, with 16 warmup
and 48 timed frames per cell. Keep both repetitions. Report medians of
per-run statistics and adjacent differences divided by added actors, never
a pooled percentile. Categories are disjoint comparisons. Each 48-frame
P99 equals that run's maximum. Visits count loop entries and named probes
in selected methods only. A missing probe is not proof of constant cost.
Exclusive scopes include instrumentation, including exit counters outside
the inner inclusive clock. Use scope_pair.py with the ordinary 150-frame
fixed driver to time whole callbacks without child timers. Use untimed-code
native stages for frame comparisons and separate witnesses for replay.
The five-minute active service protocol above remains required.

## Fixed trajectory isolation for #557

Prepare a fresh imported asset stage with the same binaries as the fixed
W104M and WM runs above. With GODOT_BIN set to Godot 4.6.3 debug, run from
tools/diagnostics/asset_stage using absolute paths outside the checkout.

    python service_stage.py ASSET_STAGE FIXED_NATIVE
    python run_isolation.py FIXED_NATIVE NEW_RESULT
    python -m unittest discover -p "test_*.py"

Use an uncapped visible desktop. For software use a separate Linux result
directory under Xvfb and set LIBGL_ALWAYS_SOFTWARE=1, GALLIUM_DRIVER=llvmpipe
and LP_NUM_THREADS=4. Pass --software and verify the adapter in the receipts.
This wrapper records locally on each host. For byte-identical cross-host
inputs copy the Windows frames.bin and use launch() with that tape instead.
Budget at least 1 GiB for the two diagnostic recordings plus stage copies.
Never ship these recordings or use a recorded identity as an art key.

The two timing passes reverse case order. Separate diagnostic passes check
nested scopes and route hashes. Static holds simulation and motion at warmup
while the camera still follows the fixture. Simulation keeps live service,
traffic and station effects but bypasses all human motion and painting.
Backdrop and sprites restore the world and ambient pedestrian sprites.
Only sprites adds ordered cafe bodies including recorded reach planes.
Neither processes live poses, ground rings or order bubbles. Presentation
restores live motion and the full painter from recorded state without
main simulation or UI processing. Complete runs both. Compare sprites
against backdrop to isolate the marginal cost of cafe bodies. The difference
between presentation and complete includes the rest of Main processing.

Use setup_cpu_ms only as a subset of native rendering. The pre/post draw
interval includes synchronization and is not a GPU timer. Diagnostic arms
must never enter geometry acceptance, replace sustained service, or be
exposed as gameplay options. The collector currently requires atlas rig
poses and fails closed on unsupported actor command streams.

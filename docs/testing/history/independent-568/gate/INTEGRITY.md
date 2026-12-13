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

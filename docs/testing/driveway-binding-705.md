# Driveway, dirty-seat cue and binding preview

[Review #705](https://github.com/yiyousiow000814/little-leaf/pull/705) targets 0.1.11. The parking and mobile follow-up checks used runtime 4e681924. No release or deployment.

## Mobile sign

The sign follow-up used runtime `da4d216e`. Compare the normal opening at 1360 × 880 with touch-emulated Chrome at 390 × 844 and 844 × 390. The flying leaf and first flash meet the painted lower-right sprig before the centre lights up and CLOSED appears. Tapping the sign changed CLOSED to OPEN on both phone layouts. The tap area remains 80 × 44. Physical phones remain unverified.

## In-game checks

- [Driveway #668](https://github.com/yiyousiow000814/little-leaf/issues/668) keeps vehicle ownership in the simulation. The exit route uses the next bit above the even guest ID’s low bit to choose the near or far lane. Both turns are saved. Drivers walk between cars to the paved path behind the stalls and cross on the public stripes. A reserved crossing stops approaching walkers at the curb while those already on the stripes continue. Loading an old route validates its exact waypoints and projects the driver onto the corresponding new segment.
- For a 1× desktop replay, start a fresh café, fund the parking purchase, open normally and pan to the entrance at 30 FPS. The first driver walked behind the bays at 20 s. Near and far turns appeared around 71 s and 90 s. The test sweeps 288 cases covering the four bays, entry and both exits at 30 or 60 Hz. It checks turning continuity, clearance beyond twice the vehicle footprint radius, curb stops and clearance time for a slow walker. These checks do not establish all possible pedestrian interactions.
- [Dirty table #666](https://github.com/yiyousiow000814/little-leaf/issues/666) keeps the original bubble size, plate, filtering and position. A frown based on the earlier #638 motif appears after 12 seated simulation seconds. A controlled dirty-seat fixture held cleanup through the threshold then released it. Check the two states at 1× against the ordinary wait cue. No change to payment, scoring or ordering.
- The desktop candidate passed 138,039 checks across 14 suites. Run the integration runner with a disposable output directory and the official Godot 4.6.3 binary in GODOT_BIN.

```sh
python tests/run_integration_candidate.py --output "$OUTPUT" --only test_cloud_settings test_cloud_recovery_ui test_parking test_parking_render test_parking_decor_ui test_parking_service test_parking_validation test_environment test_environment_scope test_outside_queue test_ambient_traffic_culling test_street_pedestrians test_street_endpoints test_street_service_save
python tools/ci/preflight.py
python -m unittest discover -s tests/geometry_qa -p 'test_*.py'
```

## Local Google binding #692

The candidate adapts the receipt and selection logic retained in closed #156 (0f808c81). The earlier background-settlement branch and its rules are excluded. Only an explicit top-level Firebase staging call with `local_binding=True` offers device play and Settings → Bind Google account. Default exports do not load the binding modules. The preview refuses protected records. No change to Auth configuration, Firestore rules or live data.

The compiled diagnostic uses a test-only autoload to open Settings and locate the actual game button. Chromium clicks it. The local vault, session, save adapter, browser IndexedDB and selection UI run with synthetic Google and Firestore SDK calls. The diagnostic uses a disposable loopback port and verifies that another origin has no profile. Players see the source, coins and save time. The dialog hides addresses and revision numbers. The touch run opens Settings in portrait, taps the native button, checks for overflow and 44 px button targets in 320×568, 390×844 and 844×390 layouts, cancels, and selects a saved café. Browser emulation does not qualify physical phones. Only the same browser profile and origin can supply the local café. There is no automatic transfer from itch, another host or a desktop save.

The test denies sign-in, cancels, changes the remote head before selection, loses a write acknowledgement, retries offline and online, repeats an action, chooses each complete café and starts from an empty cloud. It checks the preserved local record, prior cloud archive, full chosen payload and write count. After continuing into the confirmed account the café reopened with 1,200 coins, with its verified profile. The alternate café contained 9,000 coins. Hosted consent, real cloud enforcement and production recovery still require separate qualification.

Use an absent BINDING_WEB_OUTPUT directory, GODOT_BIN and the official web_nothreads_release.zip in GODOT_WEB_TEMPLATE. Set PLAYWRIGHT_MODULE and CHROMIUM_PATH for a sandboxed Chrome installation. Keep the generated Web probe, disposable profiles, screenshots and logs outside the repository.

```sh
node tests/persistence/google_binding.js
python tests/tooling/test_firebase_build.py
python tests/diagnostics/build_google_binding_web.py
node tests/diagnostics/google_binding_native_web.js
BINDING_PHONE=1 node tests/diagnostics/google_binding_native_web.js
```

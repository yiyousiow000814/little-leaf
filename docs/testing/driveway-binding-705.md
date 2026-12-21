# Driveway, dirty-seat cue and binding preview

[Draft review #705](https://github.com/yiyousiow000814/little-leaf/pull/705) targets 0.1.11. The desktop and Web checks used the runtime at e9a082bc. The follow-up roster change adds the two binding checks to the expected preflight count.

## In-game checks

- [Driveway #668](https://github.com/yiyousiow000814/little-leaf/issues/668) keeps vehicle ownership and route timing in the simulation. The presentation shares the near lane, steers continuously and reverses out of the bay. At 1× the eye should follow the same vehicle across the turn. The 30 FPS capture uses a fresh profile with the parking purchase funded and the camera panned to the entrance. Guest arrivals and movements run through Main. The test sweeps 192 traffic phases and directions at 30 or 60 Hz. It requires more than two footprint circumradii between centers. Pedestrian right of way is separate.
- [Dirty table #666](https://github.com/yiyousiow000814/little-leaf/issues/666) keeps the original bubble size, plate, filtering and position. A frown based on the earlier #638 motif appears after 12 seated simulation seconds. A controlled dirty-seat fixture held cleanup through the threshold then released it. Check the two states at 1× against the ordinary wait cue. No change to payment, scoring or ordering.
- The desktop candidate passed 121,515 checks across ten suites. Run the integration runner with a disposable output directory and the official Godot 4.6.3 binary in GODOT_BIN.

```sh
python tests/run_integration_candidate.py --output "$OUTPUT" --only test_cloud_settings test_cloud_recovery_ui test_parking test_parking_render test_parking_decor_ui test_parking_service test_parking_validation test_environment test_environment_scope test_outside_queue
python tools/ci/preflight.py
python -m unittest discover -s tests/geometry_qa -p 'test_*.py'
```

## Local Google binding #692

The candidate adapts the receipt and selection logic retained in closed #156 (0f808c81). The earlier background-settlement branch and its rules are excluded. Only an explicit top-level Firebase staging call with `local_binding=True` offers device play and Settings → Bind Google account. Default exports do not load the binding modules. The preview refuses protected records. No change to Auth configuration, Firestore rules or live data.

The compiled diagnostic uses a test-only autoload to open Settings and locate the actual game button. Chromium clicks it. The local vault, session, save adapter, browser IndexedDB and selection UI run with synthetic Google and Firestore SDK calls. The run used http://127.0.0.1:54418 and checked that http://localhost:54418 had no profile. New runs select an ephemeral loopback port. Only the same browser profile and origin can supply the local café. There is no automatic transfer from itch, another host or a desktop save.

The test denies sign-in, cancels, changes the remote head before selection, loses a write acknowledgement, retries offline and online, repeats an action, chooses each complete café and starts from an empty cloud. It checks the preserved local record, prior cloud archive, full chosen payload and write count. After continuing into the confirmed account the café reopened with 1,200 coins, at revision 2 in this run. The alternate café contained 9,000 coins. Hosted consent, real cloud enforcement and production recovery still require separate qualification.

Use an absent BINDING_WEB_OUTPUT directory, GODOT_BIN and the official web_nothreads_release.zip in GODOT_WEB_TEMPLATE. Set PLAYWRIGHT_MODULE and CHROMIUM_PATH for a sandboxed Chrome installation. Keep the generated Web probe, disposable profiles, screenshots and logs outside the repository.

```sh
node tests/persistence/google_binding.js
python tests/tooling/test_firebase_build.py
python tests/diagnostics/build_google_binding_web.py
node tests/diagnostics/google_binding_native_web.js
```

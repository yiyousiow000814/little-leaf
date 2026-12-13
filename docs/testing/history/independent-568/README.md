# Little Leaf independent engineering review · 13 December 2026

[Start here for #568](HANDOFF.md) · Historical evidence only. Do not merge this branch.

**Keep the CPU change local. Neither candidate meets the frame objective.** The owner closed the movement question. Temporary overlaps and pass-through are legitimate at 1.8 cells/s. Retain existing static restrictions, work positions, contact timing and resource ownership. Foundation and Performance were notified. The prior [movement evidence](../enforcement/README.md) is historical only. No movement patch, avoidance, new clock, economy, renderer activation, remote branch or release action.

## Gameplay CPU

Local f8293d70d515035091a10a8018dd3dca720d683e on a7e3fc28. Main 79660b1f has the same original game tree fdaa593e. Independent from Draft #563. The [four-file change](candidate.patch) skips layout hold searches for guests without checkout cells. Hover skips inactive records, the second UI tree search and dry pieces too far away horizontally to touch. The dry-piece test is conservative under rotation because its unscaled ground radius is under half a cell and height affects only screen Y. Actual press, release, occlusion, settlement and reward checks still use the original full painter. No extra cache, navigation, simulation scheduling or resource lifetime changes.

The staged tests matched the checkout byte for byte. [Native cleanup](final-manual_ground_cleanup/native.log) passed 293 checks including manual pointer eligibility, stationary occlusion, art, original rewards, scene and audio teardown. [Claims](final-work_claim_policy/native.log) passed 199 including held owners, departing guests and no-cell lookup counts. [Order reach](final-order_reach/native.log) passed 108. No real save was used. Full PR CI was not requested or run.

Godot 4.6.3, Windows RTX 3090, 1360 × 880, 60 fixed simulation steps per second with uncapped presentation. [Runner](run.py) uses the retained supervised harness in original live WM/WLM mode for game CPU isolation only. No opt-in asset renderer. The same four lightweight controller spans were added in both arms. Input, service and periodic refresh are inside the controller. No screenshot readbacks during timing. 48 warm frames after any service setup, then 150 post-draw intervals per run. The [paired gate](gate/verify_frames.py) and [analysis](score.py) checked two separate visual witnesses per arm and workload, fresh source stamps, endpoints, camera and all 150 frame hashes except the existing FPS rectangle. All eight clips agreed within workload. Service snapshots including the wallet, guests, staff and tasks hashed identically at the end. This is paired parity evidence, not owner approval.

| Workload, A original to B local | Input mean ms | Service mean ms | Controller mean ms | Complete P95 ms |
|---|---|---|---|---|
| Ordinary ABBA plus BAAB, 600 frames each | 0.361 → 0.308 | 1.006 → 1.487 | 1.661 → 2.250 | 79.521 → 96.490 |
| Ordinary BAAB alone, 300 each | 0.244 → 0.127 | 0.739 → 0.768 | 1.167 → 1.101 | 26.122 → 28.579 |
| 52 actors BAAB, 300 each | 0.360 → 0.196 | 5.782 → 5.502 | 6.415 → 5.967 | 84.860 → 86.417 |

The first ordinary block varied greatly even across controls (94.255 and 31.327 ms P95). It remains in the [raw summary](score.txt). The reverse block is shown separately to avoid attributing host drift to gameplay. Both 52-actor B controller means beat both A means, but frame P95 did not improve. Neither a causal frame regression nor a release benefit is established. Every measured interval exceeded 14.17 ms. No claim of character CPU at or below 1 ms. Do not promote this change, #562, #563 or the old floor-query trial on this evidence.

## Independent #557 check

Frozen runtime 1f690ed8, Main a7e3fc28, package 41fe226e53c9cced9e0d95dc33ec94affa663a065ea0abd728d6e305fed27d68. Tested the opt-in wall and steam path only. The optional clothing pack was absent. See [live575](live575) and [live577](live577). The [offline comparison](live575.py) checks matching endpoints, renderer, cameras, recorded package and actual asset bytes with the existing verifier. The wall pack is 7808948f6d94e98008e84e2b223dc2a54de2f754ade9670b3ac038bcd4b51164. Steam is 59f0c9bbd982fcffd3a2a899cc1a4b29837dc40ad24983156044bf0c1361e5d5.

[Windows service](verify575.py) matched all 150 masked full frames across four distinct replays, including prior problem offsets 27 and 101. All 84 wall slices rendered with zero fallback and ribbons enabled. Visual sample review showed furniture, staff rings, steam, diners, wall joins and floor. The 104-actor Windows zoom control matched at three checkpoints. These do not establish every action, layout or interaction. The [existing integrity suite](controls.txt) on the same source rejected eight injected faults and ten invalid receipts in the dedicated pan_GEi fixture. It does not prove the complete live configuration on other devices.

[Measured P95](times.txt) in ms over 300 frames per arm. Only Windows service has both matching visual witnesses and passed the paired check in [this audit](live575.txt). Other rows remain timing diagnostics.

| Platform | Ordinary original → wall | 52 original → wall |
|---|---|---|
| Windows | 28.104 → 36.335 | 87.217 → 79.675 |
| Chrome | 31.4 → 26.6 | 99.2 → 115.0 |
| Software | 53.982 → 48.694 | 116.390 → 108.462 |

Windows service engine peak rose 166.15 → 166.99 MiB and pressure 225.53 → 226.42 MiB. Service replay node delta was +493 in all four clips. Engine memory rose in both controls and candidates during the short window. This cannot prove steady-state retention or scene teardown. Web engine counters returned zero and cannot establish memory use. Long lifecycle evidence, full action and interaction coverage, and paired visual proofs on every platform are outstanding. Windows service and Chrome pressure tails block acceptance independently of those gaps. No character-only budget can be inferred from controller or whole-frame times.

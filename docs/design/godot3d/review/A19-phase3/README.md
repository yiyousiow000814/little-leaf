# A19 #2012 tea pavilion — isolated exact native author verification

**PASS: source-byte staging, native Godot 4.6.3 import, unchanged author resource checker, and the unchanged author's 47 isolated physics checks. HOLD: production mounting, original-world retirement, actual player/world approach, rendered appearance and hardware performance acceptance.**

No production game checkout or branch was changed. Nothing was mounted in the real world. No A18 rooms, other houses, terrain, grass/shadows (B50), light or materials were changed. No render or FPS measurement was made.

## Exact source and runtime locks

- Tested source: `cca6c8423bc466744c7b1478a3a7225f58262d04`; tested runtime: `76e0bba5ea80bd017304fdd93f364bbd6d88db69`.
- Rechecked latest author `9bb71e7425ab48522f65096fa9ed42067ec46134`, tree `7886ef5f7e97506ae351217e0a64c0cc31aa150b`.
- Rechecked runtime `552374ecca040b5d8b253b08e5f65681c6b97598`, base tree `62ea11209e176081cf93ffa2e76197b8df51fc72`.
- All 867 exact file hashes, the two original route proof files, and the exact game project source file are unchanged between tested and rechecked refs. The original 605 pavilion paths are still exactly the same (zero additions or removals). No new destination pathname or case-insensitive pathname conflicts at the rechecked runtime.
- 605 original pavilion files + 256 recursively reached common shared files = **861 original new files** (82,657,015 bytes). Six existing game dependencies = 14,029 bytes, reused unchanged. Total tested paths = **867**. These are the exact source closure from the preceding audit; no entire 1,507-file shared directory, A18 activation, or separate modern-appliance sample folder was copied.

### Portable inert candidate

`a19-create-tree-861.json` contains **861 exact GitHub create-tree elements** (only the 605 pavilion and 256 reached shared originals, not any modified/generated/game files), based on the exact runtime base tree above. File size 126,741 bytes; SHA-256 `d0e660037be8170c47e3b6ceb647d04a4afe37d1cd6da7714fc4fd8fe6e49181`. It is an unexecuted input artifact for a separate inert review branch. `a19-inert-index-info.txt` provides the same exact source Git mode, blob SHA and game path for independent checking. The source/runtime path and byte lock manifest is `a19-install-manifest.tsv`.

No proposed element modifies an existing game path. None adds a mount/activation, project settings, loader changes, old owner retirement, generalized visibility, or B50 changes. Do not apply these inert entries directly to the production PR. Verify current base and explicit authorization before any future candidate integration.

## Native engine and isolated test fixture

Authoritative release: [Godot 4.6.3 stable](https://godotengine.org/download/archive/4.6.3-stable/). The official Linux x86-64 release archive (71,806,687 bytes) was verified against the official release SHA-512:

```
a035258da32b77f966a5376f9fa29c30a6adde826a85ba918e1605bd1fc9823eba7d85f1dd5e748956bd2ba72827c0025ffa11bb82aec91128c407a2e723c99c
```

Archive SHA-256: `d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3`. Extracted local binary SHA-256: `f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3`. Reported engine: **4.6.3.stable.official.7d41c59c4**.

Staged original source bytes and six current runtime bytes into a fresh, isolated project with the same game GL Compatibility renderer configuration and shader globals from original game/project.godot (Git blob `6582d4baf1b2ad280dd00e7b14f75ddcd440dc1b`), but deliberately without its main scene, startup images or production autoload configuration. Fixed 60-Hz physics. Local author scene only; no production map, old geometry, or world stream entered the fixture. The helper project.godot is QA-only, not any element of the review tree.

## Actual verification results

| Gate | Result |
|---|---|
| Verify source Git object IDs / byte sizes | 867/867, 0 failures |
| Verify isolated staged bytes before engine import | 867/867, 0 failures |
| Native Godot 4.6.3 headless editor import | Exit 0; imported 85 source assets (69 PNG + 16 GLB); 0 ERROR/WARNING |
| Author unchanged check_2012.gd | Exit 0; 548 pieces and author success line; 0 ERROR/WARNING |
| Author unchanged isolated physics harness | Exit 0; 47 passed, 0 failed; no error/warning |
| All original staged bytes after import and tests | 867/867 unchanged; 0 changed, 0 missing |

Commands (substitute actual local fixture path; no production game):

```sh
godot4.6.3 --headless --path <isolated-game> --editor --import
godot4.6.3 --headless --path <isolated-game> -s res://rooms/qiaotou_2012/check_2012.gd
godot4.6.3 --headless --fixed-fps 60 --path <isolated-game> -s <author-walk.gd> -- <author-route.json>
```

The unchanged author checker Git blob is `6fbb6170b75878d6d3af6d6b5264b9067d203177`. It verifies the 548 tracked pieces in ten rooms, mesh presence / surface counts under its authored traversal, the three room light/floor resources, the 31 source exterior collision children and the 12 required outside nodes. Actual stdout, preserved in logs:

```
里面 548 件
全部对
```

Author's original exact local route fixture files:
- `docs/design/world/共用脚本/试走.gd`, blob `629c201e2fac4caf0e5ed9d4a400a7ebb9b9bffb`
- `docs/design/world/codex/桥头村/茶亭_2012/程序/试走_2012.json`, blob `4c4d355ceaef9f3b5a73bfa3d9aa0c773a88ee65`

These source scripts were copied byte-for-byte to the separate QA folder, not added to the inert game tree; no implementation, thresholds or path rules were changed. The author's route test instantiates the pavilion only in its isolated root with its defined flat/sloped ground fixture, with room hiding disabled solely as the original test specifies. It uses the actual 1.7 m-high, 0.28 m-radius CharacterBody3D, 50-degree floor max angle, 0.01 m safe margin, 0.25 m snap and the author's 0.20 m step-up, at fixed 60 Hz. Its 18 actual walk checks (7 blocked/closed, 11 pass/open) and 29 flood/reachability goal checks (12 ground floor, 17 upper floor) all passed. Actual stdout:

```
一楼 走得到约 33.1 平方米
二楼 走得到约 26.1 平方米
合格 47，不合格 0
```

That is genuine **local physics fixture** evidence, not integrated-world collision, player navigation, final stairs/threshold alignment, NPC traversal, visibility, texture color, visual quality or FPS. Fixed-fps mode accelerates deterministic simulation; these are not measured display frame rates.

Godot generated 16 GLB .import sidecars, 7 scratch .uid files, one QA-only project.godot and 191 .godot cache files (30.79 MiB). These are explicitly excluded from the inert candidate. All original 867 authoritative bytes remained unchanged after all checks. In particular, never overwrite existing game's script/shader UID metadata with scratch-generated versions or copy .godot caches.

## Remaining hold and safe next step

The separate inert review branch may contain only the original authorized assets; it intentionally does nothing in the actual game. Full gameplay validation requires a separately approved, narrowly scoped mount/retirement plan, using the previous A19 phase-2 exact owner/244-face evidence. Preserve the 7,602 outside-path faces, actual utility pole/wire, unrelated scenery and every other building; check the old dedicated 2012 yard/tree components versus the new complete author scene before removing any unlisted aspect. Retire old 2012 entries/sill/room only with the correct new complete outside/inside scene and verified shared collision/visual ownership. Never mount A18 or touch B50 grass/shadows.

Native independent reviewer must then check real game approach/terrain and old duplicate suppression, actual room unload and door behaviors, day/night matched views, 47 routes in the integrated game, and the original three separate 60-second 1920x1080 hardware tests, with author threshold >1% frames over 16.67 ms requiring stop. The current phase does not fulfill those full-game checks or authorize a production merge.

## Evidence

- `a19-create-tree-861.json`, `a19-inert-index-info.txt`, `a19-install-manifest.tsv`: pinned exact inert asset entries, source/target hashes and byte sizes.
- `a19-latest-lock-check.json`, `qa-source-lock.json`: tested and rechecked source/runtime and QA locks.
- `stage-preimport-verification.log`, `godot-import.log` / `.exit`, `author-checker.log` / `.exit`, `author-routes.log` / `.exit`: original engine logs and exit statuses.
- `postimport-original-verification.json`: post-test byte verification and excluded generated file inventory.
- `author_walk.gd`, `route_2012.json`: exact author QA harness inputs, reproduced verbatim from the pinned source for the reviewer only.
- `fixture-project.godot`: QA-only project configuration. Not an asset tree element.

No mount, old packet retirement, gameplay modification, production commit or push made.

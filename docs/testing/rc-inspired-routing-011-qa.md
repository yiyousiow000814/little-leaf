<a name="littleleaf-0111-八方向寻路合成-qa-计划"></a>

# LittleLeaf 0.1.11 eight-direction routing: synthetic QA plan

> Technical design/QA contract with dated source evidence. Current scope, ownership, code/test/visual/merge/release status live in the [roadmap](../roadmap.md). Earlier pending/accepted statements below retain their original freeze date; they do not override the current wardrobe foundation hold or routing candidate status.


Date: 2026-10-09. Status at that date: **The test specification is written; the checks below had not run and did not count as passed.**

Dependency: [original routing design](../design/rc-inspired-routing-011.md). Create fresh, replayable fixtures; never use player saves or production cloud services. Record each case's seed, map and actor data, expected and actual result, command, and exact source tree. Native, Web, and CrazyGames are separate acceptance targets.

<a name="a-搜索土地墙与-footprint"></a>

## A. Search, land, walls, and footprints

| ID | Synthetic scenario | Required checks |
|---|---|---|
| N01 | Empty 8×8 floor: cardinal, diagonal, mixed, and identical origin and goal | Costs are 10/14; (0,0)→(3,2) costs 38. Identical origin and goal explicitly returns found with zero cost. |
| N02 | Exhaust small fixed-seed maps and random furniture and walls | A* cost matches Dijkstra on the same graph; independently validate each segment; replay is stable. |
| N03 | Solid or unowned start/goal; unreachable room | Distinguish invalid from no_path; no endpoint inside furniture; budget exhaustion is pending. |
| N04 | A→D diagonal with only B blocked, only C blocked, both blocked, and neither blocked | Only the last case allows the direct diagonal; no shortcut across unowned corners outside the graph. |
| N05 | Block each edge A–B, A–C, B–D, and C–D in isolation | Any blocked edge forbids the diagonal. An empty diagonal edge key does not establish passage. |
| N06 | Joined walls, T walls, half-walls, and wall-end thickness | No corner cutting, seam crossing, or entry into wall thickness; validate the actual segment and clearance. |
| N07 | Fixed shell present with empty built_walls | Cross only through a door or a legitimately removed shell segment. |
| N08 | Four doorway orientations and diagonals near jambs | Pass through the legal opening before turning. A clear edge center does not excuse clipping the jamb. |
| N09 | L-shaped owned land, unowned gap, and public sidewalk | No indoor shortcut through the gap; only the real entrance connects to the permitted public path. |
| N10 | Multi-cell furniture at all four rotations, with overlapping rugs | Full footprint blocks passage; rugs keep their defined walkability; image bounds do not determine collision. |
| N11 | Furniture, wall, or goal revision changes mid-search | Do not commit stale results; update a node on lower g; stale queue entries cannot win. |
| N12 | Equivalent goals and goals with different costs | Apply original business priority first; compare route cost within equal priority, not waypoint count; ties deterministic. |
| N13 | Search budget exhausted, cancellation, and canceled goal | Pending can resume; a canceled task cannot later mutate a new task; no false permanent unreachability. |
| N14 | Cache reaches its limit; color-only and geometry changes | Cache stays bounded; color does not recompute geometry; solid footprint, land, or opening changes invalidate it. |

<a name="b-座位工作点和占用权"></a>

## B. Seats, work positions, and claims

| ID | Synthetic scenario | Required checks |
|---|---|---|
| T01 | Two guests contend for one seat in the same simulation tick | One live owner; loser chooses another target or waits without taking a committed claim. |
| T02 | Guest still on the street or at parking entrance while a table is empty | Assign only after real arrival; no advance seat reservation outside. |
| T03 | Rotated chairs with table blocking one side and chair back blocking another | Use legal approach and docking without crossing the table; eight-way routes do not create eight seating animations. |
| T04 | New guest occupies dirty place before former guest's cleanup ends | One new occupant plus one old cleanup. Keep token, plate and payment separate; new service starts only after cleaning. |
| T05 | Departing guest still beside the chair while another tries to sit; threshold, capacity, and historical cases | Do not split at exactly 0.9 tiles from chair center or 1.3 from table center. Release only after exceeding both strictly, finishing dismount, and meeting all can_split conditions. At 60 ledger entries or on noncanonical historical handoff, keep the original guest unchanged. A legal departing body need not reach the street before release. |
| T06 | Unpaired waiting chair while every dining chair is paired | Only use a real waiting chair; do not overload a dining chair with a second occupancy role. |
| T07 | Occupied work position that another worker only needs to cross | Exclusive work does not make a hard wall; the passer has a route and work retains one owner. |
| T08 | Chef plates and waiter picks up at a shared or handed-off work face | Transfer the same plate once at original contact; no remote diagonal pickup, disappearance, or duplicate production. |
| T09 | Sinks, drinks, and bins in four rotations and on valid alternative sides | Keep appliance-specific legal points; eight-direction motion does not broaden interaction reach. |
| T10 | Front and back checkout sides, queue tickets, and one payment token | Guest and staff sides stay distinct; pay once; passing does not claim the checkout target. |
| T11 | Old token releases late after reuse by a new generation | Old task cannot release the new claim; repeated cancellation and release are idempotent. |
| T12 | Cancellation, closure, timeout, actor removal, and waiting without a path | Revoke only the actor's own rights; preserve old cleanup, parking, carried items, and payment facts; no teleport. |
| T13 | Earlier guest cannot reach a chair but later guest can | Preserve actual-arrival fairness; an earlier unreachable guest does not block every available table. |
| T14 | Waiting candidates at a door, sole one-tile passage, or equipment face | Do not wait in critical passages or service faces; eight directions do not imply a valid bypass. |

<a name="c-跟随软避让时间和重规划"></a>

## C. Following, soft avoidance, timing, and replanning

| ID | Synthetic scenario | Required checks |
|---|---|---|
| M01 | Equal ground distances on cardinal and diagonal routes, with several zoom levels | Ground speed stays constant; one diagonal step takes sqrt(2) times as long as one cardinal step; zoom does not change speed. |
| M02 | 30/60/120 Hz and large delta across several short segments | Arrival stays within defined tolerance; total movement budget spent once; one contact event. |
| M03 | Pause/resume, background, and parking handoff on the same tick | Pausing preserves patience and claim time; parking handoff adds no movement budget. |
| M04 | Two opposing actors in a one-tile lane, three converging actors, and continuing arrivals | No perpetual waiting, infinite replanning, or oscillation. Resume passage after the soft-yield limit. |
| M05 | Lateral avoidance near wall, jamb, or table corner | No offset into solids or unowned floor; return to center if clearance is inadequate. |
| M06 | Offset still active before seating, dismount, or service contact | Offset reaches zero at contact; plate, hand, and equipment anchors match transfer of rights. |
| M07 | Target reassigned while approaching a corner | Join legally from the actual position; no rounding through walls or jumping to a tile center. |
| M08 | Block only a later route segment; separately edit remote furniture | Replan affected segments, not all routes after unrelated changes; no shortcut through walls. |
| M09 | Invalid placement covers a body or future protected segment | Reject atomically without charging, saving, moving the actor, or losing the task. |
| M10 | Crowding that soft avoidance cannot safely resolve | Keep the safe centerline and allow brief visual overlap without negating exclusive claims or static collisions. |

<a name="d-存档与能力边界"></a>

## D. Saves and capability boundaries

For every case, check that the live model has not been partially modified and source save bytes have not been rewritten. Enter new format and version only after coordination; this document assigns none.

| ID | Synthetic scenario | Required checks |
|---|---|---|
| S01 | All supported project save versions, including v15, plus v14 | Read supported versions under original rules; still reject v14; 10a code and artifacts remain unaffected. |
| S02 | Genuine in-flight reception.v1/v2 cardinal routes and structure boundaries | Preserve waypoint order, origin, index, position, waiting, identity, parking and token; no automatic diagonal connection. Legal v1→v2 migration produces empty departures; reject v1 with departures and v2 missing the required departures array. |
| S03 | Mixed legacy cardinal and new octile routes with the new capability | Keep explicit modes and separate contracts; resume legal legacy routes without repeating business events. |
| S04 | Give new diagonal saves to v15/v16 clients and older reception consumers | Fail closed when unsupported. Do not write downgraded data or drop fields. Preserve profile, revision, digest and backup. |
| S05 | New-format round trips on native, Web, Firebase, and CrazyGames | All consumers agree on capability; do not silently replace fingerprint or envelope; synthetic/test environments only. |
| S06 | Diagonal crosses a blocked corner side cell, one of four wall edges, or unowned corner | Reject payload; there must be no load-time bypass of runtime checks. |
| S07 | Diagonal crosses wall between route_origin and first point; forged final chair exception | Reject complete segment chain; do not validate only intermediate points or trust chair ID. |
| S08 | Departing body's mid-route diagonal with original cleanup finishing before or after | One body and identity, correct cleanup ownership, no seat or payment capability; both completion orders round-trip. |
| S09 | Save mixed old and new routes after parking or public-domain handoff | Preserve legal domain, one handoff, normal speed, and no extra guest slots. |
| S10 | NaN, infinity, huge arrays, duplicate claims, or wrong owner/token | Bounded validation and atomic rejection; no partial load or clearing the current game. |
| S11 | Write failure, storage exhaustion, cloud conflict, pending/choice replay, or old client opening new save | Recovery remains usable. Archived route bytes stay unchanged and are not normalized. Block journal/cloud writes until both JS and native support the capability. Do not overwrite new data or expose raw internal errors. |
| S12 | Long pause or offline reload while a body occupies the chair | No wall-clock claim expiry, duplicate seating, or patience reset. |

<a name="e-整合像素与性能证据"></a>

## E. Integration, pixels, and performance evidence

- Rerun existing reception, departing body, direct pickup, old counter compatibility, cleanup, checkout, walls/doors, land, furniture movement, placement, parking, tutorial, save/recovery, and browser suites. Do not remove old invariants to get a pass.
- If eight-direction routing legitimately supersedes a cardinal-only runtime assertion, retain old-format coverage and add versioned assertions. Do not remove old rules globally.
- Capture native screenshots or short recordings: four orientations of chairs/tables/equipment, eight walking directions, two zoom levels, crossing actors by tables and doors, pickup and plate placement, basin-edge washing, and leaving/seating handoff. Record renderer, viewport, animation phase, and exact frame or clip source.
- Export Web and CrazyGames and run the same core actions, storage round trips, close/refresh/recovery, and old-format rejection in real browsers. Native visuals are not a substitute.
- Use fixed synthetic small, expanded, and crowded cafés. Record actor and tile counts, hardware, search counts, expanded nodes, cache hits, search and frame-time distributions, replanning and yield counts, and peak memory. Compare against the same baseline load; do not claim percent improvements without data.
- The cute-character direction has separate art acceptance. Recheck occlusion, foot contact, docking anchors, and wall clipping in combination; a new silhouette must not conceal navigation defects.

<a name="完成门槛"></a>

## Completion criteria

Pure logic, service integration, migration/backward rejection, native pixels, Web/CrazyGames behavior, and timing each need separate results. Mark unrun checks `not_run` and known defects `blocked`; a document or test script is not a pass.

Release does not follow automatically from QA. Even after all checks pass, version and release require separate authorization. This delivery freezes only the plan and design.

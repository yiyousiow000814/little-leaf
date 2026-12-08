<a name="littleleaf-0111餐城启发的原创寻路设计"></a>

# LittleLeaf 0.1.11: Original routing design inspired by Restaurant City

> Technical design/QA contract with dated source evidence. Current scope, ownership, code/test/visual/merge/release status live in the [roadmap](../roadmap.md). Earlier pending/accepted statements below retain their original freeze date; they do not override the current wardrobe foundation hold or routing candidate status.


Date: 2026-10-09. Status at that date: **The user approved the direction; this is a design, not an implementation or acceptance receipt.**

This delivery adds documentation only. It does not change game code, assets, versions, saves, or release status. The 0.1.10a v15 save format and separate verification work remain unchanged. For the shared status with the cute-character direction, see the [0.1.11 design index](history/design-011-approved-plan.md). See the [routing QA matrix](../testing/rc-inspired-routing-011-qa.md) for individual acceptance cases.

<a name="1-目标与边界"></a>

## 1. Goals and scope

Guests and staff should walk naturally in eight directions in the existing 2D isometric café, navigate around furniture and walls, and reliably reach seats and work positions. Actors are not solid tile blockers for one another; subtle visual avoidance may fall back to the original behavior. Routing does not change authority over service, payment, dirty-table cleanup, or entrances and exits.

Keep the art style, camera, character proportions, and asset sources. Separate screen projection from floor navigation: moving up-left on screen may be a cardinal floor edge. All navigation uses ground x/z coordinates.

This work does not redesign reception, change patience or the guest cap, migrate player positions, relax land ownership, adopt physics-based crowd simulation, or change checkout. Eight directions do not give every chair or appliance eight interaction faces.

<a name="2-已核对的本项目基线"></a>

## 2. Verified project baselines

These are frozen local candidates, not live builds or evidence they were merged:

- Combined core and sink candidate: `7983d6141395e0318bb135d4acc8e1a721f49924`.
- Reception and departing clearance candidate: `f70affce6490f55322b9f32a7d94129d670d9187`.
- The reception candidate uses four-direction BFS in `cafe_model.gd::path_between`. `main.gd::_staff_route` has an independent four-direction loop, and `cafe_checkout.gd::path` also owns routing logic. Changing one direction array does not upgrade every actor.
- `cafe_walls.gd::edge_between` accepts only cardinal neighbors. Passing diagonal cells returns an empty edge key, not evidence of a clear path.
- The reception candidate's `cafe_reception.gd::_route_error` rejects noncardinal segments. `reception.v2` already contains travelling departing bodies; their routes must also be validated.
- That reception candidate uses native payload v16. The migration from `reception.v1` to `reception.v2` is separately defined; the service version stays 5. This design cannot assign a version on its own.
- Preserve the distinction between transit and endpoint ownership. Staff work positions, guest seats, checkout positions, and former-guests' cleanup tasks are not interchangeable claims.

Before implementation, the integration owner must recheck these symbols against the latest frozen baseline. Update the adapter map if other work changed an interface; do not overwrite those changes.

<a name="3-原创结构一个导航权威多个任务适配器"></a>

## 3. Original architecture: one navigation authority, multiple task adapters

Introduce a project-owned pure navigation module; the integration owner confirms the final name. The interfaces below are proposed, not existing APIs:

- `NavigationSnapshot`: legal floor, furniture footprints, solid walls and door openings, navigation revision, movement domain, and collision clearance.
- `can_step(snapshot, from, to, policy)`: the sole adjacent-step legality check, shared by search, route validation, placement preflight, and replanning.
- `TaskEndpoint`: task type, resource ID, legal approach cells, final docking segment, facing, required ownership, and exit candidates.
- `plan_route(snapshot, origin, endpoints)`: returns an explicit status such as `found`, `no_path`, `pending`, `invalid_origin`, or `invalid_goal`, with the route, target, cost, and geometry revision.
- `RouteFollower`: follows legal ground segments and limited docking steps. It does not allocate seats, charge payments, transfer plates, or create orders.
- Reception, guests, staff, checkout, chair movement, and departing bodies use the same navigation rules through adapters and keep their existing business state.

Search and save validation must not have separate wall-crossing rules. An empty array cannot mean both already at the destination and no route found. Do not commit a stale plan if the endpoint, actor ID, task token, or geometry revision changed.

<a name="4-地面家具与墙"></a>

## 4. Floor, furniture, and walls

<a name="41-普通格"></a>

### 4.1 Ordinary cells

Every ordinary indoor route cell, including origin and destination, must be owned walkable floor. Register furniture by its ground footprint, not its image bounds or shadow. Rugs and other explicitly traversable items remain traversable. Future multi-cell furniture must cover its full footprint and recalculate it after rotation.

Public sidewalks and parking handoffs keep their existing restricted route domains. Enter the café only through a legal doorway or an explicitly removed wall segment. A tile without furniture is not necessarily walkable: unowned land, roads, flowerbeds, and blank exterior ground do not automatically enter the graph.

Connect the indoor graph to public paths at real entrances. Public paths may initially retain their cardinal or curved routes; eight-direction routing applies only to uniformly validated ground domains. Public paths must not let actors bypass the café enclosure.

<a name="42-正交步"></a>

### 4.2 Cardinal steps

Both neighbor cells must be legal, the destination must have no solid footprint, and the fixed shell, installed walls, and current door openings must allow passage. An empty installed-wall array does not waive shell or entrance checks. Half-walls still block actors.

<a name="43-对角步严格禁止穿角"></a>

### 4.3 Diagonal steps: no corner cutting

From A=(x,z) to D=(x+dx,z+dz), where dx and dz are each ±1, let B=(x+dx,z) and C=(x,z+dz). All conditions must hold:

1. A, B, C, and D are in the movement domain; B, C, and D have no solid footprint.
2. All four cardinal edges, A→B, A→C, B→D, and C→D, allow passage.
3. The actual center-to-center segment A→D passes checks for wall thickness, door openings, and the actor's ground clearance.

This is deliberately conservative: route around any blocked side cell or wall edge. One open L-shaped route is not a substitute for the four-edge check. Do not pass diagonals to the legacy cardinal-edge helper.

Cross a legal opening directly before turning diagonally, once clear of its frame. Do not squeeze diagonally past a jamb. Validate floor and walls for actual short docking segments even when they are presented as animation.

<a name="44-几何修订与缓存"></a>

### 4.4 Geometry revisions and caching

Furniture movement or rotation, wall and doorway edits, and land changes invalidate the snapshot. Visual changes, shadows, decoration color, and pedestrians do not change static navigation revision. Cache keys include at least geometry revision, movement domain, origin, target set, and legality policy. One actor's destination claim must not become a permanent wall for everyone.

Bound caches. Static unreachability may be cached. Dynamic failures, such as a busy actor or temporarily occupied work position, must include an occupancy revision or remain uncached so that release permits a retry.

<a name="5-搜索与路线长度"></a>

## 5. Search and path length

Use original eight-neighbor A*: cardinal cost 10 and diagonal cost 14, with nonnegative extra penalties. For a single goal the heuristic is:

`h = 14 × min(dx,dz) + 10 × (max(dx,dz) - min(dx,dz))`

This octile lower bound matches the 10/14 cost model. With multiple legal endpoints, take the lowest h across them. Do not copy the recovered reference code's Manhattan ×10 heuristic, which does not match diagonal costs. Do not claim that 10/14 is identical to Euclidean distance.

Implementation requirements:

- Keep the best g and predecessor; update on lower g. Use decrease-key or allow duplicate queue entries and discard stale ones. Changing a score without restoring queue order is incorrect.
- Finish when the goal is popped at minimum f. Break ties deterministically, for example by h, fixed direction order, and cell coordinates.
- Bound reconstruction length, guard against predecessor cycles, and reject invalid or non-finite inputs.
- Compare destinations by returned cost or actual ground length, not waypoint count; cardinal and diagonal waypoint counts are not comparable distances.
- If the first implementation uses a turn preference, use it only as a deterministic tie-break at equal cost. If turn cost is included, represent incoming direction in state and revalidate optimality; do not silently change g cached by cell alone.
- Return `pending` when the budget is exhausted, never `no_path`. Chunk large searches with bounds and cancellation tokens. Only exhaustion of the legal graph establishes unreachability.

Use Dijkstra as an independent cost oracle on the same frozen static graph and cost model. Visual avoidance, public paths, and docking are outside that shortest-path proof unless separately shown.

<a name="6-任务专属终点"></a>

## 6. Task-specific endpoints

Do not make every goal tile walkable and delete the last step. Represent explicit resources, approaches, and docking segments without changing existing business rules.

| Task | Legal target and restrictions |
|---|---|
| Guest entry and indoor waiting | Use the real entrance and a safe waiting position; never claim a seat outside. Exclude doorway landings, staff arrival areas, work and table service faces, and sole passages. |
| Dining-chair seating | Acquire the one live claim, reach a legal approach cell, then use a short docking segment available only to that owner and chair. Do not cross tables, other chairs, or chair backs. Keep the existing chair rotation, facing, and seated-pose rules. |
| Unpaired waiting chair | Must be genuinely unpaired with a table. Preserve waiting identity; do not create meals, payments, or service tokens early. |
| Dirty-table waiting | Preserve the existing option for a new guest to sit while old cleanup continues. Separate the new occupancy and old cleanup carrier; do not take the former plate or service token. |
| Staff table service | Choose a reachable, claimable point from existing legal service faces. Eight-way walking adds neither diagonal serving faces nor reach. |
| Chef, pickup, drinks, sink, and bin | Preserve each appliance's existing rotated work face or allowed sides, plate output slot, chef yielding the work face, pickup contact point, dishwashing basin edge, and multiple bin sides. |
| Checkout | Guest and staff sides, payment token, and queue positions retain distinct ownership. Navigation reaches a target; it does not trigger a duplicate payment. |
| Leaving a chair or the café | Dismount legally, then route to the exit. Preserve body identity and the existing clearance release rule. Departing bodies gain no ability to order, pay, or take seats. |

Docking exceptions apply only to the explicit resource's last short segment or initial dismount, never as a furniture shortcut. Before proceeding, verify chair and table IDs, claim owner, task token, and revision so removed furniture cannot be entered on a stale route.

Apply business priority before legal path cost. Keep priority for eligible guests who actually arrived. An earlier guest who cannot reach a particular seat must not block everyone else. Do not introduce strict global FIFO or randomly reselect seats each frame.

<a name="7-claim-生命周期与失败回收"></a>

## 7. Claim lifecycle and failure recovery

Distinguish solid static footprints, exclusive resource or endpoint claims, and passing actors. A claim does not reserve the whole route as a solid obstacle.

A claim should include resource ID, owner actor ID, task ID or token, generation, purpose, and state. Adapt the authoritative ledger rather than create a parallel ledger with a second unique owner.

Lifecycle:

1. Within one simulation transaction, verify eligibility, resource validity, and reachability before claiming. Commit the route only on successful claim. If another actor won, try a different candidate; do not publish the seat first and acquire an asynchronous lock later.
2. Keep the claim during travel, brief avoidance, and chunked search. On arrival transition to occupied or working without requesting another resource.
3. Release by token after completion, cancellation, actor removal, or confirmed invalidation. Releasing twice is idempotent; an old task must not release a newer generation.
4. Release a seat only after the original body meets the existing physical-clearance rules. Reception candidate f70affce requires strictly >0.9 tiles from the chair center and strictly >1.3 tiles from the table center, completed dismount, and a cleared checkout-front claim. These are only part of `cafe_departing_bodies.gd::can_split`: require the existing leaving, non-withdrawn, non-seated and non-dismounting states; no mobility transaction; payment or explicit meal abandonment; valid table and chair; finite legal position and facing; 1–512 remaining route points; canonical public handoff and full route validation. At 60 ledger entries or when an authentic in-flight historical state fails canonical handoff or full validation, do not split, discard, or rewrite it. Keep the original guest under the existing authority. Thresholds, capacity, and historical fallback rules are unchanged.
5. The dirty-table cleanup carrier and new occupant are independent. Releasing the new claim does not delete old cleanup, and finishing cleanup does not release the new occupant.
6. Saving or restoring must not expire a still-occupied claim by wall-clock time. Pausing does not consume task waiting time. Use authoritative state and tokens to clear invalid claims, not a global expiration timer.
7. Prolonged lack of progress triggers bounded replanning or existing wait/leave behavior. Keep guest identity, accrued patience, parking ownership, plate, and payment facts. Do not reset time or cycle claims to bypass fairness.

A failed route must not teleport an actor, lose a carried plate, duplicate an order or payment, or silently delete a guest. Provide diagnosable reason codes without showing internal stack traces to players.

<a name="8-软避让行走与重规划"></a>

## 8. Soft avoidance, movement, and replanning

<a name="81-静态路线稳定"></a>

### 8.1 Static route stability

Do not add passing actors to static wall geometry. Initially retain existing pass-through and add slight speed adjustment or visual lateral offset. This is presentation only; it owns no seats, work positions, or saved state.

Keep offsets within validated clearance on the current segment. Reduce them to zero at narrow doors, single-tile passages, seat docking, and equipment contact. Do not enter unowned land, furniture, or wall thickness or move plate contact. If safe sidestepping is impossible, brief visual overlap on the center route is better than a deadlock.

Any brief yield requires a testable bound and stable priority; at the limit use the original pass-through. Tune distances and delays in-game; claim no smoothness improvement before measuring. Passing actors briefly does not trigger whole-map A* or oscillating targets.

<a name="82-地面速度与画面"></a>

### 8.2 Ground speed and presentation

Spend per-frame distance along ground segments: one cardinal step has length 1 and a diagonal has length sqrt(2). Equal step times would make diagonals spuriously faster. Update facing, depth, and animation after projection. Camera zoom does not change speed.

A frame may spend remaining distance over several short segments, but never past an unvalidated work or docking boundary. 30/60/120 Hz, large delta, and pause-resume should preserve arrival timing within tolerance and trigger contact once. A parking handoff grants no extra movement budget.

Visual smoothing must not cut a real corner. Initially avoid arbitrary multi-cell line shortcuts. Any future shortcut must prove legality against the same land, footprint, wall, clearance, and docking rules for the full segment.

<a name="83-何时重规划"></a>

### 8.3 When to replan

- Replan for a new or invalidated target, geometry changes affecting the remaining route, loss of a required work position, or bounded detection of no progress.
- Join the next navigation point legally from the actual position. Do not round across a wall or teleport to a cell center.
- Prefer finishing a still-legal current short segment to a safe node. If unsafe, stop at the last legal position and let the state machine retain business state while waiting. Placement itself must prevent new solids covering bodies or protected in-flight segments.
- After geometry changes, verify remaining segments and endpoint rights, not every actor every frame. Discard stale asynchronous plans by revision and token.

<a name="9-存档与跨客户端能力边界"></a>

## 9. Saves and cross-client capability

This is a prerequisite for enabling eight-direction routing, not a follow-up.

1. **0.1.10a v15 stays unchanged.** Do not alter constants or values for v15, v16, service v5, reception.v1/v2, or the cloud envelope, or generate new-format player saves from this design.
2. Read authentic old saves under their own strict rules, including cardinal constraints, existing exceptions, v14 rejection, identity/order/parking/claim references, and finite values. Preserve the old waypoint order and current position. Do not join old nodes diagonally or replay payment or reception during migration.
3. Existing in-flight routes continue under their original mode. Create new-mode plans only at a safe node or on a new task, and only after the new writing format and consumers are coordinated. Persist an explicit distinction between legacy cardinal and new octile routes; do not infer it from coordinates.
4. Integration, reception, and save owners jointly decide the payload version, navigation capability or mode marker, and reception/departure representation. Never write diagonal segments under the v16 cardinal contract. This design reserves no version number.
5. Verify native reading/writing, runtime/service codec, reception and departing bodies, Firebase contract/validation, Web and CrazyGames storage adapters, and cloud conflict/recovery UI together. Both JS structural parsing and strict native validation must support the capability before journal or cloud writes. Otherwise production defaults to the old mode.
6. Unsupported clients must refuse before overwriting the save, preserving the original payload/bytes, profile, revision, digest, and backups in a recoverable unsupported-save state. Do not silently drop fields and rewrite in the old format. Pending/choice archives preserve opaque original route bytes; recovery replay must not interpret, normalize, or rewrite legacy cardinal routes. Changed route semantics do not require a new cloud envelope or fingerprint; never change them to avoid compatibility checks.
7. Validate grid nodes, origin to first point, every segment, final docking, dismount, and public handoff. Every diagonal applies Section 4's four-edge and clearance rules. Departing bodies and ordinary guests use the same spatial rules; animation is not an exemption.
8. Reject illegal diagonals, wall cuts, non-finite coordinates, out-of-bounds or unowned tiles, forged endpoint exceptions, duplicate live claims, and incorrect cleanup or parking owners atomically after complete temporary-model validation. Keep the current model and input bytes unchanged.
9. Preserve the existing boundaries for authenticated historical in-flight exceptions. They grant no exemption for new diagonal paths; never split a historical departing body again to create a duplicate.

Only a complete consumer matrix, migration simulations, backward rejection, atomic write-failure handling, and actual browser verification allow the test mode to become a persistable default. Version changes and release require separate approval.

<a name="10-隔离实施与整合顺序"></a>

## 10. Isolated implementation and integration order

Keep every step independently reviewable; do not work in the current 10a verification tree:

1. Freeze the shared 0.1.11 baseline and reception/save API and version coordination map; agree on design constants and pending work.
2. Add the pure navigation module and independent synthetic tests. Keep legacy behavior default and old saves unchanged.
3. Integrate ordinary indoor motion and staff routing while preserving endpoints and business behavior; update true path cost selection and cache keys.
4. Integrate reception, departing bodies, checkout, and furniture movement. Do not allow conflicting navigation authorities; align placement and construction preflight.
5. Coordinate capability and codecs before new-mode persistence. Until then use disposable synthetic profiles only.
6. Verify native visuals for four-direction furniture, eight-direction actors, doorways, single-tile passages, and old saves. Then run Web/CrazyGames routing and storage checks. Use fixed synthetic scenes and timing evidence for low frame rates and load.
7. Integrate the separately approved cute-character assets in the same candidate, rerun integration, and inspect real contact visuals. A different silhouette must not conceal wall or docking issues. Independent four-direction art is not evidence for eight actual movement facings. Specify additional frames, interpolation, or mirroring; turn body, head, clothes, and accessories together.

Adapter responsibilities below are frozen-baseline pointers; recheck symbols before implementation:

| Owner | Location | Preserve or complete |
|---|---|---|
| Shared model | `cafe_model.gd::path_between`, `navigation_cells`, `edge_blocked`, `segment_blocked` | Floor ownership, footprint, fixed and installed walls, openings, revision, and legacy cardinal semantics. |
| Staff | `main.gd::_staff_route`, `_static_service_path`, `_staff_cell_claimed` | Separate working rights from transit, update caches and length, and preserve service contact tokens. |
| Checkout | `cafe_checkout.gd::path`, `claimed_cells` | Separate faces, queue tickets, fairness, and one payment. |
| Reception | `cafe_reception.gd::_route_to`, `_seat_route`, `_route_error` | Claim after actual arrival, separate dirty and clean, preserve old clocks, and validate explicit docking and mode. |
| Departing bodies | `cafe_departing_bodies.gd` and reception layout validation | Identity, clearance, one parking handoff, mid-route persistence, and no business permissions. |
| Placement and loading | Edit plan, layout validators, runtime/save codec | Protect remaining diagonal segments, validate atomically in a temporary model, and do not expand historical exceptions. |

<a name="11-证据验收与当前-pending"></a>

## 11. Evidence, acceptance, and pending work at freeze

This design can be frozen independently; it is not implementation evidence. At freeze the pure search module, all adapters, version decisions and consumer coordination, soft avoidance, automated QA, native visuals, Web/CrazyGames checks, timing, combined regressions, and release were all pending.

For an actual pass record the exact source commit/tree, dependencies, fixture, command, tool and renderer versions, output, and hashes. Unit tests do not replace native pixels; native results do not replace browser checks; screenshots do not prove save compatibility; smoother performance requires representative timings.

<a name="12-参考来源与原创性说明"></a>

## 12. References and originality

Official source: [Playfish's April 28, 2009 introduction](https://playfish.wordpress.com/2009/04/28/cook-up-a-storm-with-restaurant-city/) describes 3D character production but does not disclose routing.

Third-party material: Dippys describes its repository as a decompilation recovery of Restaurant City 0.9.143a. This review only read pinned commit `b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd` statically. It did not independently verify exact correspondence with original bytecode, treat it as Playfish source, or generalize it across all releases.

- [Repository's own README](https://github.com/Dippys/Restaurant-City-client/blob/b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd/README.md)
- [Eight neighbors, 10/14 costs, and g+h search](https://github.com/Dippys/Restaurant-City-client/blob/b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd/scripts/com/playfish/games/cooking/PathFinder.as#L89-L202)
- [No ordinary diagonals through furniture corners](https://github.com/Dippys/Restaurant-City-client/blob/b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd/scripts/com/playfish/games/cooking/WorldRestaurant.as#L832-L846)
- [Table/chair service targets and nearby stops](https://github.com/Dippys/Restaurant-City-client/blob/b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd/scripts/com/playfish/games/cooking/WorldRestaurantPlay.as#L660-L675)
- [Claim a chair before walking](https://github.com/Dippys/Restaurant-City-client/blob/b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd/scripts/com/playfish/games/cooking/actors/Customer.as#L150-L163)
- [Follow waypoints](https://github.com/Dippys/Restaurant-City-client/blob/b9b7b4bf5c04baebea2a4e0fea958a9e65dceacd/scripts/com/playfish/games/cooking/actors/RestaurantActor.as#L104-L157)

The inspiration is limited to clear furniture footprints, eight-direction walking, destination semantics, and actors not blocking all transit. The octile heuristic, four-edge wall checks, land and public route boundaries, LittleLeaf service and clearance contracts, soft avoidance, and cross-client capability are designed for LittleLeaf. This does not copy game code, assets, models, sound, animation, or timing values, or run the recovered client.

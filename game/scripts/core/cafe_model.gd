class_name CafeModel
extends RefCounted
## Independent, deterministic Little Leaf Cafe simulation.
## This is a reconstructed NEW game, not a converter for any previous game's save.
## Mutations return false and populate last_error without charging on failure.
## Call tick(delta) only in play mode; the view owns editing and pause controls.

signal changed
signal meal_completed(customer_id: int, payment: int)

const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const StarterPreset=preload("res://scripts/gameplay/cafe_starter_preset.gd")
const DiningSets=preload("res://scripts/gameplay/cafe_dining_sets.gd")
const WallTransactions=preload("res://scripts/gameplay/cafe_wall_transactions.gd")
const FurnitureMotion=preload("res://scripts/gameplay/cafe_furniture_motion.gd")
const LayoutAccess=preload("res://scripts/gameplay/cafe_layout_access.gd")
const WallReachability=preload("res://scripts/gameplay/cafe_wall_reachability.gd")
const OpeningGeometry=preload("res://scripts/gameplay/cafe_wall_openings.gd")
const WallSupportValidation=preload("res://scripts/gameplay/cafe_wall_support_validation.gd")
const WallCollision=preload("res://scripts/gameplay/cafe_wall_collision.gd")
const BuildingCodec=preload("res://scripts/persistence/cafe_building_codec.gd")
const ShellSegments=preload("res://scripts/gameplay/cafe_shell_segments.gd")
const WallGeometry=preload("res://scripts/gameplay/cafe_walls.gd")
const Money=preload("res://scripts/gameplay/cafe_money.gd")
const RuntimeCodec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const LayoutHold=preload("res://scripts/persistence/cafe_layout_hold.gd")
const OutsideQueue=preload("res://scripts/world/cafe_outside_queue.gd")
const Parking=preload("res://scripts/world/cafe_parking.gd")
const SaveContract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Progression=preload("res://scripts/gameplay/cafe_progression.gd")
var review_policy:Dictionary={}
var restaurant:Dictionary={}

# No startup caller. Qualification supplies a frozen policy to a disposable model.
func enable_economy_review(policy:Dictionary)->bool:
	if not review_policy.is_empty() or decoration_session_active or not Progression.valid_policy(self,policy):
		return false
	review_policy=policy.duplicate(true)
	review_policy.legacy_prices={}
	review_policy.dining_receipts=policy.get("historical_dining",{}).duplicate(true)
	for kind in review_policy.dining_receipts:
		review_policy.dining_receipts[kind]=review_policy.dining_receipts[kind].map(func(amount):return int(amount))
	restaurant=Progression.fresh(_next_customer_id,served)
	for entry in catalog:
		review_policy.legacy_prices[entry.kind]=int(entry.price)
		if review_policy.catalog.has(entry.kind):
			entry.price=int(review_policy.catalog[entry.kind])
			if is_dining_product(entry.kind):
				if not review_policy.dining_receipts.has(entry.kind):review_policy.dining_receipts[entry.kind]=[]
				review_policy.dining_receipts[entry.kind].append(entry.price)
	_notify()
	return true
const Checkout=preload("res://scripts/gameplay/cafe_checkout.gd")
const SAVE_SCHEMA = SaveContract.SCHEMA
const SAVE_VERSION = SaveContract.VERSION
# Older clients must reject settlement data they would discard on resave.
const REVIEW_CHECKOUT = SaveContract.CHECKOUT_FORMAT + "+restaurant-review.v1"
const INITIAL_COINS := 1200
const BASE_WIDTH := Footprint.WIDTH
const ORIGINAL_BASE_DEPTH := Footprint.LEGACY_DEPTH # Pre-v12 physical flooring only.
const BASE_DEPTH := Footprint.DEPTH
const MAX_DEPTH := 18
const MAX_WIDTH := 18
const PARCEL_WIDTH := 3
const PARCEL_DEPTH := 3
const PARCEL_ROWS := 3
const PARCEL_COLUMNS := 4
# Provisional land progression. Existing ownership never incurs a new charge.
const PARCEL_RING_COSTS := [10000,18000,30000]
const PARCEL_ROW_COSTS := PARCEL_RING_COSTS # Compatibility name for older callers.
const RIGHT_PARCEL_ROWS := 2
const RIGHT_PARCEL_COLUMNS := 3
const RIGHT_PARCEL_ROW_COSTS := [10000,18000]
const RIGHT_PARCEL_DEPTH := RIGHT_PARCEL_COLUMNS*PARCEL_DEPTH
const PARCEL_COST := 10000 # Compatibility alias for first-row callers.
const LEGACY_PARCEL_IDS := ["front_0", "front_1", "front_2", "front_3"]
const FRONT_PARCEL_IDS := ["front_0", "front_1", "front_2", "front_3", "row2_0", "row2_1", "row2_2", "row2_3", "row3_0", "row3_1", "row3_2", "row3_3"]
const RIGHT_PARCEL_IDS := ["right_0", "right_1", "right_2", "right2_0", "right2_1", "right2_2"]
const V11_PARCEL_IDS := FRONT_PARCEL_IDS+RIGHT_PARCEL_IDS
const CORNER_PARCEL_COLUMNS := 2
const CORNER_PARCEL_ROWS := 3
const CORNER_PARCEL_IDS := ["corner_0", "corner_1", "corner2_0", "corner2_1", "corner3_0", "corner3_1"]
const PARCEL_IDS := V11_PARCEL_IDS+CORNER_PARCEL_IDS
# Compatibility name: expand() now buys one small parcel, never the whole strip.
const EXPANSION_COST := PARCEL_COST
const DOOR_START := Footprint.DOOR_START
const DOOR_END := Footprint.DOOR_END
const EXTERIOR_ARRIVAL_FRONT := 10.5
const EXTERIOR_ARRIVAL_RIGHT := 13.76
const EXTERIOR_EXIT_FRONT := 11.4
const EXTERIOR_EXIT_RIGHT := 12.85
const GUEST_CLEARANCE := 0.44
const STAFF_PLACEMENT_RADIUS := 0.30
# Approved early growth rates apply to future purchases, payments and work.
# Saved balances, accrued payroll and historical purchase costs stay intact.
const HIRE_COST := 2800
const MEAL_PAYMENT := 200
const MAX_COOKS := 3
const STAFF_CAPS={"chef":3,"waiter":4,"cleaner":3,"cashier":1}
const HIRE_FEES={"chef":2800,"waiter":2200,"cleaner":1800}
const WAGE_RATES={"chef":18,"waiter":11,"cleaner":10,"cashier":11} # Future duty only; saved accrual and debt remain exact.
const LEGACY_STOVE_LEVEL_MAX := 3 # Historical input validation only; no runtime level.
const ENTRANCE := Footprint.ENTRANCE
const ENTRY_LANDING := Footprint.ENTRY_LANDING
const SERVICE_KINDS := ["table", "chair", "bench", "stove", "beverage", "sink", "bin", "register"]
const PHASES := ["arriving", "ordering", "cooking", "drinking", "eating", "checkout_wait", "checkout_walk", "paying", "leaving", "dirty", "cleaning"]
const BASE_COOK_SECONDS := 45.0
const ORDER_TAKING_SECONDS := 3.0
const PHASE_SECONDS := {"ordering": ORDER_TAKING_SECONDS, "cooking": BASE_COOK_SECONDS, "drinking": 3.0, "eating": 25.0, "dirty": 1.5, "cleaning": 4.0}
const WALK_SPEED := 1.5
const ANGRY_EXIT_MULTIPLIER := 1.2
const EXIT_LANE_OFFSET := 0.85
const STAFF_WALK_SPEED := 1.8
const MEAL_PICKUP_PHASE := .65
const MEAL_SERVE_PHASE := .65
const DRINK_PICKUP_PHASE := .65
const ARRIVAL_INTERVAL := 4.0
const MAX_ARRIVING := 2
const EXTERIOR_DOOR := Footprint.EXTERIOR_DOOR
const ARRIVAL_LANE_X := -2.76
const ARRIVAL_START_Z := 10.8
const StreetExtent=preload("res://scripts/world/exterior_world_extent.gd")
const STREET_ROUTE_FORMAT="little_leaf.street_endpoints.v1"
const DIRECTIONS := [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]

var catalog: Array[Dictionary] = [
	{"kind":"table_set","name":"Basic oak","price":280,"variant":"oak_single","description":"Square oak table · simple wooden chair"},
	{"kind":"table_set_cottage","name":"Cottage","price":420,"variant":"cottage_single","description":"Cream farmhouse table · sage cross-back chair"},
	{"kind":"table_set_retro","name":"Retro","price":1200,"variant":"retro_single","description":"Mint pedestal table · coral diner chair"},
	{"kind":"table_set_refined","name":"Refined","price":3600,"variant":"refined_single","description":"Ivory-inlaid walnut table · forest upholstered chair"},
	{"kind":"table_set_legacy_bench","hidden":true,"name":"Original bench set","price":175,"variant":"legacy_bench","description":"Original table and bench · owned only"},
	{"kind": "table", "hidden":true, "name": "Cafe table", "price": 100},
	{"kind": "chair", "hidden":true, "name": "Dining chair", "price": 40},
	{"kind": "stove", "name": "Stove", "price": 220},
	{"kind": "beverage", "name": "Beverage station", "price": 160},
	{"kind": "sink", "name": "Dishwashing sink", "price": 140},

	{"kind": "bin", "name": "Trash bin", "price": 65},
	{"kind": "register", "name": "Included cash register", "price": 0},
	{"kind": "plant", "name": "Leafy plant", "price": 45},
	{"kind": "lamp", "name": "Floor lamp", "price": 65},
	{"kind": "bookshelf", "name": "Bookshelf", "price": 110},
	{"kind": "bench", "hidden":true, "name": "Dining bench", "price": 75},
	{"kind": "divider", "name": "Room divider", "price": 85},
	{"kind": "record_player", "name": "Record Player", "price": 65},
]

const Storage=preload("res://scripts/gameplay/cafe_storage.gd")
var storage:Dictionary=Storage.empty()
var storage_used=false
var items: Array[Dictionary] = []
var customers: Array[Dictionary] = []
var outside_queue: Array[Dictionary] = []
var parking_owned=false
var parking_paid_cost=0
var parking_visits:Array[Dictionary]=[]
# Optional live street clock. Saved games and simulations without street
# traffic still use the same braking profile, with an unobstructed exit.
var advance_traffic:=Callable()
var _parking_session_purchase=false

func parking_price()->int:return Parking.PRICE
func parking_refund()->int:return parking_paid_cost if decoration_session_active and _parking_session_purchase else int(parking_paid_cost/2)
func buy_parking()->bool:
	if not decoration_session_active:return _fail("Open Decorate to buy parking")
	if parking_owned:return _fail("Parking already owned")
	if coins<parking_price():return _fail("Not enough coins · %s needed"%Money.amount(parking_price()))
	parking_paid_cost=parking_price();coins-=parking_paid_cost;parking_owned=true;_parking_session_purchase=true
	last_error="";last_event="Four parking bays bought · −%s"%Money.amount(parking_paid_cost);_notify();return true
func sell_parking()->bool:
	if not decoration_session_active:return _fail("Open Decorate to sell parking")
	if not parking_owned:return _fail("Parking is not owned")
	if not parking_visits.is_empty():return _fail("Parking occupied · wait for every car to leave")
	var refund=parking_refund();coins+=refund;parking_owned=false;parking_paid_cost=0;_parking_session_purchase=false
	last_error="";last_event="Parking sold · +%s"%Money.amount(refund);_notify();return true

func visual_customers()->Array:
	var visible=customers.filter(func(guest):return not (guest.get("parking_visit",false) and guest.phase in ["dirty","cleaning"]))
	return visible+outside_queue+Parking.visual_walkers(self)
var dining_sets:Array[Dictionary]=[]
var _legacy_building_original:=PackedByteArray()
var built_walls: Array[Dictionary] = []
var wall_attachments:Array[Dictionary]=[]
var _next_wall_id:int=1
var _next_attachment_id:int=2
const FLOOR_STYLES := ["warm_oak", "cream_tile", "sage_tile"]
const FLOOR_COSTS := {"warm_oak":8,"cream_tile":10,"sage_tile":12}
# Land controls access; installed finishes are a separate, paid surface layer.
var floor_style: String = "warm_oak" # Selected flooring brush.
var floor_finishes: Dictionary = {} # Canonical "x,z" keys, never inferred from land.
# View supplies current staff centers before preview/commit. Never serialized.
var wall_actor_positions: Array[Vector2] = []
var _wall_index: Dictionary = {}
var _wall_index_revision: int = -1
var _collision_revision:int=-1
var _wall_collision:WallCollision
var _admission_signature:Array=[]
# Read-only presentation result of the latest FIFO attempt. Never serialized.
var _blocked_visitor_id := -1
var _blocked_passage_layout:Array=[]
var coins: int = INITIAL_COINS
# Ownership, not the bounding rectangle, controls every walkable/placeable tile.
# `expanded` is retained for callers: true only when ALL finite parcels are owned.
var owned_parcels: Array[String] = []
var expanded: bool = false
var width: int = BASE_WIDTH
var depth: int = BASE_DEPTH
var _visible_land_bounds_dirty := true
var _visible_land_bounds := Vector2i.ZERO
var _visible_land_floor_size := Vector2i(-1,-1)
var cooks: int = 1
var duty_targets={"chef":1,"waiter":1,"cleaner":1,"cashier":0}
var duty_counts={"chef":1,"waiter":1,"cleaner":1,"cashier":0}
var waiters: int = 1
var cleaners: int = 1
var payroll_elapsed=0.0
var payroll_accrued=0.0
var wages_due=0
var total_wages_paid=0
var served: int = 0
var total_earned: int = 0
var total_cleaned: int = 0
var revision: int = 0
var last_error: String = ""
var last_event: String = "New reconstructed cafe · 1,200 starter coins"
var _next_item_id: int = 1
var _next_customer_id: int = 1
var operating_open: bool = true
var included_bin_pending: bool = true
var register_unplaced:bool=false
var included_checkout_pending: bool = true
var cashiers: int = 0
var next_checkout_ticket: int = 1
var service_snapshot: Dictionary = {}
var tutorial_state: Dictionary = {}
var loaded_save_version: int = SAVE_VERSION
var first_guest_pending: bool = false
# Transient view-derived start; never serialized or applied to existing actors.
var first_guest_start: Vector2 = Vector2.INF
var _arrival_elapsed: float = 0.0
var _walking_customer_id: int = -1
# Current staff centers are transient occupancy, never a permanent layout rule.
var guest_obstacle_positions: Array[Vector2] = []
var checkout_staff_claims:Array[Vector2]=[] # Transient physical/next-leg reservations for deployment.
var _motion_preview_cache: Dictionary = {}
var _mobility_validated: Dictionary = {}
var last_placement_issue: Dictionary = {}


var _builtin_kinds: Dictionary = {}

func _init() -> void:
	for definition in catalog:
		_builtin_kinds[definition.kind] = true
	reset_new()


func reset_new() -> void:
	if not review_policy.is_empty():restaurant=Progression.fresh(1,0)
	tutorial_state.clear()
	first_guest_pending=false;first_guest_start=Vector2.INF
	decoration_session_active=false;decoration_purchases.clear();decoration_build_purchases.clear();_decoration_baseline.clear();storage=Storage.empty();storage_used=false
	## A free furnished starter layout leaves the NEW game budget untouched.
	items.clear()
	dining_sets.clear()
	customers.clear()
	outside_queue.clear()
	parking_owned=false;parking_paid_cost=0;parking_visits.clear();_parking_session_purchase=false
	_legacy_building_original=PackedByteArray()
	built_walls.clear()
	var structure=StarterPreset.structure()
	built_walls.assign(structure.walls)
	wall_attachments.assign(structure.attachments);_next_wall_id=structure.next_wall_id;_next_attachment_id=2
	floor_style=StarterPreset.FLOOR_STYLE
	floor_finishes.clear();floor_finishes.merge(structure.floors)
	wall_actor_positions.clear()
	guest_obstacle_positions.clear();checkout_staff_claims.clear()
	operating_open=true
	included_bin_pending=true
	included_checkout_pending=true;register_unplaced=false;cashiers=0;next_checkout_ticket=1
	service_snapshot.clear()
	loaded_save_version=SAVE_VERSION
	coins = INITIAL_COINS
	owned_parcels.clear()
	_sync_floor_bounds()
	cooks = 1;waiters=1;cleaners=1
	duty_targets={"chef":1,"waiter":1,"cleaner":1,"cashier":0};duty_counts=duty_targets.duplicate()
	payroll_elapsed=0.0;payroll_accrued=0.0;wages_due=0;total_wages_paid=0
	served = 0
	total_earned = 0
	total_cleaned = 0
	_next_item_id = 1
	_next_customer_id = 1
	_arrival_elapsed = 0.0
	_walking_customer_id = -1
	items.assign(StarterPreset.furniture())
	_next_item_id=int(items.back().id)+1
	rebuild_dining_sets()
	last_error = ""
	last_event = "New reconstructed cafe · 1,200 starter coins"
	_notify()


func operating_status() -> String:
	if operating_open:return "Open"
	for guest in customers:
		if not bool(guest.get("withdrawn",false)) and str(guest.phase) not in ["dirty","cleaning"] and _customer_admitted(guest):return "Closing"
	return "Closed"

func _customer_admitted(guest:Dictionary) -> bool:
	if bool(guest.get("admitted",false)):return true
	if str(guest.phase)!="arriving":return not bool(guest.get("withdrawn",false))
	return is_floor_owned(Vector2i(floori(float(guest.x)),floori(float(guest.z))))

func set_operating_open(value:bool) -> bool:
	if operating_open==value:return true
	if value:
		var reason=opening_readiness_error()
		if reason!="":return _fail(reason)
	operating_open=value;_arrival_elapsed=0.0
	if not value:
		Parking.close(self)
		for visitor in outside_queue:OutsideQueue.cancel(visitor)
		for guest in customers:
			if str(guest.phase)=="arriving" and not _customer_admitted(guest):_withdraw_exterior_guest(guest)
	last_event="Open · welcoming new guests" if value else "Closing · seated guests may finish; staff keep working"
	_notify();return true

func _withdraw_exterior_guest(guest:Dictionary):
	# Return along the already-travelled exterior prefix, never through the
	# restaurant. In-progress admissions already on owned floor may finish.
	var route:Array[Vector2]=[]
	var old:Array=guest.get("route",[])
	for index in range(mini(int(guest.get("route_index",0))-1,old.size()-1),-1,-1):
		var point:Vector2=old[index]
		if is_floor_owned(Vector2i(floori(point.x),floori(point.y))):continue
		route.append(point)
	var position=Vector2(float(guest.x),float(guest.z))
	if route.is_empty() and absf(position.x-ARRIVAL_LANE_X)>.001:route.append(Vector2(ARRIVAL_LANE_X,position.y))
	# An arrival still on the first pavement segment simply keeps walking
	# outward; do not turn a rear queued guest back into an exiting peer.
	var destination=Parking.HANDOFF.y if guest.get("parking_visit",false) else (float(guest.street_origin_z) if guest.get("street_route_format","")==STREET_ROUTE_FORMAT else maxf(ARRIVAL_START_Z+3.0,position.y+2.0))
	route.append(Vector2(ARRIVAL_LANE_X,destination))
	guest.phase="leaving";guest.seated=false;guest.waiting=false
	guest["withdrawn"]=true;guest["admitted"]=false;guest["exit_completed"]=false
	guest.exterior_exit=true;guest.departure_blocked=false
	guest.route=route;guest.route_index=0;guest.elapsed=0.0
	guest.duration=_route_length(Vector2(float(guest.x),float(guest.z)),route)/WALK_SPEED

func ensure_basic_bin() -> bool:
	if count_kind("bin")>0:included_bin_pending=false;return true
	if not included_bin_pending:return _fail("Trash bins are optional shop purchases")
	# Honor an unclaimed historical entitlement only; new profiles never get it.
	# Existing furniture, coins, staffing and plot ownership never move.
	var candidates:Array[Vector2i]=[Vector2i(11,1),Vector2i(11,2),Vector2i(10,0),Vector2i(11,0)]
	for z in range(depth):
		for x in range(2,width):
			var cell=Vector2i(x,z)
			if not candidates.has(cell):candidates.append(cell)
	for cell in candidates:
		for rotation in range(4):
			if not can_place("bin",cell.x,cell.y,-1,rotation):continue
			var item={"id":_next_item_id,"kind":"bin","x":cell.x,"z":cell.y,"rot":rotation}
			var proposed:Array[Dictionary]=items.duplicate(true);proposed.append(item)
			if not _sale_station_usable_in(item,proposed,_sale_reachable_in(proposed)):continue
			items.append(item);_next_item_id+=1;included_bin_pending=false
			last_error="";last_event="Included trash bin added · existing restaurant preserved"
			_notify();return true
	last_error="No clear space for the included trash bin · make one tile and any adjacent side reachable in Decorate"
	return false

func ensure_basic_register(actors:Array=[]) -> bool:return Checkout.ensure(self,actors)
func checkout_register() -> Dictionary:return Checkout.register(self)
func checkout_rear(item:Dictionary) -> Vector2i:return Checkout.rear(self,item)
func checkout_claims(except_id:int=-1) -> Dictionary:return Checkout.claimed_cells(self,except_id)
func checkout_queue() -> Array:return Checkout.queue(self)
func checkout_ready(guest:Dictionary,register_id:int) -> bool:return Checkout.ready(self,guest,register_id)
func begin_checkout_payment(id:int,ticket:int,register_id:int,token:int) -> bool:return Checkout.begin(self,id,ticket,register_id,token)
func commit_checkout_payment(id:int,ticket:int,register_id:int,token:int) -> bool:return Checkout.commit(self,id,ticket,register_id,token)

# A compatible single-front workstation shares the production service, art
# and contact geometry. Keep its catalog identity for purchases and saves.
func service_kind(kind: String) -> String:
	if _builtin_kinds.has(kind) or kind.is_empty():
		return kind
	var slot=_catalog_slot(kind)
	return _workstation_role(catalog[slot]) if slot>=0 else kind

func _workstation_role(definition: Dictionary) -> String:
	var role = definition.get("workstation")
	return role if role is String and role in ["stove", "beverage"] else definition.kind

# Cosmetic aliases reuse existing solid decor only. They never supply a
# service role, alter walkability or replace the purchased kind in a save.
func furniture_art_kind(kind:String)->String:
	if _builtin_kinds.has(kind) or kind.is_empty():return kind
	var slot=_catalog_slot(kind)
	if slot<0:return kind
	var definition=catalog[slot]
	var role=_workstation_role(definition)
	if role!=kind:return role
	var art=definition.get("decor_art")
	return art if art is String and art in ["plant","lamp","bookshelf","divider"] else kind

func workstation_roles() -> Dictionary:
	# Trust the installed catalog only, never a role supplied by a save.
	var roles := {}
	for definition in catalog:
		if not _builtin_kinds.has(definition.kind) and not roles.has(definition.kind):
			roles[definition.kind] = _workstation_role(definition)
	return roles

func count_service_kind(kind: String) -> int:
	var result := 0
	for item in items:
		if service_kind(item.kind) == kind:
			result += 1
	return result

func price_of(kind: String) -> int:
	if kind=="bin" and included_bin_pending:return 0
	var slot=_catalog_slot(kind)
	return int(catalog[slot].price) if slot>=0 else -1


func is_dining_product(kind:String)->bool:return DiningSets.is_product(kind)
func name_of(kind:String)->String:
	var slot=_catalog_slot(kind)
	return str(catalog[slot].name) if slot>=0 else kind.capitalize()
func dining_variant_for(id:int)->String:
	return str(dining_set_for(id).get("variant","oak_single"))

# Transient navigation facts contain no item Dictionary references. Content
# signatures also cover direct fixture edits/replacements that omit _notify().
# Only movement edges are eight-way. Service faces, chair contacts and wall
# keys stay cardinal. Rows are solved on demand and shared until layout change.
class RouteTable:
	var side:=18
	var count:=side*side
	const STRAIGHT=10
	const DIAGONAL=14
	const SLANTS=[Vector2i(1,1),Vector2i(-1,1),Vector2i(-1,-1),Vector2i(1,-1)]
	var neighbours:Array[PackedInt32Array]=[]
	var words:=PackedInt32Array()
	var open:=PackedByteArray()
	var reads:=0
	var staff_graph:=false
	var terminals:=PackedByteArray()
	var public_only:=false

	func guest_view()->RouteTable:
		# The same packed shortest paths serve both queries. Customers
		# cannot select the staff-only leaves as destinations.
		var view=RouteTable.new()
		view.side=side
		view.count=count
		view.neighbours=neighbours
		view.words=words
		view.open=open
		view.terminals=terminals
		view.public_only=true
		return view

	func index(cell:Vector2i)->int:
		if cell.x<0 or cell.y<0 or cell.x>=side or cell.y>=side:return -1
		return cell.y*side+cell.x

	func point(id:int)->Vector2i:
		@warning_ignore("integer_division")
		return Vector2i(id%side,id/side)

	static func cost(start:Vector2i,path:Array)->int:
		var total=0
		for cell in path:
			if cell!=start:total+=DIAGONAL if cell.x!=start.x and cell.y!=start.y else STRAIGHT
			start=cell
		return total

	func build(model,blocked:Dictionary,staff:bool,layout:Array=model.items):
		staff_graph=staff
		side=maxi(18,maxi(model.width,model.depth))
		count=side*side
		var directions=[Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP] if staff else model.DIRECTIONS
		neighbours.clear()
		words.clear()
		words.resize(count*count)
		open.resize(count)
		# A station may be the start or end of a shift, never a shortcut.
		terminals.resize(count)
		terminals.fill(0)
		for tile in (model._station_tiles if is_same(layout,model.items) and is_same(blocked,model._navigation_cells) else model.station_tiles(layout)):
			var slot=index(tile)
			if slot>=0:terminals[slot]=1
		var supports={}
		for wall in model.built_walls:supports[WallGeometry.key_of(wall)]=true
		for id in count:
			var cell=point(id)
			open[id]=int((model.staff_floor_owned(cell) if staff else model.is_floor_owned(cell)) and not blocked.get(cell,false))
		for id in count:
			var cell=point(id)
			var edges=PackedInt32Array()
			# Allow a stranded worker to step straight out of a covered start.
			if staff or open[id]:
				for delta in directions:
					var to=index(cell+delta)
					if to>=0 and open[to] and not model.edge_blocked(cell,cell+delta):edges.append(to)
			neighbours.append(edges)
		for id in count:
			if open[id]:
				var cell=point(id)
				var edges=neighbours[id]
				for delta in SLANTS:
					var goal=cell+delta
					var to=index(goal)
					if to<0 or not open[to]:continue
					var a=Vector2i(goal.x,cell.y)
					var b=Vector2i(cell.x,goal.y)
					if not edges.has(index(a)) or not edges.has(index(b)):continue
					if terminals[index(a)] or terminals[index(b)]:continue
					if not neighbours[index(a)].has(to) or not neighbours[index(b)].has(to):continue
					# Both L paths must be clear. Even an open door has a jamb.
					if supports.has(WallGeometry.edge_between(cell,a)) or supports.has(WallGeometry.edge_between(cell,b)):continue
					if supports.has(WallGeometry.edge_between(a,goal)) or supports.has(WallGeometry.edge_between(b,goal)):continue
					edges.append(to)

	# Positive words pack (cost + 1, predecessor). Requeue improvements so
	# a shorter weighted route can replace an earlier equal-hop discovery.
	func _solve(source:int):
		var offset=source*count
		if words[offset+source] or (not staff_graph and not open[source]):return
		words[offset+source]=65536+source
		var queue=PackedInt32Array([source])
		var cursor=0
		while cursor<queue.size():
			var current=queue[cursor]
			cursor+=1
			var before=words[offset+current]>>16
			for target in neighbours[current]:
				var delta=absi(target-current)
				var candidate=before+(STRAIGHT if delta==1 or delta==side else DIAGONAL)
				var old=words[offset+target]>>16
				if old and old<=candidate:continue
				words[offset+target]=(candidate<<16)+current
				if not terminals[target]:queue.append(target)

	func allows_step(start:Vector2i,finish:Vector2i)->bool:
		var source=index(start)
		var target=index(finish)
		return source>=0 and target>=0 and not (public_only and terminals[target]) and neighbours[source].has(target)

	func lookup(start:Vector2i,finish:Vector2i)->int:
		reads+=1
		var a=index(start)
		var b=index(finish)
		if a<0 or b<0 or (public_only and terminals[b]):return 0
		_solve(a)
		return words[a*count+b]

	func distance(start:Vector2i,finish:Vector2i)->int:
		return (lookup(start,finish)>>16)-1

	func parents(start:Vector2i)->Dictionary:
		var tree={}
		if not lookup(start,start):return tree
		var offset=index(start)*count
		for id in count:
			var word=words[offset+id]
			if word and not (public_only and terminals[id]):tree[point(id)]=point(word & 65535)
		return tree

	func route(start:Vector2i,finish:Vector2i,skip_start:bool=false)->Array[Vector2i]:
		var result:Array[Vector2i]=[]
		if not lookup(start,finish):return result
		var source=index(start)
		var id=index(finish)
		while id!=source:
			result.append(point(id))
			id=words[source*count+id] & 65535
		if not skip_start:result.append(start)
		result.reverse()
		return result

	func next_hop(start:Vector2i,finish:Vector2i)->Vector2i:
		var path=route(start,finish)
		if path.is_empty():return Vector2i(-1,-1)
		return path[1] if path.size()>1 else start

class LayoutRoutes:
	var staff:RouteTable
	var service:RouteTable
	var guest:RouteTable
	var solids:Dictionary
	var reachable:Dictionary
	var idle:Variant=null
	var standing:Dictionary={}
	var standing_rank:Dictionary={}
	var faces:Dictionary={}
	var stove_pickup_faces:Dictionary={}
	var entries:Array
	var bytes:=0
	var topology:Array=[]
	var layout:Array=[]
	var builds:=0
	var build_us:=0
	var fallback_searches:=0
	var checks:=0
	var topology_revision:=0

	func prepare(m):
		checks+=1
		var state=[m.items,m.owned_parcels,m.built_walls,m.wall_attachments,m.width,m.depth]
		if state==layout and not m._navigation_signature.is_empty():return
		var began=Time.get_ticks_usec()
		layout=state.duplicate(true)
		m._navigation_signature=[]
		solids=m.navigation_cells().duplicate()
		var edges=WallReachability.blocked_grid_edges(m.built_walls,m.wall_attachments)
		var supports={}
		for wall in m.built_walls:supports[WallGeometry.key_of(wall)]=true
		var next=[solids,m._station_tiles.duplicate(),m.owned_parcels.duplicate(),edges,supports,m._west_stove_access]
		if topology!=next:
			topology=next
			topology_revision+=1
			builds+=1
			staff=RouteTable.new()
			staff.build(m,solids,true)
			service=RouteTable.new()
			service.build(m,solids,false)
			guest=service.guest_view()
			bytes=4*(staff.words.size()+service.words.size())
			reachable=m._wall_reachable_from_cells(solids,m.owned_parcels,edges)
		entries=m.boundary_entries()
		faces.clear()
		stove_pickup_faces.clear()
		idle=null
		standing.clear()
		standing_rank.clear()
		for item in m.items:
			var id=int(item.id)
			var center=Vector2i(item.x,item.z)
			var front=m.workface_cell(item)
			var options=[]
			match m.service_kind(item.kind):
				"table":
					for delta in [Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN]:
						var side=center+delta
						if side.x>=1 and m.is_floor_owned(side) and not solids.has(side) and not m.edge_blocked(center,side):options.append(side)
				"bin":options=m.bin_service_cells(item)
				"stove","beverage","register","sink":
					var stove=m.service_kind(item.kind)=="stove"
					for side in [front,center*2-front]:
						if not stove and side.x==0:continue
						if m.is_floor_owned(side) and not solids.has(side) and not m.edge_blocked(center,side):options.append(side)
			faces[id]=options
			if m.service_kind(item.kind)=="stove":stove_pickup_faces[id]=m._stove_pickup_candidates(item,solids)
		build_us+=Time.get_ticks_usec()-began

var routing_enabled:bool=ProjectSettings.get_setting("little_leaf/navigation/precomputed",false)
var installed_routes:LayoutRoutes
var active_routes:LayoutRoutes

# Queries outside a tick (loading, editing, tests) use the same graph rules.
var _walk_tables:Dictionary={}
func walk_table(kind:String)->RouteTable:
	if active_routes!=null:return active_routes.get(kind)
	var occupied=navigation_cells()
	if not _walk_tables.has(kind):
		var table=RouteTable.new()
		table.build(self,occupied,kind=="staff")
		table.public_only=kind=="guest"
		_walk_tables[kind]=table
	return _walk_tables[kind]

func begin_routing():
	if not routing_enabled or active_routes!=null:return
	if installed_routes==null:installed_routes=LayoutRoutes.new()
	installed_routes.prepare(self)
	active_routes=installed_routes

func end_routing():
	active_routes=null

func notify_payment(id:int,payment:int):
	# A synchronous listener may replace furniture, trigger a save, or
	# query a proposed layout. Never expose a stale movement snapshot.
	var resume=active_routes!=null
	end_routing()
	meal_completed.emit(id,payment)
	if resume:begin_routing()

var _navigation_signature:Array=[]
var _navigation_cells:Dictionary={}
# Same layout lifetime as navigation, but not a solid or a walking exclusion.
var _station_tiles:Dictionary={}
var _west_stove_access:=0

# Preserve the west guest lane except for the work/pickup sides of an
# edge stove and the approach to a cook between the stove and the wall.
func _stove_access_mask(layout:Array)->int:
	var mask=0
	for row in layout:
		if row.x>1 or service_kind(row.kind)!="stove":continue
		if row.x==0 or workface_cell(row).x==0:
			# One bit per west row, covering z-1, z and z+1.
			mask|=(0b111<<int(row.z))>>1
	return mask

func staff_floor_owned(cell:Vector2i,layout:Array=items)->bool:
	if not is_floor_owned(cell):return false
	if cell.x!=0:return true
	var mask=_west_stove_access if active_routes!=null and is_same(layout,items) else _stove_access_mask(layout)
	return (mask & (1<<cell.y))!=0
# Only installed kinds affect a route. Read their live definitions, including
# replacements and in-place edits, without hashing the entire shop.
var _installed_kinds:Dictionary={}
var _installed_items_hash:int=-1
func navigation_signature()->Array:
	if active_routes!=null:return _navigation_signature
	var layout_hash=hash(items)
	if layout_hash!=_installed_items_hash:
		_installed_items_hash=layout_hash
		_installed_kinds.clear()
		for item in items:_installed_kinds[item.kind]=true
	var signature=[revision,layout_hash,hash(owned_parcels),hash(built_walls),hash(wall_attachments),width,depth]
	for kind in _installed_kinds:
		signature.append(furniture_size(kind))
		if not _builtin_kinds.has(kind):signature.append(service_kind(kind))
	return signature

func navigation_cells()->Dictionary:
	if active_routes!=null:return _navigation_cells
	var signature=navigation_signature()
	if signature!=_navigation_signature:
		_navigation_signature=signature
		_walk_tables.clear()
		_navigation_cells.clear()
		_station_tiles=station_tiles(items)
		_west_stove_access=_stove_access_mask(items)
		for item in items:
			var bounds=furniture_bounds(item)
			if bounds.size==Vector2i.ONE:
				_navigation_cells[bounds.position]=true
				continue
			for cell in _bounds_cells(bounds):
				_navigation_cells[cell]=true
		# Live geometry caches must also notice direct replacement/mutation.
		_wall_index_revision=-1;_collision_revision=-1
	return _navigation_cells

func get_item(id: int) -> Dictionary:
	for item in items:
		if int(item.id) == id:
			return item
	return {}


# Cache only catalog positions. A changed or reordered definition is read
# live, and no item or catalog Dictionary is retained by collision queries.
var _furniture_slots:Dictionary={}
func _catalog_slot(kind:String)->int:
	var slot:int=_furniture_slots.get(kind,-1)
	if slot<0 or slot>=catalog.size() or catalog[slot].kind!=kind:
		_furniture_slots.clear()
		for index in catalog.size():
			var key=catalog[index].kind
			if not _furniture_slots.has(key):_furniture_slots[key]=index
		slot=_furniture_slots.get(kind,-1)
	return slot

func furniture_size(kind:String)->Vector2i:
	var slot=_catalog_slot(kind)
	if slot<0 or not catalog[slot].has("footprint"):return Vector2i.ONE
	var size=catalog[slot].footprint
	if not size is Vector2i or size.x<1 or size.y<1 or size.x>MAX_WIDTH or size.y>MAX_DEPTH:return Vector2i.ZERO
	return size

# A catalog footprint specifies width and depth in cells. The saved anchor
# is the front-left tile facing +z at turn zero. Grow away from the workface
# so contact, rotation and ownership keep their existing single anchor.
func furniture_bounds(item:Dictionary)->Rect2i:
	var origin=Vector2i(int(item.x),int(item.z))
	var size=furniture_size(str(item.kind))
	if size==Vector2i.ONE or size==Vector2i.ZERO:return Rect2i(origin,size)
	var far=size-Vector2i.ONE
	match posmod(int(item.get("rot",0)),4):
		0:return Rect2i(origin-Vector2i(0,far.y),size)
		1:return Rect2i(origin,Vector2i(size.y,size.x))
		2:return Rect2i(origin-Vector2i(far.x,0),size)
		_:return Rect2i(origin-Vector2i(far.y,far.x),Vector2i(size.y,size.x))

func furniture_cells(item:Dictionary)->Array[Vector2i]:
	return _bounds_cells(furniture_bounds(item))

# The stove owns an extra finish and furniture clearance, not a solid.
# Derive it from the same rotated workface as cooking; never persist a
# second object or add the tile to walking, picking or old save repair.
func stove_work_tile(item:Dictionary)->Vector2i:
	return workface_cell(item) if service_kind(item.kind)=="stove" else Vector2i(-1,-1)

const STATION_ROLES={"stove":"chef","sink":"cleaner","register":"cashier"}

func station_work_tile(item:Dictionary)->Vector2i:
	match service_kind(item.kind):
		"stove","sink":return workface_cell(item)
		"register":return checkout_rear(item)
	return Vector2i(-1,-1)

func station_tiles(layout:Array)->Dictionary:
	var result={}
	for item in layout:
		var cell=station_work_tile(item)
		if cell==Vector2i(-1,-1):continue
		# Older layouts may point two appliances at the same post. Preserve
		# both identities so existing work claims can arbitrate turns.
		if not result.has(cell):result[cell]={}
		result[cell][int(item.get("id",-1))]=STATION_ROLES[service_kind(item.kind)]
	return result

func station_permits(cell:Vector2i,role:String="",station_id:int=-1)->bool:
	if active_routes==null:navigation_cells()
	if not _station_tiles.has(cell):return true
	return station_id>=0 and _station_tiles[cell].get(station_id)==role

func placement_cells(item:Dictionary)->Array[Vector2i]:
	var result=furniture_cells(item)
	var tile=station_work_tile(item)
	if tile!=Vector2i(-1,-1):result.append(tile)
	return result

func _bounds_cells(bounds:Rect2i)->Array[Vector2i]:
	if bounds.size==Vector2i.ONE:return [bounds.position]
	var cells:Array[Vector2i]=[]
	for z in range(bounds.position.y,bounds.end.y):
		for x in range(bounds.position.x,bounds.end.x):cells.append(Vector2i(x,z))
	return cells

func solid_cells(layout:Array)->Dictionary:
	var blocked={}
	for item in layout:
		var bounds=furniture_bounds(item)
		if bounds.size==Vector2i.ONE:
			blocked[bounds.position]=true
			continue
		for tile in _bounds_cells(bounds):blocked[tile]=true
	return blocked

func _split_by_wall(bounds:Rect2i,walls:Array)->bool:
	if bounds.size==Vector2i.ONE:return false
	for wall in walls:
		var sides=WallGeometry.adjacent_cells(wall)
		if bounds.has_point(sides[0]) and bounds.has_point(sides[1]):return true
	return false

func item_at(x: int, z: int) -> Dictionary:
	for item in items:
		if furniture_bounds(item).has_point(Vector2i(x,z)):
			return item
	return {}


func rebuild_dining_sets():
	# During Decorate, registered sets are authoritative. A complete set
	# purchase must not rediscover unrelated solo pieces in the room.
	var layout=items
	if decoration_session_active:
		var members={}
		for group in dining_sets:
			members[int(group.table_id)]=true;members[int(group.seat_id)]=true
		layout=items.filter(func(part):return members.has(int(part.id)))
	dining_sets=DiningSets.migrate(layout,customers,dining_sets)

# A moved piece retains its individual price, including zero.
# Direct purchases still use the mixed old/new receipt rule.
func join_loose_dining(part:Dictionary,preserve_basis:bool=false):
	if part.kind not in ["table","chair","bench"] or (preserve_basis and part.has("paid_cost")):return
	var candidates=[part]
	var partners=["chair","bench"] if part.kind=="table" else ["table"]
	var cell=Vector2i(part.x,part.z)
	for step in DiningSets.DIRECTIONS:
		var peer=item_at(part.x+step.x,part.z+step.y)
		if peer.get("kind") not in partners or (preserve_basis and peer.has("paid_cost")):continue
		if edge_blocked(cell,cell+step) or not dining_set_for(int(peer.id)).is_empty():continue
		candidates.append(peer)
	if candidates.size()>1:dining_sets.append_array(DiningSets.migrate(candidates,customers))

func dining_set_for(id:int)->Dictionary:return DiningSets.group_for(dining_sets,id)
func logical_item_id(id:int)->int:
	var group=dining_set_for(id);return int(group.table_id) if not group.is_empty() else id
func logical_kind(id:int)->String:return DiningSets.product_for_variant(dining_variant_for(id)) if not dining_set_for(id).is_empty() else str(get_item(id).get("kind",""))
func logical_rotation(id:int)->int:
	var group=dining_set_for(id);return int(group.rot) if not group.is_empty() else int(get_item(id).get("rot",0))
func logical_members(id:int)->Array:
	var group=dining_set_for(id);return [int(group.table_id),int(group.seat_id)] if not group.is_empty() else [id]
# The complete draft stays memory-only until Apply. Persistence during an
# interrupted session uses its baseline, including the original wallet/custody.
# IDs are stable through moves; only successful purchases/sales change this ledger.
var decoration_session_active=false
# Derived membership indexes: bounded by the existing service ledgers and
# replaced when the canonical registry object changes. Never serialized.
var _layout_hold_source:Dictionary={}
var _layout_hold_members:Dictionary={}
func layout_held(scope:String,id:int)->bool:
	if not service_snapshot.has("layout_hold"):return false
	var source:Dictionary=service_snapshot.get("layout_hold",{})
	if not is_same(source,_layout_hold_source):
		_layout_hold_source=source;_layout_hold_members.clear()
		for key in ["guests","staff","dishes","floor"]:
			var members={}
			for row in source.get(key,[]):members[int(row.index if key=="staff" else row.id)]=true
			_layout_hold_members[key]=members
	return _layout_hold_members.get(scope,{}).has(id)

var decoration_purchases:Dictionary={}
var decoration_build_purchases:Dictionary={}
var _decoration_baseline:Dictionary={}
const DECORATION_STATE=[
	"items","storage","storage_used","customers","outside_queue","parking_owned","parking_paid_cost","parking_visits",
	"dining_sets","built_walls","wall_attachments","_next_wall_id","_next_attachment_id",
	"floor_style","floor_finishes",
	"coins","owned_parcels","expanded","width","depth","cooks","waiters","cleaners","cashiers",
	"duty_targets","duty_counts","payroll_elapsed","payroll_accrued","wages_due","total_wages_paid",
	"served","total_earned","total_cleaned","_next_item_id","_next_customer_id","operating_open",
	"included_bin_pending","included_checkout_pending","register_unplaced","next_checkout_ticket","service_snapshot",
	"tutorial_state","loaded_save_version","first_guest_pending","first_guest_start","_arrival_elapsed",
	"_walking_customer_id","wall_actor_positions","guest_obstacle_positions","checkout_staff_claims",
	"last_error","last_event","_legacy_building_original","restaurant"
]
func _copy_decoration_state(source:Dictionary):
	for key in source:
		var value=source[key]
		set(key,value.duplicate(true) if value is Array or value is Dictionary else value)
	_wall_index_revision=-1;_collision_revision=-1
	_navigation_signature.clear()
	_motion_preview_cache.clear();_mobility_validated.clear();_visible_land_bounds_dirty=true
func _restore_decoration_baseline(target):
	# Cancel and background saves both discard draft progress but retain Skip.
	# Read it first because Cancel restores the live model in place.
	var skipped = tutorial_state.get("status") == "skipped"
	target._copy_decoration_state(_decoration_baseline)
	if skipped and target.tutorial_state.get("status") != "completed":
		if target.tutorial_state.is_empty():
			target.tutorial_state=preload("res://scripts/gameplay/cafe_tutorial_state.gd").begin(target.served)
		target.tutorial_state.status="skipped"

func cancel_decoration_session()->bool:
	if not decoration_session_active:return false
	_restore_decoration_baseline(self)
	finish_decoration_session()
	return true
func record_decoration_credit(amount:int):
	# A confirmed external grant belongs to both the live wallet and the
	# baseline. The controller already credited the live wallet exactly once.
	if decoration_session_active:_decoration_baseline.coins+=amount
func begin_decoration_session():
	if decoration_session_active:return
	_decoration_baseline.clear()
	for key in DECORATION_STATE:
		var value=get(key)
		_decoration_baseline[key]=value.duplicate(true) if value is Array or value is Dictionary else value
	decoration_session_active=true;decoration_purchases.clear();decoration_build_purchases.clear();_notify()
func finish_decoration_session():
	_parking_session_purchase=false
	_decoration_baseline.clear()
	decoration_session_active=false;decoration_purchases.clear();decoration_build_purchases.clear();_notify()
func record_decoration_purchase(id:int,paid:int):
	if decoration_session_active:decoration_purchases[id]=paid
func consume_decoration_purchase(ids:Array):
	for id in ids:decoration_purchases.erase(int(id))
func decoration_refund_bonus(id:int)->int:
	var bonus=0
	for member in logical_members(id):
		var paid=int(decoration_purchases.get(member,0))
		bonus+=paid-int(paid/2)
	return bonus if decoration_session_active else 0
func record_decoration_build_purchase(category:String,id:int,paid:int):
	if decoration_session_active:decoration_build_purchases[category+":"+str(id)]=paid
# coins is the spendable draft while decorating. Keep replacement funds
# reserved for other purchases until Apply publishes the draft, or X discards it.
func wallet_balance()->int:
	var balance=coins
	if decoration_session_active and not decoration_build_purchases.is_empty():
		for wall in _decoration_baseline.get("built_walls",[]):
			var id=WallGeometry.identity(wall)
			if decoration_build_purchases.has(id):
				balance+=int(decoration_build_purchases[id])-int(wall.refund_credit)
	return balance

func _replaced_original(wall:Dictionary)->Dictionary:
	var id=WallGeometry.identity(wall)
	if decoration_session_active and decoration_build_purchases.has(id):
		for original in _decoration_baseline.get("built_walls",[]):
			if WallGeometry.identity(original)==id:return original
	return {}

func wall_refund(key:String)->int:
	var wall=get_wall(key)
	if wall.is_empty():return 0
	var receipt=WallGeometry.identity(wall)
	if decoration_session_active and decoration_build_purchases.has(receipt):return int(decoration_build_purchases[receipt])
	return int(wall.refund_credit)

func wall_attachment_refund(id:int)->int:
	var attachment=get_wall_attachment(id)
	if attachment.is_empty():return 0
	var receipt="opening:"+str(id)
	if decoration_session_active and decoration_build_purchases.has(receipt):return int(decoration_build_purchases[receipt])
	return int(int(attachment.paid_cost)/2)
func logical_refund(id:int)->int:
	if get_item(id).is_empty():return 0
	if decoration_session_active and dining_set_for(id).is_empty() and decoration_purchases.has(id):return int(decoration_purchases[id])
	var item=get_item(id)
	if dining_set_for(id).is_empty() and item.has("paid_cost"):return int(int(item.paid_cost)/2)+decoration_refund_bonus(id)
	if not review_policy.is_empty() and dining_set_for(id).is_empty():
		return int(int(review_policy.legacy_prices.get(item.kind,0))/2)+decoration_refund_bonus(id)
	return DiningSets.refund(self,id)+decoration_refund_bonus(id)
func stored_ids(kind:String)->Array:return Storage.ids_for(self,kind)
func store_item(id:int)->bool:return Storage.store(self,id)
func place_stored(id:int,x:int,z:int,rot:int=0,actors:Array=[])->bool:return Storage.place(self,id,x,z,rot,actors)
func logical_item_count()->int:return items.size()-dining_sets.size()
func placement_parts(kind:String,x:int,z:int,rot:int,id:int=-1)->Array[Dictionary]:
	if is_dining_product(kind) or not dining_set_for(id).is_empty():return DiningSets.parts(self,x,z,rot,id,DiningSets.variant_for_product(kind))
	return [{"id":id if id>=0 else -100,"kind":kind,"x":x,"z":z,"rot":rot}]

func can_place(kind: String, x: int, z: int, ignore_id: int = -1, rot: int = 0, actor_positions: Array = []) -> bool:
	last_error = "";last_placement_issue={}
	if is_dining_product(kind) or not dining_set_for(ignore_id).is_empty():return DiningSets.can_place(self,x,z,rot,ignore_id,actor_positions)
	if kind=="register" and ignore_id<0 and not stored_ids("register").is_empty():return _fail("Use the register you own in Storage")
	if kind=="register" and ignore_id<0 and not (included_checkout_pending or register_unplaced):return _fail("The included register is already placed")
	if price_of(kind) < 0:return _fail("Unknown furnishing")
	var candidate={"id":ignore_id,"kind":kind,"x":x,"z":z,"rot":posmod(rot,4)}
	var bounds=furniture_bounds(candidate)
	if not bounds.has_area():return _fail("Invalid furnishing footprint")
	for cell in _bounds_cells(bounds):
		if not is_floor_owned(cell):
			return _fail("Buy this plot first" if not parcel_at(cell).is_empty() else "That tile is outside the cafe")
	var work=station_work_tile(candidate)
	if work!=Vector2i(-1,-1) and not is_floor_owned(work):return _fail("Leave a floor tile for the station worker")
	if _split_by_wall(bounds,built_walls):return _fail("A wall crosses this furnishing")
	var proposed: Array[Dictionary] = []
	for item in items:
		if int(item.id)==ignore_id:continue
		var other=furniture_bounds(item)
		if bounds.intersects(other):return _fail("That tile is occupied")
		var reserved=station_work_tile(item)
		if reserved!=Vector2i(-1,-1) and (bounds.has_point(reserved) or work==reserved):return _fail("Keep the station work tile clear")
		if work!=Vector2i(-1,-1) and other.has_point(work):return _fail("Keep the station work tile clear")
		proposed.append(item)
	proposed.append(candidate)
	var actor_error:=Checkout.placement_error(self,proposed[-1],proposed,actor_positions) if kind=="register" else _furniture_actor_error([proposed[-1]],proposed,actor_positions)
	if actor_error!="":return _fail(actor_error)
	# Entry, walking routes and other station workfaces are operational facts.
	# They do not change the physical legality of an owned, clear footprint.
	return true

func place(kind: String, x: int, z: int, rot: int = 0, actor_positions: Array = []) -> bool:
	if is_dining_product(kind):return DiningSets.place(self,x,z,rot,DiningSets.variant_for_product(kind),actor_positions)
	if not can_place(kind, x, z, -1, rot, actor_positions):
		return false
	if kind=="register":
		Checkout.adopt(self,{"id":_next_item_id,"kind":"register","x":x,"z":z,"rot":posmod(rot,4)})
		return true
	var price := price_of(kind)
	if coins < price:
		return _fail("Not enough coins · need %s" % Money.amount(price))
	var item: Dictionary = {"id": _next_item_id, "kind": kind, "x": x, "z": z, "rot": posmod(rot, 4)}
	# A zero quote is still a known purchase basis. Only the included bin
	# keeps its historical resale exception; the register is adopted above.
	if kind!="bin" or not included_bin_pending:item.paid_cost=price
	items.append(item)
	if kind=="bin":included_bin_pending=false
	_next_item_id += 1
	coins -= price
	record_decoration_purchase(int(item.id),price)
	join_loose_dining(item)
	last_event = "Placed %s · −%s coins" % [kind, Money.amount(price)]
	_notify()
	return true


func layout_access_issues(layout:Array=items)->Array:
	return LayoutAccess.issues(self,layout)

func placement_access_issues(kind:String,x:int,z:int,ignore_id:int=-1,rot:int=0)->Array:
	var proposed:Array[Dictionary]=[]
	var omitted=logical_members(ignore_id) if ignore_id>=0 else []
	for item in items:
		if int(item.id) not in omitted:proposed.append(item)
	proposed.append_array(placement_parts(kind,x,z,rot,ignore_id))
	return layout_access_issues(proposed)

func can_move(id:int,x:int,z:int,rot:int=0,actor_positions:Array=[])->bool:
	var key=[revision,id,x,z,rot,hash(catalog),hash(items),hash(customers),hash(actor_positions),hash(built_walls),hash(wall_attachments),hash(owned_parcels)]
	var transaction:Dictionary
	if _motion_preview_cache.get("key",[])==key:transaction=_motion_preview_cache
	else:
		transaction=FurnitureMotion.plan(self,id,x,z,rot,actor_positions)
		_motion_preview_cache={"key":key,"ok":bool(transaction.ok),"error":str(transaction.get("error","")),"issue":transaction.get("issue",{}).duplicate(true)}
	last_error="" if transaction.ok else str(transaction.error)
	last_placement_issue=transaction.get("issue",{}).duplicate(true)
	return bool(transaction.ok)

func move(id: int, x: int, z: int, rot: int = 0, actor_positions: Array = []) -> bool:
	return FurnitureMotion.commit(self,FurnitureMotion.plan(self,id,x,z,rot,actor_positions))

func _layout_motion_geometry_error(guests:Array,layout:Array,walls:Array,ownership:Array,openings:Array,keys=null)->String:
	return FurnitureMotion.geometry_error(self,guests,layout,walls,ownership,openings,keys)

func _move_static(id: int, x: int, z: int, rot: int = 0, actor_positions: Array = []) -> bool:
	if not dining_set_for(id).is_empty():return DiningSets.move(self,id,x,z,rot,actor_positions)
	var item := get_item(id)
	if item.is_empty():
		return _fail("Select a furnishing first")
	if _item_in_use(id):
		return _fail("Wait until the table is cleaned before moving its furniture")
	if not can_place(str(item.kind), x, z, id, rot, actor_positions):
		return false
	var changed_cell := int(item.x) != x or int(item.z) != z
	item.x = x
	item.z = z
	item.rot = posmod(rot, 4)
	if changed_cell:join_loose_dining(item,true)
	last_event = "Moved %s" % item.kind
	_notify()
	return true


func remove(id: int, refund: bool = true) -> bool:
	if not review_policy.is_empty():
		var reason=Progression.sale_error(self,logical_item_id(id))
		if reason!="":return _fail(reason)
	if not dining_set_for(id).is_empty():return DiningSets.remove(self,id,refund)
	var item := get_item(id)
	if item.is_empty():
		return _fail("Select a furnishing first")
	if _item_in_use(id):
		return _fail("Wait until the table is cleaned before removing its furniture")
	var essential_error := _essential_removal_error([id])
	if essential_error != "":
		return _fail(essential_error)
	var returned: int = logical_refund(id) if refund else 0
	consume_decoration_purchase([id])
	items.erase(item)
	if item.kind=="register":register_unplaced=true
	coins += returned
	last_error = ""
	last_event = "Removed %s · +%s coins" % [item.kind, Money.amount(returned)]
	_notify()
	return true


func _essential_removal_error(removed_ids: Array) -> String:
	# SERVICE_KINDS already defines the model's dining and service furniture.
	# Check the proposed layout before any item, group or wallet mutation.
	var required: Array[String] = []
	var removes_dining := false
	var proposed: Array[Dictionary] = []
	for item in items:
		if int(item.id) not in removed_ids:
			proposed.append(item)
		elif not dining_set_for(int(item.id)).is_empty():
			removes_dining = true
		elif service_kind(item.kind) in SERVICE_KINDS and str(item.kind) not in ["table", "chair", "bench", "bin"]:
			required.append(service_kind(item.kind))
	if required.is_empty() and not removes_dining:
		return ""
	if not operating_open:
		return "" if closed_build_ready() else "Let guests and active cleanup finish before removing essential equipment"
	var reachable := _sale_reachable_in(proposed)
	for kind in required:
		var replacement := false
		for item in proposed:
			if service_kind(item.kind) == kind and _sale_station_usable_in(item, proposed, reachable):
				replacement = true
				break
		if not replacement:
			return "Keep a usable %s before selling this one" % name_of(kind).to_lower()
	if removes_dining:
		var guest_reachable := _wall_reachable(built_walls, proposed, owned_parcels)
		# Only registered groups can admit diners; adjacent legacy loose parts
		# are not silently relinked by the existing linked-sale path.
		for group in dining_sets:
			if int(group.table_id) in removed_ids or int(group.seat_id) in removed_ids:
				continue
			var table: Dictionary = get_item(int(group.table_id))
			var seat: Dictionary = get_item(int(group.seat_id))
			if table.is_empty() or seat.is_empty():
				continue
			var table_cell := Vector2i(int(table.x), int(table.z))
			var seat_cell := Vector2i(int(seat.x), int(seat.z))
			if edge_blocked(table_cell, seat_cell):
				continue
			if _chair_egress_cells_in(seat_cell, table_cell - seat_cell, built_walls, guest_reachable).is_empty():
				continue
			for side in table_service_cells(table, proposed):
				if reachable.has(side):
					return ""
		return "Keep a usable table set before selling this one"
	return ""


func closed_build_ready()->bool:
	if operating_open or not customers.is_empty():return false
	if not service_snapshot.get("records",[]).is_empty():return false
	if not service_snapshot.get("dishwashing",{}).get("dishes",[]).is_empty():return false
	for staff in service_snapshot.get("staff",[]):
		if str(staff.get("job_kind",""))!="" or int(staff.get("station_id",-1))!=-1:return false
	return true

func opening_readiness_error()->String:
	var reachable=_sale_reachable_in(items)
	for kind in ["stove","beverage","sink","register"]:
		var usable=false
		for item in items:
			if service_kind(item.kind)==kind and _sale_station_usable_in(item,items,reachable):usable=true;break
		if not usable:return "Place a usable %s before opening"%name_of(kind).to_lower()
	if register_unplaced or included_checkout_pending:return "Place the included register before opening"
	if boundary_entries().is_empty():return "Keep an entrance before opening"
	for group in dining_sets:
		var table=get_item(int(group.table_id));var seat=get_item(int(group.seat_id))
		var tc=Vector2i(int(table.x),int(table.z));var sc=Vector2i(int(seat.x),int(seat.z))
		if edge_blocked(tc,sc) or _chair_egress_cells_in(sc,tc-sc,built_walls,_wall_reachable(built_walls,items,owned_parcels)).is_empty():continue
		for cell in table_service_cells(table,items):
			if reachable.has(cell):return ""
	return "Place a usable table set before opening"

func _sale_reachable_in(layout: Array[Dictionary], query:Dictionary={}) -> Dictionary:
	# Match the runtime's staff grid and model wall-edge rules from
	# the landing. Actor positions, reservations and current jobs are temporary.
	var blocked:Dictionary=solid_cells(layout) if query.is_empty() else query.cells
	if blocked.has(ENTRY_LANDING):
		return {}
	var private_cells=station_tiles(layout)
	var reachable: Dictionary = {ENTRY_LANDING: true}
	var queue: Array[Vector2i] = [ENTRY_LANDING]
	var cursor := 0
	while cursor < queue.size():
		var cell := queue[cursor]
		cursor += 1
		for direction in DIRECTIONS:
			var next: Vector2i = cell + direction
			if reachable.has(next) or blocked.has(next) or not staff_floor_owned(next,layout) or edge_blocked(cell, next):
				continue
			reachable[next] = true
			if not private_cells.has(next):queue.append(next)
	return reachable


func _sale_station_usable_in(item: Dictionary, layout: Array[Dictionary], reachable: Dictionary, query:Dictionary={}) -> bool:
	if str(item.kind)=="bin":
		for cell in bin_service_cells(item,layout,query):
			if reachable.has(cell):return true
		return false
	if not _workface_open_in(item, layout) or not reachable.has(workface_cell(item)):
		return false
	return true


func staff_count(role:String)->int:return staff_roster().get(role,0)
func staff_roster()->Dictionary:return {"chef":cooks,"waiter":waiters,"cleaner":cleaners,"cashier":cashiers}
func wage_rate()->int:return int(duty_counts.chef)*int(WAGE_RATES.chef)+int(duty_counts.waiter)*int(WAGE_RATES.waiter)+int(duty_counts.cleaner)*int(WAGE_RATES.cleaner)+int(duty_counts.get("cashier",0))*int(WAGE_RATES.cashier)
func usable_stoves()->int:
	var fronts={}
	for item in items:
		if service_kind(item.kind)!="stove" or not _workface_open_in(item,items):continue
		var front=workface_cell(item)
		if not path_between(ENTRY_LANDING,front).is_empty():fronts[front]=true
	return fronts.size()
func hire_reason(role:String)->String:
	if role=="cashier":return "Included cashier waiting for space" if included_checkout_pending else "Included"
	if not STAFF_CAPS.has(role):return "Unknown role"
	if staff_count(role)>=int(STAFF_CAPS[role]):return "Team full"
	if int(duty_targets[role])<staff_count(role):return "Resume first"
	if role=="chef" and usable_stoves()<=int(duty_counts.chef):return "Add stove"
	if wages_due>0:return "Wages due"
	if coins<int(HIRE_FEES[role]):return "Not enough coins"
	return ""
func request_duty(role:String,change:int)->bool:
	if role=="cashier":return _fail("The included cashier stays on duty while deployed")
	if not STAFF_CAPS.has(role) or change not in [-1,1]:return _fail("Unknown shift change")
	var desired=int(duty_targets[role])+change
	if desired<1:return _fail("Keep one core worker on duty")
	if desired>staff_count(role):return _fail("Everyone is already on duty")
	if role=="chef" and change>0 and desired>usable_stoves():return _fail("Add stove")
	duty_targets[role]=desired;last_error="";last_event="Finish current job, then off duty" if change<0 else "Back on duty · no fee";_notify();return true
func hire_staff(role:String)->bool:
	var reason=hire_reason(role)
	if reason!="":return _fail(reason)
	var fee=int(HIRE_FEES[role])
	coins-=fee
	match role:
		"chef":cooks+=1
		"waiter":waiters+=1
		"cleaner":cleaners+=1
	duty_targets[role]=int(duty_targets[role])+1;duty_counts[role]=int(duty_counts[role])+1
	last_error="";last_event="Hired %s · −%s"%[role,Money.amount(fee)];_notify();return true
func hire_cook()->bool:return hire_staff("chef")
func advance_payroll(delta:float,on_duty:bool)->Dictionary:
	if not on_duty or not is_finite(delta) or delta<=0:return {"paid":0,"charged":0,"due":wages_due}
	# Only simulated on-duty time accrues. No wall-clock/offline timestamp is
	# stored. Joining mid-cycle pays only the actual fraction worked.
	var time=minf(delta,60.0);var charged=0
	while time>.000001:
		var part=minf(time,60.0-payroll_elapsed)
		payroll_elapsed+=part;payroll_accrued+=float(wage_rate())*part/60.0;time-=part
		if payroll_elapsed>=60.0-.000001:
			var bill=floori(payroll_accrued+.000001);payroll_accrued=maxf(0,payroll_accrued-bill);payroll_elapsed=0.0;wages_due+=bill;charged+=bill
	var paid=mini(coins,wages_due)
	if paid>0:coins-=paid;wages_due-=paid;total_wages_paid+=paid
	# A visible outstanding balance is recoverable from later meal income;
	# never negative cash, hidden offline bankruptcy or lost existing service.
	return {"paid":paid,"charged":charged,"due":wages_due}


func _parcel_geometric_ring(parcel:Dictionary)->int:
	# A ring is spatial distance from the starter footprint, not a ledger row.
	var right_band=maxi(0,ceili(float(parcel.x+parcel.w-BASE_WIDTH)/PARCEL_WIDTH))
	var front_band=maxi(0,ceili(float(parcel.z+parcel.h-BASE_DEPTH)/PARCEL_DEPTH))
	return maxi(right_band,front_band)

func _parcel_geometry(index:int)->Dictionary:
	if index<0 or index>=PARCEL_IDS.size():return {}
	var corner=index>=V11_PARCEL_IDS.size()
	var right=not corner and index>=FRONT_PARCEL_IDS.size()
	var offset=V11_PARCEL_IDS.size() if corner else (FRONT_PARCEL_IDS.size() if right else 0)
	var columns=CORNER_PARCEL_COLUMNS if corner else (RIGHT_PARCEL_COLUMNS if right else PARCEL_COLUMNS)
	var local_index=index-offset
	var row=int(local_index/columns);var column=local_index%columns
	var parcel={"id":PARCEL_IDS[index],"direction":"corner" if corner else ("right" if right else "front"),"row":row,"column":column,
		"x":BASE_WIDTH+column*PARCEL_WIDTH if corner else (BASE_WIDTH+row*PARCEL_WIDTH if right else column*PARCEL_WIDTH),
		"z":BASE_DEPTH+row*PARCEL_DEPTH if corner or not right else column*PARCEL_DEPTH,
		"w":PARCEL_WIDTH,"h":PARCEL_DEPTH,
		"prerequisite":"" if row==0 else PARCEL_IDS[index-columns]}

	parcel["cost"]=PARCEL_RING_COSTS[_parcel_geometric_ring(parcel)-1]
	return parcel

func _parcel_has_owned_neighbor(parcel:Dictionary,ownership:Array)->bool:
	for x in range(int(parcel.x),int(parcel.x)+int(parcel.w)):
		for z in [int(parcel.z)-1,int(parcel.z)+int(parcel.h)]:
			if _floor_owned_in(Vector2i(x,z),ownership):return true
	for z in range(int(parcel.z),int(parcel.z)+int(parcel.h)):
		for x in [int(parcel.x)-1,int(parcel.x)+int(parcel.w)]:
			if _floor_owned_in(Vector2i(x,z),ownership):return true
	return false

func expansion_parcels() -> Array[Dictionary]:
	# Reveal each shared-edge frontier immediately; a whole ledger row need not
	# be bought first. Derive availability from ownership after purchases/load.
	var parcels:Array[Dictionary]=[]
	for index in PARCEL_IDS.size():
		var parcel=_parcel_geometry(index)
		var owned=owned_parcels.has(parcel.id)
		var available=not owned and _parcel_has_owned_neighbor(parcel,owned_parcels)
		parcel["owned"]=owned
		parcel["unlocked"]=available
		# Preserve the original first-ring overview, including the locked corner.
		parcel["visible"]=owned or _parcel_geometric_ring(parcel)==1 or available
		parcels.append(parcel)
	return parcels

func active_expansion_row(direction:String="front")->int:
	var ids=CORNER_PARCEL_IDS if direction=="corner" else (RIGHT_PARCEL_IDS if direction=="right" else FRONT_PARCEL_IDS)
	var columns=CORNER_PARCEL_COLUMNS if direction=="corner" else (RIGHT_PARCEL_COLUMNS if direction=="right" else PARCEL_COLUMNS)
	var rows=CORNER_PARCEL_ROWS if direction=="corner" else (RIGHT_PARCEL_ROWS if direction=="right" else PARCEL_ROWS)
	for row in range(rows):
		for column in range(columns):
			if not owned_parcels.has(ids[row*columns+column]):return row
	return rows

func _ensure_visible_land_bounds():
	# Land ownership determines both axes. Camera pan/zoom, furniture, wages
	# and paint cannot change this derived view; no parcel list is a cache key.
	var floor_size=Vector2i(width,depth)
	if not _visible_land_bounds_dirty and floor_size==_visible_land_floor_size:return
	var bounds=floor_size
	for parcel in expansion_parcels():
		if parcel.visible:
			bounds.x=maxi(bounds.x,int(parcel.x)+int(parcel.w))
			bounds.y=maxi(bounds.y,int(parcel.z)+int(parcel.h))
	_visible_land_bounds=bounds
	_visible_land_floor_size=floor_size
	_visible_land_bounds_dirty=false

func visible_land_depth()->int:
	_ensure_visible_land_bounds()
	return _visible_land_bounds.y

func visible_land_width()->int:
	_ensure_visible_land_bounds()
	return _visible_land_bounds.x

func parcel_by_id(parcel_id:String)->Dictionary:
	var index=PARCEL_IDS.find(parcel_id)
	return expansion_parcels()[index] if index>=0 else {}

func _parcel_index_at(cell:Vector2i)->int:
	if cell.x<0 or cell.x>=MAX_WIDTH or cell.y<0 or cell.y>=MAX_DEPTH:return -1
	if cell.x>=BASE_WIDTH:
		if cell.y>=RIGHT_PARCEL_DEPTH:
			return V11_PARCEL_IDS.size()+int((cell.y-BASE_DEPTH)/PARCEL_DEPTH)*CORNER_PARCEL_COLUMNS+int((cell.x-BASE_WIDTH)/PARCEL_WIDTH)
		return FRONT_PARCEL_IDS.size()+int((cell.x-BASE_WIDTH)/PARCEL_WIDTH)*RIGHT_PARCEL_COLUMNS+int(cell.y/PARCEL_DEPTH)
	if cell.y<BASE_DEPTH:return -1
	return int((cell.y-BASE_DEPTH)/PARCEL_DEPTH)*PARCEL_COLUMNS+int(cell.x/PARCEL_WIDTH)

func parcel_at(cell:Vector2i)->Dictionary:
	var index=_parcel_index_at(cell)
	return expansion_parcels()[index] if index>=0 else {}

func is_floor_owned(cell:Vector2i)->bool:return _floor_owned_in(cell,owned_parcels)

func _floor_owned_in(cell:Vector2i,ownership:Array,layout_depth:int=MAX_DEPTH)->bool:
	if cell.x<0 or cell.x>=MAX_WIDTH or cell.y<0 or cell.y>=mini(layout_depth,MAX_DEPTH):return false
	if cell.x<BASE_WIDTH and cell.y<BASE_DEPTH:return true
	var index=_parcel_index_at(cell)
	return index>=0 and ownership.has(PARCEL_IDS[index])

func _ownership_connected(ownership:Array)->bool:
	for id in ownership:
		var parcel=_parcel_geometry(PARCEL_IDS.find(id))
		if parcel.is_empty():return false
	# Flood the parcel graph from the starter footprint. Neighbouring corner
	# plots alone cannot validate an isolated island in a malformed save.
	var connected:Array=[]
	var remaining=ownership.duplicate()
	while not remaining.is_empty():
		var grew=false
		for id in remaining.duplicate():
			if _parcel_has_owned_neighbor(_parcel_geometry(PARCEL_IDS.find(id)),connected):
				connected.append(id);remaining.erase(id);grew=true
		if not grew:return false
	return true

func _depth_for(ownership:Array)->int:
	var result=BASE_DEPTH
	for id in ownership:
		var parcel=_parcel_geometry(PARCEL_IDS.find(id))
		if not parcel.is_empty():result=maxi(result,int(parcel.z)+int(parcel.h))
	return result

func _width_for(ownership:Array)->int:
	var result=BASE_WIDTH
	for id in ownership:
		var parcel=_parcel_geometry(PARCEL_IDS.find(id))
		if not parcel.is_empty():result=maxi(result,int(parcel.x)+int(parcel.w))
	return result

func owned_floor_count()->int:return BASE_WIDTH*BASE_DEPTH+owned_parcels.size()*PARCEL_WIDTH*PARCEL_DEPTH

func _sync_floor_bounds()->void:
	width=_width_for(owned_parcels);depth=_depth_for(owned_parcels);expanded=owned_parcels.size()==PARCEL_IDS.size()
	# Purchase, reset/new game and successful load all finish ownership here.
	_visible_land_bounds_dirty=true

func next_parcel()->Dictionary:
	for parcel in expansion_parcels():
		if not parcel.owned and parcel.unlocked:return parcel
	return {}

func buy_parcel(parcel_id:String)->bool:
	var parcel=parcel_by_id(parcel_id)
	if parcel.is_empty():return _fail("Choose a FOR SALE sign")
	if parcel.owned:return _fail("You already own this plot")
	if not parcel.unlocked:return _fail("Buy adjacent land first")
	if coins<int(parcel.cost):return _fail("Not enough coins · %s needed"%Money.amount(int(parcel.cost)))
	coins-=int(parcel.cost);owned_parcels.append(parcel_id);owned_parcels.sort();_sync_floor_bounds()
	last_error="";last_event="Plot bought · −%s"%Money.amount(int(parcel.cost));_notify();return true

func expand()->bool:
	var parcel=next_parcel()
	return buy_parcel(str(parcel.id)) if not parcel.is_empty() else _fail("All plots owned")


func wall_segments() -> Array[Dictionary]:
	var result:Array[Dictionary]=[]
	for host in collision_wall_hosts():
		if not host.shell:continue
		for segment in OpeningGeometry.solid_segments(host,built_walls,wall_attachments):result.append(segment)
	return result

func boundary_has_wall(cell:Vector2i,outward:Vector2i)->bool:
	return edge_blocked(cell,cell+outward)

func boundary_entries() -> Array[Dictionary]:
	if active_routes!=null:return active_routes.entries
	## Only the west roadside corridor is public. Because interior coordinates
	## are nonnegative, x=0 and LEFT are the only possible threshold. Visiting
	## these in increasing z preserves the original route tie order.
	var entries: Array[Dictionary] = []
	if width<=0:return entries
	var occupied:=navigation_cells()
	for z in range(depth):
		var cell:=Vector2i(0,z)
		if not is_floor_owned(cell) or bool(occupied.get(cell,false)) or _station_tiles.has(cell):continue
		var outside:=cell+Vector2i.LEFT
		if _public_exterior_cell(outside) and not boundary_has_wall(cell,Vector2i.LEFT):
			entries.append({"cell":cell,"outside":outside,"direction":Vector2i.LEFT})
	return entries

func _public_exterior_cell(cell:Vector2i,ownership:Variant=null)->bool:
	# The west roadside corridor is the only public cafe approach. Buying a
	# plot adds indoor floor, not public access around its other edges.
	return cell.x<0 and not _floor_owned_in(cell,owned_parcels if ownership==null else ownership)

func _arrival_front()->float:return maxf(EXTERIOR_ARRIVAL_FRONT,float(depth)+.5)
func _exit_front()->float:return maxf(EXTERIOR_EXIT_FRONT,float(depth)+1.4)
func _arrival_right()->float:return maxf(EXTERIOR_ARRIVAL_RIGHT,float(width)+1.76)
func _exit_right()->float:return maxf(EXTERIOR_EXIT_RIGHT,float(width)+.85)
func _departure_exit_z(id:int)->float:return -2.5 if id%2==0 else maxf(12.5,float(depth)+2.5)
func departure_target_z(guest:Dictionary)->float:
	# Keep the street endpoint rule for pedestrians; car guests cross at the parking link.
	if OS.has_feature("pc") and guest.get("parking_visit",false):return Parking.HANDOFF.y
	return _departure_exit_z(int(guest.id))


func _exterior_approach(entry: Dictionary, arriving: bool, exit_z: float = 12.5) -> Array[Vector2]:
	var outside := cell_center(entry.outside)
	# Only an owned threshold opening directly onto the corridor qualifies.
	# This also refuses stale north/right/front candidates without a shortcut.
	if entry.direction!=Vector2i.LEFT or entry.outside.x!=-1 or not _public_exterior_cell(entry.outside):return []
	if arriving:return [Vector2(ARRIVAL_LANE_X,outside.y),outside]
	# Turn a quarter tile past the outside cell, preserving active guest routes.
	var lane := float(entry.outside.x) - .25
	return [outside,Vector2(lane,outside.y),Vector2(lane,exit_z)]


func guest_access_for(chair_id: int, arriving: bool = true, start: Vector2 = Vector2(ARRIVAL_LANE_X, ARRIVAL_START_Z), exit_z: float = 12.5, table_id: int = -1, customer_id: int = -1) -> Dictionary:
	## Prefer a reachable chair side, then the shortest complete valid journey.
	## A rear approach remains a compatibility fallback if both sides are blocked.
	## Only traverse owned floor.
	if arriving:return _arrival_access(chair_id,start,table_id,{})
	var chair := get_item(chair_id)
	if chair.is_empty():
		return {}
	var chair_cell := Vector2i(int(chair.x), int(chair.z))
	var entrances:=boundary_entries()
	if entrances.is_empty():return {}
	var forward:=_chair_table_direction(chair_id,table_id)
	var approaches:=chair_egress_cells(chair_id,table_id,active_routes.reachable if active_routes!=null else null)
	if approaches.is_empty():return {}
	var graph=walk_table("guest")
	var best_path:Array[Vector2i]=[]
	var best_entry:Dictionary={}
	var best_approach:=Vector2i.ZERO
	var best_rank:=4
	var best_length:=INF
	for entry in entrances:
		for approach in approaches:
			var direction:=approach-chair_cell
			var rank:=0 if direction.x*forward.x+direction.y*forward.y==0 else 1
			if _egress_occupied(customer_id,approach):rank+=2
			var path=graph.route(entry.cell,approach)
			if path.is_empty():continue
			var length:=walk_length(path,cell_center(chair_cell).distance_to(cell_center(approach)))
			var prior:=cell_center(entry.cell)
			for next in _exterior_approach(entry,false,exit_z):
				length+=prior.distance_to(next)
				prior=next
			if rank<best_rank or (rank==best_rank and length+.000001<best_length):
				best_rank=rank;best_length=length;best_entry=entry;best_approach=approach;best_path=path
	if best_entry.is_empty():return {}
	var route:Array[Vector2]=[]
	for cell in best_path:route.append(cell_center(cell))
	route.reverse()
	route.append_array(_exterior_approach(best_entry,false,exit_z))
	return {"entry_cell":best_entry.cell,"entry_direction":best_entry.direction,
		"entry_outside":best_entry.outside,"approach":best_approach,"route":route,
		"length":best_length,"chair_approach":"side" if best_rank%2==0 else "rear_fallback"}

static func walk_length(path:Array,length:float=0.0)->float:
	for i in range(1,path.size()):
		length+=Vector2(path[i]-path[i-1]).length()
	return length

func _arrival_access(chair_id:int,start:Vector2,table_id:int,index:Dictionary)->Dictionary:
	var chair:=get_item(chair_id)
	if chair.is_empty():return {}
	if index.is_empty():
		# This index belongs to one synchronous admission scan. A new scan
		# always observes direct furniture edits, door changes and ownership.
		index["graph"]=walk_table("guest")
		index["reachable"]=active_routes.reachable if active_routes!=null else _wall_reachable(built_walls,items,owned_parcels)
		index["entries"]=boundary_entries()
		index["start"]=start
		index["trees"]={}
	if index.start!=start:
		# Spawn can admit a second guest from the other street end.
		# Earlier start costs are no longer needed within this scan.
		index.start=start
		index.trees.clear()
	var trees:Dictionary=index.trees
	var chair_cell:=Vector2i(int(chair.x),int(chair.z))
	var forward:=_chair_table_direction(chair_id,table_id)
	var approaches:=_chair_egress_cells_in(chair_cell,forward,built_walls,index.reachable)
	if approaches.is_empty():return {}
	var best_rank:=4
	var best_length:=INF
	var best_entry:Dictionary={}
	var best_approach:=Vector2i.ZERO
	for entry in index.entries:
		var entrance:Vector2i=entry.cell
		if not trees.has(entrance):
			var prefix:=_exterior_approach(entry,true)
			prefix.append(cell_center(entrance))
			trees[entrance]={"prefix":_route_length(start,prefix),"lengths":{}}
		var tree:Dictionary=trees[entrance]
		var lengths:Dictionary=tree.lengths
		for approach in approaches:
			if not lengths.has(approach):
				var path=index.graph.route(entrance,approach)
				if path.is_empty():continue
				lengths[approach]=walk_length(path,tree.prefix)
			var direction:=approach-chair_cell
			var rank:=0 if direction.x*forward.x+direction.y*forward.y==0 else 1
			var length:float=lengths[approach]+cell_center(approach).distance_to(cell_center(chair_cell))
			if rank<best_rank or (rank==best_rank and length+.000001<best_length):
				best_rank=rank;best_length=length;best_entry=entry;best_approach=approach
	if best_entry.is_empty():return {}
	var route:=_exterior_approach(best_entry,true)
	for cell in index.graph.route(best_entry.cell,best_approach):
		route.append(cell_center(cell))
	route.append(cell_center(chair_cell))
	return {"entry_cell":best_entry.cell,"entry_direction":best_entry.direction,
		"entry_outside":best_entry.outside,"approach":best_approach,"route":route,
		"length":best_length,"chair_approach":"side" if best_rank==0 else "rear_fallback"}

func chair_egress_cells(chair_id:int,table_id:int=-1,reachable:Variant=null) -> Array[Vector2i]:
	# Left/right/back only. The diner's own tabletop is never an exit.
	var chair:=get_item(chair_id)
	if chair.is_empty():return []
	var chair_cell:=Vector2i(int(chair.x),int(chair.z))
	var forward:=_chair_table_direction(chair_id,table_id)
	if reachable==null:reachable=_wall_reachable(built_walls,items,owned_parcels)
	var exits=_chair_egress_cells_in(chair_cell,forward,built_walls,reachable)
	navigation_cells()
	for i in range(exits.size()-1,-1,-1):
		if _station_tiles.has(exits[i]):exits.remove_at(i)
	return exits

func _chair_egress_cells_in(chair_cell:Vector2i,forward:Vector2i,walls:Array,reachable:Dictionary,openings=null,keys=null) -> Array[Vector2i]:
	var result:Array[Vector2i]=[]
	for direction in [Vector2i(-forward.y,forward.x),Vector2i(forward.y,-forward.x),-forward]:
		var cell:Vector2i=chair_cell+direction
		if reachable.has(cell) and not _built_edge_blocked(chair_cell,cell,walls,openings,keys):result.append(cell)
	return result

func _chair_egress_error(walls:Array,layout:Array,ownership:Array,guests:Array,openings=null) -> String:
	var reachable:=_wall_reachable(walls,layout,ownership,openings)
	var reserved_error:=_reserved_chair_egress_error(walls,layout,guests,reachable,openings)
	if reserved_error!="":return reserved_error
	var by_id:Dictionary={}
	for item in layout:by_id[int(item.id)]=item
	for group in DiningSets.migrate(layout,guests,dining_sets):
		var chair:Dictionary=by_id[int(group.seat_id)];var table:Dictionary=by_id[int(group.table_id)]
		var cell:=Vector2i(int(chair.x),int(chair.z))
		var forward:=Vector2i(int(table.x),int(table.z))-cell
		if _chair_egress_cells_in(cell,forward,walls,reachable,openings).is_empty():return "Keep a clear chair exit on its left, right or back, connected to the walkway"
	return ""

func _reserved_chair_egress_error(walls:Array,layout:Array,guests:Array,reachable:Dictionary,openings=null,keys=null) -> String:
	# A paid diner has committed to one physical dismount leg, even before
	# its first movement tick. Another exit is not a substitute for that leg.
	var by_id:Dictionary={}
	for item in layout:by_id[int(item.id)]=item
	for guest in guests:
		if not bool(guest.get("dismounting",false)) or bool(guest.get("departure_blocked",false)):continue
		var chair:Dictionary=by_id.get(int(guest.chair_id),{});var table:Dictionary=by_id.get(int(guest.table_id),{})
		if not chair.is_empty() and not table.is_empty():
			var cell:=Vector2i(int(chair.x),int(chair.z))
			var forward:=Vector2i(int(table.x),int(table.z))-cell
			if _chair_egress_cells_in(cell,forward,walls,reachable,openings,keys).has(guest.get("egress_cell")):continue
		return "A guest is getting off this chair · keep its reserved chair exit clear"
	return ""

func reserved_guest_egress() -> Vector2i:
	for guest in customers:
		if int(guest.id)==_walking_customer_id and bool(guest.get("dismounting",false)) and not bool(guest.get("departure_blocked",false)):return guest.egress_cell
	return Vector2i(-100,-100)

func _egress_occupied(_customer_id:int,_cell:Vector2i) -> bool:
	# A dismount is transit. Other people do not block its physical landing.
	return false

func _chair_table_direction(chair_id:int,table_id:int=-1) -> Vector2i:
	# Approach a seat through its open side instead of walking through its back.
	# The table used by the visit overrides a chair's editable idle orientation.
	var chair:=get_item(chair_id)
	if chair.is_empty():return Vector2i.UP
	if table_id<0:
		for guest in customers:
			if int(guest.chair_id)==chair_id:table_id=int(guest.table_id);break
	var table:=get_item(table_id)
	if table.is_empty():
		for item in items:
			if item.kind=="table" and absi(int(item.x)-int(chair.x))+absi(int(item.z)-int(chair.z))==1:
				table=item;break
	if not table.is_empty():return Vector2i(int(table.x)-int(chair.x),int(table.z)-int(chair.z))
	return [Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT][posmod(int(chair.get("rot",0)),4)]


func count_kind(kind: String) -> int:
	var count := 0
	for item in items:
		if item.kind == kind:
			count += 1
	return count


func readiness_text() -> String:
	if count_service_kind("stove") == 0:
		return "Add a stove to cook meals"
	if count_service_kind("beverage") == 0:
		return "Add a beverage station for drinks"
	if count_kind("sink") == 0:
		return "Add a sink to wash dishes"
	if _seating_pairs().is_empty():
		return "Place a chair or bench next to a table"
	return "Cafe ready · service stations connected"


func complete_meal_delivery(customer: Dictionary) -> bool:
	# Main confirms final delivery/custody. Consume that meal once without
	# waiting for another diner's logical stove slot; standalone tick stays timed.
	if str(customer.get("phase", "")) != "cooking" or bool(customer.get("meal_abandoned", false)):
		return false
	if FurnitureMotion.active(customer) or not customers.any(func(active): return is_same(active, customer)):
		return false
	customer.phase = "drinking"
	customer.elapsed = 0.0
	customer.duration = PHASE_SECONDS.drinking
	return true


func tick(delta: float) -> void:
	## Small internal slices keep outcomes stable with variable rendering rates.
	## Pausing is the caller's responsibility. Long offline catch-up is not done.
	if not is_finite(delta) or delta <= 0.0:
		return
	var remaining: float = minf(delta, 60.0)
	while remaining > 0.000001:
		var step: float = minf(remaining, 0.1)
		_tick_step(step)
		remaining -= step


func _tick_service_capacity()->Vector3i:
	var result:=Vector3i.ZERO
	for item in items:
		match service_kind(item.kind):
			"stove":result.x+=1
			"beverage":result.y+=1
			"sink":result.z+=1
	return result

func _tick_step(delta: float) -> void:
	Checkout.advance(self,delta)
	_choose_walker()
	var capacity := _tick_service_capacity()
	# Cooking slot count is pinned at step start, just as before. Drink/sink
	# qualifications and stove speed can reopen after a synchronous listener.
	var cook_slots := mini(cooks, capacity.x)
	var stove_speed := -1.0
	var occupied_cooks := 0
	var occupied_sinks := 0
	var departing: Array[Dictionary] = []
	for customer in customers:
		if layout_held("guests",int(customer.id)):continue
		if FurnitureMotion.active(customer):
			FurnitureMotion.advance(self,customer,delta)
			if bool(customer.get("meal_abandoned",false)) and not FurnitureMotion.active(customer):_begin_departure(customer)
			continue
		var phase: String = str(customer.phase)
		if bool(customer.get("meal_abandoned",false)) and phase not in ["leaving","dirty","cleaning"]:
			_begin_departure(customer);continue
		if phase in ["arriving","leaving","checkout_walk"]:
			customer.waiting = false
			_advance_walk(customer, delta)
			if bool(customer.get("exit_completed",false)):departing.append(customer)
			continue
		if phase in ["checkout_wait","paying"]:continue
		if phase=="ordering" and waiting_for_table_cleanup(customer):
			customer["dirty_table_wait_elapsed"]=minf(3600.,float(customer.get("dirty_table_wait_elapsed",0.0))+delta)
			continue
		customer.erase("dirty_table_wait_elapsed")
		var speed: float = 1.0
		if capacity.x<0 and phase in ["cleaning","drinking"]:capacity=_tick_service_capacity()
		if phase == "cooking":
			if occupied_cooks >= cook_slots:
				continue
			occupied_cooks += 1
			if stove_speed<0.0:stove_speed=_best_stove_speed()
			speed=stove_speed
		elif phase == "drinking" and capacity.y == 0:
			continue
		elif phase == "cleaning":
			if occupied_sinks >= capacity.z:
				continue
			occupied_sinks += 1
		customer.elapsed = float(customer.elapsed) + delta * speed
		if float(customer.elapsed) + 0.000001 < float(customer.duration):
			continue
		var phase_index := PHASES.find(phase)
		if phase == "eating":
			if str(customer.get("settlement_mode","legacy"))=="register":
				Checkout.finish_meal(self,customer);continue
			# No coins are awarded for arrival, orders, drinks, or dirty plates.
			coins += MEAL_PAYMENT
			served += 1
			total_earned += MEAL_PAYMENT
			customer["paid"] = true
			if not review_policy.is_empty():Progression.settle(self,customer)
			last_event = "Meal enjoyed · +%s coins" % Money.amount(MEAL_PAYMENT)
			notify_payment(int(customer.id), MEAL_PAYMENT)
			# A listener may directly replace items without bumping revision.
			capacity=Vector3i(-1,-1,-1);stove_speed=-1.0
			_begin_departure(customer)
			continue
		if phase == "cleaning":
			total_cleaned += 1
			departing.append(customer)
		else:
			customer.phase = PHASES[phase_index + 1]
			customer.elapsed = 0.0
			customer.duration = PHASE_SECONDS[customer.phase]
	_publish_departure_rows(departing)
	var gap_check=advance_traffic.call(delta) if parking_owned and advance_traffic.is_valid() else Callable()
	Parking.advance(self,delta,gap_check)
	OutsideQueue.advance(self,delta)
	if operating_open:_arrival_elapsed += delta
	if operating_open and _arrival_elapsed + 0.000001 >= ARRIVAL_INTERVAL:
		_arrival_elapsed = 0.0
		_spawn_customer()


func _finish_confirmed_runtime_cleanup(confirmed:Dictionary) -> void:
	# Live service has actual dishes, glass, wipe and floor custody. Its
	# exact completed visits need not wait out the standalone model timer.
	if confirmed.is_empty():return
	var retiring:Array[Dictionary]=[]
	for customer in customers:
		var id:=int(customer.id)
		if not confirmed.has(id) or not is_same(confirmed[id],customer):continue
		if layout_held("guests",id) or not is_table_cleanup_debt(customer) or not customer.get("mobility",{}).is_empty():continue
		retiring.append(customer)
	if retiring.is_empty():return
	total_cleaned+=retiring.size()
	_publish_departure_rows(retiring)


func _publish_departure_rows(departing:Array[Dictionary]) -> void:
	_remove_departed_guests(departing)
	if not departing.is_empty():
		for customer in customers:
			if customer.has("dirty_table_wait_elapsed") and not waiting_for_table_cleanup(customer):customer.erase("dirty_table_wait_elapsed")


func _remove_departed_guests(departing:Array[Dictionary])->void:
	if not review_policy.is_empty():
		for guest in departing:restaurant.pending.erase(str(int(guest.id)))
	if departing.size()>1 and _compact_departed_guests(departing):return
	for customer in departing:
		customers.erase(customer)

func _compact_departed_guests(departing:Array[Dictionary])->bool:
	# Run after the entire tick loop, including synchronous meal observers.
	# Validate the live rows before writing: if an observer replaced a row
	# or produced noncanonical IDs, retain the original ordered value erase.
	var remove_by_id={}
	for customer in departing:
		var id:Variant=customer.get("id")
		if not id is int or remove_by_id.has(id):return false
		remove_by_id[id]=customer
	var seen={}
	for customer in customers:
		var id:Variant=customer.get("id")
		if not id is int or seen.has(id):return false
		seen[id]=true
		if remove_by_id.has(id) and not is_same(remove_by_id[id],customer):return false
	var write:=0
	for read in range(customers.size()):
		var customer:=customers[read]
		if remove_by_id.has(customer.id):continue
		if write!=read:customers[write]=customer
		write+=1
	customers.resize(write)
	return true


func _spawn_customer() -> void:
	if not parking_owned:
		_spawn_walkers(2)
	else:
		if not operating_open or count_service_kind("stove")==0 or count_service_kind("beverage")==0 or count_kind("sink")==0:return
		for attempt in range(2):
			if _next_customer_id%2==0 and Parking.reserve(self):continue
			_spawn_walkers(1)
	# A real arrival consumes the first-guest shortcut even if it passes by.
	if _next_customer_id>1:
		first_guest_pending=false;first_guest_start=Vector2.INF

static func is_table_cleanup_debt(guest:Dictionary)->bool:
	return not bool(guest.get("withdrawn",false)) and not bool(guest.get("seated",false)) and str(guest.phase) in ["dirty","cleaning"]

# Presentation threshold in seated simulation seconds; independent of food patience.
const DIRTY_TABLE_DISSATISFIED_SECONDS := 12.0

func dirty_table_cue(guest:Dictionary,rows:Variant=null)->String:
	if not waiting_for_table_cleanup(guest,rows):return ""
	return "dirty_table_wait" if float(guest.get("dirty_table_wait_elapsed",0.0))>=DIRTY_TABLE_DISSATISFIED_SECONDS else "dirty_table"

func waiting_for_table_cleanup(guest:Dictionary,rows:Variant=null)->bool:
	if guest.is_empty() or str(guest.phase)!="ordering" or not bool(guest.get("seated",false)):return false
	for prior in (customers if rows==null else rows):
		if int(prior.table_id)==int(guest.table_id) and int(prior.chair_id)==int(guest.chair_id) and is_table_cleanup_debt(prior):return true
	return false

func _spawn_walkers(limit:int) -> void:
	if not operating_open:return
	if count_service_kind("stove") == 0 or count_service_kind("beverage") == 0 or count_kind("sink") == 0:
		return
	# A nearby walker or an inbound driver may reach the storefront first.
	# Keep the seat available until someone can take it in person.
	if Parking.pending_count(self)>0 or OutsideQueue.approaching_before_new_walk(self):
		OutsideQueue.schedule_approach(self)
		return
	var used_tables: Dictionary = {}
	var used_chairs: Dictionary = {}
	var arriving := 0
	for customer in customers:
		if bool(customer.get("withdrawn",false)) or is_table_cleanup_debt(customer):continue
		used_tables[int(customer.table_id)] = true
		used_chairs[int(customer.chair_id)] = true
		if customer.phase == "arriving":
			arriving += 1
	var added := 0
	var arrival_index:Dictionary={}
	for pair in _admission_seating_pairs():
		if added >= limit or arriving >= MAX_ARRIVING:
			break
		if used_tables.has(int(pair.table_id)) or used_chairs.has(int(pair.chair_id)):
			continue
		var start := _arrival_start_position()
		var nearby=first_guest_pending and _next_customer_id==1 and first_guest_start.is_finite() and absf(first_guest_start.x-ARRIVAL_LANE_X)<.0001 and first_guest_start.y>=10.8 and first_guest_start.y<=26.0
		if nearby:start=first_guest_start
		var access := _arrival_access(int(pair.chair_id),start,int(pair.table_id),arrival_index)
		if access.is_empty():
			continue
		var approach: Vector2i = access.approach
		var route: Array[Vector2] = access.route
		var customer: Dictionary = {
			"id": _next_customer_id, "table_id": pair.table_id, "chair_id": pair.chair_id,
			"mobility":{}, "phase": "arriving", "elapsed": 0.0, "duration": _route_length(start, route) / WALK_SPEED,
			"x": start.x, "z": start.y, "paid": false, "seated": false, "admitted": false, "withdrawn": false, "exit_completed": false,"meal_abandoned":false,
			"street_route_format":STREET_ROUTE_FORMAT,"street_origin_z":start.y,
			"route": route, "route_index": 0, "heading": Vector2.DOWN if start.y<0.0 else Vector2.UP,
			"service_cell": approach, "waiting": true, "exterior_exit": false,
			"entry_cell": access.entry_cell, "entry_direction": access.entry_direction,
			"entry_outside": access.entry_outside, "departure_blocked": false,
			"dismounting": false, "egress_cell": Vector2i(-100,-100), "dismount_progress": 0.0,
		}
		if nearby:
			# Already-supported bounded short route; no invented endpoint history.
			customer.erase("street_route_format");customer.erase("street_origin_z")
		Checkout.init_guest(self,customer)
		customers.append(customer)
		if not review_policy.is_empty():Progression.admit(self,customer)
		# A visit owns its tableware/service side until cleanup ends. Blocking
		# that side later pauses work; it must not slide a delivered cup across.
		customer["table_service_direction"] = _table_service_direction_in(get_item(int(pair.table_id)), items)
		used_tables[int(pair.table_id)] = true
		used_chairs[int(pair.chair_id)] = true
		_next_customer_id += 1
		added += 1
		arriving += 1
	if added==0:OutsideQueue.schedule_approach(self)

func admit_from_sidewalk(id:int,position:Vector2,origin_z:float,heading:Vector2)->bool:
	_blocked_visitor_id = -1
	if not operating_open or customers.filter(func(g):return g.phase=="arriving").size()>=MAX_ARRIVING:return false
	var used_tables={};var used_chairs={}
	for guest in customers:
		if bool(guest.get("withdrawn",false)) or is_table_cleanup_debt(guest):continue
		used_tables[int(guest.table_id)]=true;used_chairs[int(guest.chair_id)]=true
	var free_pair:=false
	var arrival_index:Dictionary={}
	for pair in _admission_seating_pairs():
		if used_tables.has(int(pair.table_id)) or used_chairs.has(int(pair.chair_id)):continue
		free_pair=true
		var access=_arrival_access(int(pair.chair_id),Vector2(ARRIVAL_LANE_X,position.y),int(pair.table_id),arrival_index)
		if access.is_empty():continue
		var route:Array[Vector2]=[]
		route.append_array(access.route)
		# Follow the current sidewalk lane until turning toward the entrance.
		route[0]=Vector2(position.x,route[0].y)
		var previous=position;var safe=true
		for point in route:
			if segment_blocked(previous,point):safe=false;break
			previous=point
		if not safe:continue
		var guest={"id":id,"table_id":pair.table_id,"chair_id":pair.chair_id,"mobility":{},"phase":"arriving","elapsed":0.0,"duration":_route_length(position,route)/WALK_SPEED,"x":position.x,"z":position.y,"paid":false,"seated":false,"admitted":false,"withdrawn":false,"exit_completed":false,"meal_abandoned":false,"street_route_format":STREET_ROUTE_FORMAT,"street_origin_z":origin_z,"route":route,"route_index":0,"heading":heading,"service_cell":access.approach,"waiting":false,"exterior_exit":false,"entry_cell":access.entry_cell,"entry_direction":access.entry_direction,"entry_outside":access.entry_outside,"departure_blocked":false,"dismounting":false,"egress_cell":Vector2i(-100,-100),"dismount_progress":0.0}
		Checkout.init_guest(self,guest)
		guest["table_service_direction"]=_table_service_direction_in(get_item(int(pair.table_id)),items)
		customers.append(guest)
		if not review_policy.is_empty():Progression.admit(self,guest)
		Parking.admitted(self,guest)
		return true
	if free_pair and outside_queue.any(func(visitor):return int(visitor.id)==id and visitor.phase==OutsideQueue.APPROACH):
		_blocked_visitor_id=id
		_blocked_passage_layout=navigation_signature()
	return false

func blocked_queue_head():
	if not operating_open or _blocked_visitor_id<0 or _blocked_passage_layout!=navigation_signature():return null
	for visitor in outside_queue:
		if int(visitor.id)==_blocked_visitor_id and visitor.phase==OutsideQueue.PASSING and int(visitor.route_index)==1:
			if absf(float(visitor.z)-OutsideQueue.STOREFRONT_Z)<=EXIT_LANE_OFFSET:return visitor
	return null

func table_service_direction(table_id: int) -> Vector2i:
	## Match the actual diner's side while keeping tableware stable when a live
	## actor temporarily occupies or reserves the chosen interaction cell.
	var table := get_item(table_id)
	if table.is_empty() or str(table.kind) != "table":
		return Vector2i.LEFT
	return _table_service_direction_in(table, items)


func order_assignment_layout()->Dictionary:
	var context:=_wall_warning_layout()
	if context.duplicate_ids:return {}
	var active={}
	for guest in customers:
		var id=int(guest.get("id",-1))
		if id<1 or active.has(id):return {}
		active[id]=guest
	context["active"]=active
	return context

func table_service_cells(table:Dictionary,layout:Array[Dictionary]=items,query:Dictionary={})->Array:
	# Presentation offsets remain stable; routing independently chooses the
	# closest reachable unoccupied face, never the customer's seated side.
	var result=[]
	var center=Vector2i(int(table.x),int(table.z))
	var guest_side=_table_guest_side_for_query(table,center,layout,query)
	if active_routes!=null and is_same(layout,items) and active_routes.faces.has(table.id):
		# Only the usable sides are static. The occupied side is live.
		for side in active_routes.faces[table.id]:
			if side!=center+guest_side:result.append(side)
		return result
	for direction in [Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN]:
		if direction==guest_side:continue
		var cell=center+direction
		if _table_side_open_for_query(cell,layout,query) and not edge_blocked(center,cell):result.append(cell)
	return result

func _table_guest_side_for_query(table:Dictionary,center:Vector2i,layout:Array[Dictionary],query:Dictionary)->Vector2i:
	return _table_guest_direction_in(table,layout) if query.is_empty() else _wall_warning_guest_direction(table,center,query,layout)

func ordinary_table_service_face(table:Dictionary,cell:Vector2i,query:Dictionary)->bool:
	var center=Vector2i(int(table.x),int(table.z))
	var offset=cell-center
	return absi(offset.x)+absi(offset.y)==1 and offset!=_table_guest_side_for_query(table,center,items,query) and _table_side_open_for_query(cell,items,query) and not edge_blocked(center,cell)

func _table_side_open_for_query(cell:Vector2i,layout:Array[Dictionary],query:Dictionary)->bool:
	if query.is_empty():return _table_side_open_in(cell,layout)
	return cell.x>=1 and is_floor_owned(cell) and not query.cells.has(cell)

func order_rear_cell(table:Dictionary,guest:Dictionary,query:Dictionary={})->Vector2i:
	# Conversation may reach the seated diner from one cell behind their actual
	# chair. This does not add a physical serving/wiping face or a walking edge.
	var invalid=Vector2i(-1,-1)
	if table.is_empty() or str(table.get("kind",""))!="table" or int(guest.get("table_id",-1))!=int(table.id):return invalid
	if query.is_empty():
		if not customers.any(func(active):return is_same(active,guest)):return invalid
	elif not is_same(query.active.get(int(guest.get("id",-1))),guest):return invalid
	if str(guest.get("phase",""))!="ordering" or not bool(guest.get("seated",false)) or bool(guest.get("withdrawn",false)) or bool(guest.get("meal_abandoned",false)) or not guest.get("mobility",{}).is_empty():return invalid
	var chair_id=int(guest.get("chair_id",-1))
	var chair:Dictionary=get_item(chair_id) if query.is_empty() else query.records.get(chair_id,{})
	if chair.is_empty() or str(chair.kind) not in ["chair","bench"]:return invalid
	var center=Vector2i(int(table.x),int(table.z))
	var seat=Vector2i(int(chair.x),int(chair.z))
	var offset=seat-center
	if absi(offset.x)+absi(offset.y)!=1:return invalid
	var rear=seat+offset
	if active_routes==null:navigation_cells() # Refresh edge index after direct layout edits.
	if not _table_side_open_for_query(rear,items,query) or edge_blocked(center,seat) or edge_blocked(seat,rear):return invalid
	return rear

func _table_guest_direction_in(table: Dictionary, layout: Array[Dictionary]) -> Vector2i:
	var table_cell=Vector2i(int(table.x),int(table.z))
	for guest in customers:
		if int(guest.table_id)!=int(table.id):continue
		for chair in layout:
			if int(chair.id)==int(guest.chair_id):
				var delta=Vector2i(int(chair.x),int(chair.z))-table_cell
				if absi(delta.x)+absi(delta.y)==1:return delta
	var group=dining_set_for(int(table.id))
	if not group.is_empty():
		for linked in layout:
			if int(linked.id)==int(group.seat_id):
				var delta=Vector2i(int(linked.x),int(linked.z))-table_cell
				if absi(delta.x)+absi(delta.y)==1:return delta
	for chair in layout:
		if str(chair.kind) not in ["chair","bench"]:continue
		var delta=Vector2i(int(chair.x),int(chair.z))-table_cell
		if absi(delta.x)+absi(delta.y)==1:return delta
	return Vector2i.DOWN


func _table_service_direction_in(table: Dictionary, layout: Array[Dictionary]) -> Vector2i:
	for guest in customers:
		if int(guest.table_id) == int(table.id) and guest.has("table_service_direction"):
			return guest.table_service_direction
	var toward := _table_guest_direction_in(table, layout)
	var preferred := Vector2i(-toward.y, toward.x)
	var center := Vector2i(int(table.x), int(table.z))
	if _table_side_open_in(center + preferred, layout) and not edge_blocked(center,center+preferred):
		return preferred
	if _table_side_open_in(center - preferred, layout) and not edge_blocked(center,center-preferred):
		return -preferred
	return preferred


func _table_side_open_in(cell: Vector2i, layout: Array[Dictionary]) -> bool:
	# Match the runtime's reserved street-side staff lane (x=0).
	if cell.x < 1 or not is_floor_owned(cell):
		return false
	for item in layout:
		if furniture_bounds(item).has_point(cell):
			return false
	return true


func workface_cell(item: Dictionary) -> Vector2i:
	var direction: Vector2i=[Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT][posmod(int(item.get("rot",0)),4)]
	return Vector2i(int(item.x),int(item.z))+direction

func bin_service_cells(item: Dictionary, layout=null, query:Dictionary={}) -> Array[Vector2i]:
	# Open-top bins have no working front. Use the same four cardinal floor
	# cells at every rotation; walls, solid furniture and ownership still apply.
	var result: Array[Vector2i]=[]
	if str(item.get("kind",""))!="bin":return result
	if active_routes!=null and layout==null and active_routes.faces.has(item.id):return active_routes.faces[item.id].duplicate()
	var proposed: Array[Dictionary]=items if layout==null else layout
	var base=Vector2i(int(item.x),int(item.z))
	if not is_floor_owned(base):return result
	for direction in [Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT]:
		var cell:Vector2i=base+direction
		if _table_side_open_for_query(cell,proposed,query) and not edge_blocked(base,cell):result.append(cell)
	return result

func stove_pickup_cells(item:Dictionary,occupied:Variant=null)->Array[Vector2i]:
	if service_kind(item.get("kind",""))!="stove":return []
	if active_routes!=null and active_routes.stove_pickup_faces.has(item.id):
		return active_routes.stove_pickup_faces[item.id].duplicate()
	if occupied==null:occupied=navigation_cells()
	return _stove_pickup_candidates(item,occupied)

func _stove_pickup_candidates(item:Dictionary,occupied:Dictionary)->Array[Vector2i]:
	# Pickup stays clear of every reserved workstation.
	var result:Array[Vector2i]=[]
	var center=Vector2i(int(item.x),int(item.z))
	if not is_floor_owned(center):return result
	for direction in [Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT]:
		var cell:Vector2i=center+direction
		if _station_tiles.has(cell) or not staff_floor_owned(cell) or occupied.get(cell,false):continue
		if not edge_blocked(center,cell):result.append(cell)
	return result

func placement_warning(kind: String, x: int, z: int, ignore_id: int = -1, rot: int = 0) -> String:
	if is_dining_product(kind) or not dining_set_for(ignore_id).is_empty():
		var candidate=DiningSets.candidate(self,x,z,rot,ignore_id)
		var query:=_wall_warning_layout(candidate.layout,true)
		for item in candidate.layout:
			if service_kind(item.kind) in ["stove","beverage","sink","table","bin","register"]:
				var warning=_operational_warning(item,candidate.layout,query)
				if warning!="":return warning
		return ""
	var proposed: Array[Dictionary]=[]
	for item in items:
		if int(item.id)!=ignore_id: proposed.append(item)
	proposed.append({"id":ignore_id,"kind":kind,"x":x,"z":z,"rot":posmod(rot,4)})
	# The preview receipt caches physical fit, not these live service warnings.
	# Keep independent, invocation-local lookups for the proposed and live rows.
	var query:=_wall_warning_layout(proposed,true)
	var original:Dictionary={}
	var original_ready:=false
	for item in proposed:
		if not service_kind(item.kind) in ["stove","beverage","sink","table","bin","register"]: continue
		var warning=_operational_warning(item,proposed,query)
		if warning=="": continue
		if int(item.id)==ignore_id:return warning
		if not original_ready:
			original=_wall_warning_layout(items,true)
			original_ready=true
		var previous:Dictionary=get_item(int(item.id)) if original.is_empty() else original.records.get(int(item.id),{})
		if previous.is_empty() or _operational_warning(previous,items,original)=="":return warning
	return ""

func _operational_warning(item: Dictionary, layout: Array[Dictionary], query:Dictionary={}) -> String:
	if str(item.kind) == "table":
		return "" if not table_service_cells(item,layout,query).is_empty() else "Table service sides blocked: clear a side beside the diner in Decorate"
	if str(item.kind)=="bin":
		var reachable:Dictionary
		if query.is_empty():
			reachable=_sale_reachable_in(layout)
		else:
			if not query.has("bin_reachable"):query.bin_reachable=_sale_reachable_in(layout,query)
			reachable=query.bin_reachable
		return "" if _sale_station_usable_in(item,layout,reachable,query) else "Bin sides blocked: clear any adjacent side in Decorate"
	if not _workface_open_in(item,layout,query): return "%s front blocked: staff will wait until you make space in Decorate"%str(item.kind).capitalize()
	if str(item.kind) in ["register"]:
		var reverse=item.duplicate();reverse.rot=posmod(int(item.get("rot",0))+2,4)
		if not _workface_open_in(reverse,layout,query): return "Checkout back blocked: cashier needs a clear work tile"
	return ""

func _workface_open_in(item: Dictionary, layout: Array[Dictionary], query:Dictionary={}) -> bool:
	var cell=workface_cell(item)
	if edge_blocked(Vector2i(int(item.x),int(item.z)),cell):return false
	if cell.x==0 and service_kind(item.kind)=="stove":
		return is_floor_owned(cell) and not (solid_cells(layout) if query.is_empty() else query.cells).has(cell)
	return _table_side_open_for_query(cell,layout,query)

func cell_center(cell: Vector2i) -> Vector2:
	return Vector2(cell.x + 0.5, cell.y + 0.5)


func _arrival_start_position() -> Vector2:
	# The original world's two pavement ends, independent of camera and land
	# growth. The visit follows its real full route at the normal walking speed.
	var z=float(StreetExtent.PAVEMENT_Z_MIN if _next_customer_id%2==0 else StreetExtent.PAVEMENT_Z_MAX)
	return Vector2(ARRIVAL_LANE_X, z)


func path_tree_from(start:Vector2i)->Dictionary:
	return walk_table("service").parents(start)

func path_between(start:Vector2i,finish:Vector2i)->Array[Vector2i]:
	return walk_table("service").route(start,finish)

func service_cell_for(id: int, from: Vector2i = ENTRANCE) -> Vector2i:
	var item := get_item(id)
	var result := Vector2i(-1, -1)
	var best_length := 1000000
	if item.is_empty():
		return result
	for direction in DIRECTIONS:
		var candidate: Vector2i = Vector2i(int(item.x), int(item.z)) + direction
		if not station_permits(candidate) or edge_blocked(Vector2i(int(item.x),int(item.z)),candidate):continue
		var path := path_between(from, candidate)
		if not path.is_empty() and RouteTable.cost(from,path) < best_length:
			best_length = RouteTable.cost(from,path)
			result = candidate
	return result


func _walkable(cell: Vector2i) -> bool:
	if not is_floor_owned(cell):
		return false
	var item := item_at(cell.x, cell.y)
	return item.is_empty()


func _route_length(start: Vector2, route: Array[Vector2]) -> float:
	var length := 0.0
	var point := start
	for next in route:
		length += point.distance_to(next)
		point = next
	return length


func _checkout_may_walk(guest:Dictionary) -> bool:
	return not bool(guest.get("departure_blocked",false))

func _choose_walker() -> void:
	# Keep the v13 field for save compatibility, but all guests walk together.
	_walking_customer_id = -1

static func angry_departure(customer: Dictionary) -> bool:
	return (customer.get("phase", "") == "leaving" and customer.get("meal_abandoned", false)
		and not customer.get("paid", false) and not customer.get("withdrawn", false)
		and not customer.get("seated", false) and not customer.get("dismounting", false)
		and not customer.get("departure_blocked", false) and not customer.get("waiting", false)
		and not customer.get("exterior_exit", false))


static func _exit_pace(customer: Dictionary, position: Vector2) -> float:
	if not angry_departure(customer):
		return 1.0
	# Stay brisk through the doorway. Ease back to pavement speed over the
	# existing short exterior connector, before ownership passes to the street.
	var outward := Vector2(customer.get("entry_direction", Vector2i.LEFT))
	var center := Vector2(customer.get("entry_cell", ENTRANCE)) + Vector2(0.5, 0.5)
	var beyond := (position - center).dot(outward) - 0.5
	return lerpf(ANGRY_EXIT_MULTIPLIER, 1.0, smoothstep(0.0, EXIT_LANE_OFFSET, beyond))


func _advance_walk(customer: Dictionary, delta: float) -> void:
	if bool(customer.get("departure_blocked", false)):
		if str(customer.get("settlement_mode","legacy"))=="register" and customer.paid:Checkout.depart(self,customer)
		else:_begin_departure(customer)
		if bool(customer.get("departure_blocked", false)):
			customer.waiting = true
			return
	if bool(customer.get("dismounting",false)) and _egress_occupied(int(customer.id),customer.egress_cell):
		customer.waiting=true
		return
	var position := Vector2(float(customer.x), float(customer.z))
	navigation_cells()
	var first_segment_clear := false
	if int(customer.route_index)<customer.route.size():
		first_segment_clear = not _guest_leg_blocked(position,customer.route[int(customer.route_index)])
		if not first_segment_clear and not reroute_guest(customer):customer.waiting=true;return
	var budget := WALK_SPEED * delta
	var route: Array = customer.route
	while budget > 0.000001 and int(customer.route_index) < route.size():
		var destination: Vector2 = route[int(customer.route_index)]
		if not first_segment_clear and _guest_leg_blocked(position,destination):
			if not reroute_guest(customer):customer.waiting=true;break
			route=customer.route;continue
		first_segment_clear = false
		var difference := destination - position
		var distance := difference.length()
		if distance <= 0.000001:
			customer.route_index = int(customer.route_index) + 1
			continue
		customer.heading = difference / distance
		# Budget uses nominal route distance. After rising or turning mid-tick,
		# only the unspent time gets the new pace; feet follow displacement.
		var pace := _exit_pace(customer, position) if customer.get("meal_abandoned", false) else 1.0
		# A side step onto or off the chair includes a weight transfer.
		# Split at its boundary so a long tick spends only the time due here.
		var segment_limit := distance
		if customer.get("dismounting",false):
			var remaining := .50 - float(customer.dismount_progress)
			if remaining > .00001:
				pace = .30
				segment_limit = minf(distance,remaining)
			else:pace=.64
		elif customer.phase=="arriving" and customer.route_index==route.size()-1:
			if distance>.53001:segment_limit=distance-.53
			else:pace=.32
		var step := minf(segment_limit, budget * pace)
		if position.x<0. and not parking_visits.is_empty():
			step=Parking.curb_step(position,customer.heading,step,parking_visits,WALK_SPEED*pace)
			if step<=.000001:
				customer.waiting=true
				break
		var proposed: Vector2 = position + customer.heading * step
		if segment_blocked(position,proposed) or _guest_body_blocks(int(customer.id), proposed):
			customer.waiting = true
			break
		position = proposed
		if bool(customer.get("dismounting",false)):
			customer.dismount_progress=clampf(1.0-position.distance_to(cell_center(customer.egress_cell)),0.0,1.0)
			if position.distance_to(cell_center(customer.egress_cell))<.00001:
				customer.dismounting=false;customer.seated=false;customer.dismount_progress=1.0
		budget -= step / pace
		customer.elapsed = float(customer.elapsed) + step / WALK_SPEED
		if step + 0.000001 >= distance:
			position = destination
			customer.route_index = int(customer.route_index) + 1
		if customer.phase == "leaving" and _clear_of_entry(customer, position):
			customer.exterior_exit = true
	customer.x = position.x
	customer.z = position.y
	if not bool(customer.get("withdrawn",false)) and is_floor_owned(Vector2i(floori(position.x),floori(position.y))):customer["admitted"]=true
	if int(customer.route_index) < route.size():
		return
	if bool(customer.get("withdrawn",false)):
		Parking.start_return(self,int(customer.id),position)
		customer["exit_completed"]=true
		customer.waiting=false
		return
	if customer.phase=="checkout_walk":
		Checkout.arrived(self,customer);return
	if customer.phase == "arriving":
		customer.phase = "ordering"
		customer.seated = true
	else:
		Parking.start_return(self,int(customer.id),position)
		customer.phase = "dirty"
		customer.seated = false
	customer.elapsed = 0.0
	customer.duration = PHASE_SECONDS[customer.phase]
	customer.waiting = false


func _clear_of_entry(customer: Dictionary, position: Vector2) -> bool:
	var direction: Vector2i = customer.get("entry_direction", Vector2i.LEFT)
	var entry: Vector2i = customer.get("entry_cell", ENTRANCE)
	var clearance := EXIT_LANE_OFFSET - 0.001
	if direction == Vector2i.LEFT:
		return position.x <= float(entry.x) - clearance
	if direction == Vector2i.RIGHT:
		return position.x >= float(entry.x + 1) + clearance
	if direction == Vector2i.DOWN:
		return position.y >= float(entry.y + 1) + clearance
	return false


func _guest_body_blocks(_customer_id: int, _proposed: Vector2) -> bool:
	# Seats and checkout destinations are reserved independently of bodies.
	return false

func abandon_meal(customer:Dictionary) -> void:
	if bool(customer.get("meal_abandoned",false)):return
	customer["meal_abandoned"]=true
	customer.checkout_ticket=0;customer.checkout_register_id=-1;customer.checkout_token=-1
	customer.checkout_cell=Vector2i(-100,-100);customer.checkout_reason="";customer.checkout_stall=0.0
	# A moved chair may still be receiving its diner. Finish that real route;
	# the model's next movement step starts a normal dismount when it arrives.
	if not FurnitureMotion.active(customer):_begin_departure(customer)

func _begin_departure(customer: Dictionary) -> void:
	var access := guest_access_for(int(customer.chair_id),false,Vector2.ZERO,departure_target_z(customer),int(customer.table_id),int(customer.id))
	customer.phase = "leaving"
	customer.elapsed = 0.0
	customer.route_index = 0
	customer.seated = true
	customer.dismounting = true
	customer.dismount_progress = 0.0
	customer.egress_cell = Vector2i(-100,-100)
	customer.exterior_exit = false
	customer.waiting = true
	customer.departure_blocked = access.is_empty()
	if access.is_empty():
		# An obstructed externally edited layout may strand a diner. Keep its
		# reservation and position; retry safely instead of teleporting outdoors.
		customer.route = []
		customer.duration = 0.0
		return
	customer.duration = float(access.length) / WALK_SPEED
	customer.egress_cell = access.approach
	customer.route = access.route
	customer.service_cell = access.approach
	customer.entry_cell = access.entry_cell
	customer.entry_direction = access.entry_direction
	customer.entry_outside = access.entry_outside


# Rank only admission. Keep the underlying pair order for layout and storage,
# and let the existing route and claim checks fall through to a dirty pair.
func _admission_seating_pairs() -> Array[Dictionary]:
	var pairs := _seating_pairs()
	var debt_chairs := {}
	for visit in customers:
		if is_table_cleanup_debt(visit):
			debt_chairs[Vector2i(int(visit.table_id), int(visit.chair_id))] = true
	if debt_chairs.is_empty():return pairs
	var clean: Array[Dictionary] = []
	var dirty: Array[Dictionary] = []
	for pair in pairs:
		if debt_chairs.has(Vector2i(int(pair.table_id), int(pair.chair_id))):
			dirty.append(pair)
		else:
			clean.append(pair)
	clean.append_array(dirty)
	return clean


func _seating_pairs() -> Array[Dictionary]:
	var pairs: Array[Dictionary] = []
	var by_id={}
	for item in items:
		if not by_id.has(int(item.id)):by_id[int(item.id)]=item
	for group in dining_sets:
		var table:Dictionary=by_id.get(int(group.table_id),{});var chair:Dictionary=by_id.get(int(group.seat_id),{})
		if table.is_empty() or chair.is_empty():continue
		if not edge_blocked(Vector2i(int(table.x),int(table.z)),Vector2i(int(chair.x),int(chair.z))):pairs.append({"table_id":table.id,"chair_id":chair.id})
	return pairs


static func stove_speed_multiplier(_item: Dictionary) -> float:
	# Legacy levels never affect cooking. Equipment identity remains independent.
	return 1.0

static func cooking_seconds(speed_multiplier: float = 1.0) -> float:
	# Recipe duration never scales global time.
	return BASE_COOK_SECONDS / maxf(speed_multiplier, 0.01)


func _best_stove_speed() -> float:
	var speed := 1.0
	for item in items:
		if service_kind(item.kind) == "stove":
			speed = maxf(speed, stove_speed_multiplier(item))
	return speed


func _item_in_use(id: int) -> bool:
	if Checkout.busy(self,id):return true
	for customer in customers:
		if int(customer.table_id) == id or int(customer.chair_id) == id:
			return true
	return false


func stats_text() -> String:
	return "%d meals served  ·  %d guests  ·  %d/%d cooks\n%s coins earned  ·  %d dishes washed\n%s" % [served, customers.size(), cooks, MAX_COOKS, Money.amount(total_earned), total_cleaned, readiness_text()]


func _layout_has_access(layout: Array[Dictionary], layout_depth: int = MAX_DEPTH, layout_parcels: Variant = null) -> bool:
	var ownership: Array = owned_parcels if layout_parcels == null else layout_parcels
	var blocked=solid_cells(layout)
	if blocked.has(ENTRANCE) or blocked.has(ENTRY_LANDING):
		return false
	var reachable: Dictionary = {ENTRANCE: true}
	var queue: Array[Vector2i] = [ENTRANCE]
	var index := 0
	while index < queue.size():
		var current := queue[index]
		index += 1
		for offset in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var neighbor: Vector2i = current + offset
			if not _floor_owned_in(neighbor, ownership, layout_depth):
				continue
			if blocked.has(neighbor) or reachable.has(neighbor):
				continue
			reachable[neighbor] = true
			queue.append(neighbor)
	for item in layout:
		var role := service_kind(item.kind)
		if role not in SERVICE_KINDS or role=="stove":
			continue
		var accessible := false
		for offset in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			if reachable.has(Vector2i(int(item.x), int(item.z)) + offset):
				accessible = true
				break
		if not accessible:
			return false
	return true


func _items_without_stove_levels() -> Array[Dictionary]:
	# Copy only obsolete stove records; never mutate live items during persistence.
	var normalized: Array[Dictionary] = []
	normalized.assign(items)
	for index in normalized.size():
		var item: Dictionary = normalized[index]
		if str(item.get("kind", "")) == "stove" and item.has("level"):
			item = item.duplicate(true)
			item.erase("level")
			normalized[index] = item
	return normalized


func _saved_statistics_error(data: Dictionary) -> String:
	for field in ["coins", "served", "total_earned", "total_cleaned"]:
		if not _valid_int(data.get(field), 0, 1000000000):
			return "Invalid save statistic: %s" % field
	return ""

func _saved_payroll_error(data: Dictionary) -> String:
	var money_codec=RuntimeCodec.new()
	if not money_codec._number(data.get("payroll_elapsed"),0,59.9999999) or not money_codec._number(data.get("payroll_accrued"),0,1000) or not _valid_int(data.get("wages_due"),0,1000000000) or not _valid_int(data.get("total_wages_paid"),0,1000000000):return "Invalid saved payroll"
	return ""

func save(path: String = SaveContract.PRIMARY_FILE) -> bool:
	if not review_policy.is_empty() and path==SaveContract.PRIMARY_FILE:
		return _fail("Save economy reviews in a disposable slot")
	if decoration_session_active:
		var baseline=get_script().new()
		baseline.catalog=catalog
		if not review_policy.is_empty():baseline.review_policy=review_policy
		_restore_decoration_baseline(baseline)
		var saved:bool=baseline.save(path)
		if not saved:last_error=baseline.last_error
		return saved
	var data=save_data()
	if data.is_empty():return false
	var serialized=JSON.stringify(data, "\t", true, true)
	if serialized.to_utf8_buffer().size()>1048576:return _fail("Save exceeds the existing safe file limit; previous save left unchanged")
	var backup_error=BuildingCodec.preserve_original(_legacy_building_original,path)
	if backup_error!="":return _fail(backup_error)
	var temp_path := path + ".tmp"
	var file := FileAccess.open(temp_path, FileAccess.WRITE)
	if file == null:
		return _fail("Could not write the reconstructed save")
	file.store_string(serialized)
	file.flush()
	var write_error := file.get_error()
	file.close()
	if write_error != OK:
		return _fail("Save write failed; previous save left unchanged")
	var result := DirAccess.rename_absolute(temp_path, path)
	if result != OK:
		return _fail("Could not finalize the reconstructed save")
	last_error = ""
	last_event = "Reconstructed cafe saved"
	return true


func _save_data_error(message:String)->Dictionary:
	_fail(message);return {}

func save_data()->Dictionary:
	# Pure preflight for Apply. The ordinary writer still owns file replacement.
	if first_guest_pending and (_next_customer_id!=1 or not customers.is_empty() or not outside_queue.is_empty() or served!=0 or total_earned!=0):return _save_data_error("First-visit eligibility disagrees with progress")
	var codec=RuntimeCodec.new(workstation_roles())
	var held_format=service_snapshot.has("layout_hold")
	var has_storage=storage_used or not storage.items.is_empty() or items.any(func(item):return item.has("paid_cost"))
	var source_version=SaveContract.STORAGE_VERSION if has_storage else (SaveContract.LAYOUT_HOLD_VERSION if held_format else SAVE_VERSION)
	var stock_check=Storage.validate(self,storage,items,_next_item_id)
	if not stock_check.ok:return _save_data_error(stock_check.error)
	# Catalog metadata may have changed since placement. Refuse to replace
	# a readable profile if the new dimensions would fail on the next load.
	if catalog.any(func(entry):return entry.has("footprint")):
		var occupied={}
		for item in items:
			var bounds=furniture_bounds(item)
			if _split_by_wall(bounds,built_walls):return _save_data_error("Wall splits a furnishing")
			for cell in _bounds_cells(bounds):
				if not is_floor_owned(cell) or occupied.has(cell):return _save_data_error("Invalid furniture footprint in layout")
				occupied[cell]=true
	var stock_service_error=Storage.held_error(stock_check.storage,service_snapshot)
	if stock_service_error!="":return _save_data_error(stock_service_error)
	var runtime=codec.encode({"customers":customers,"service":service_snapshot,"next_customer_id":_next_customer_id,"arrival_elapsed":_arrival_elapsed,"walking_customer_id":_walking_customer_id,"next_checkout_ticket":next_checkout_ticket,"checkout_format":SaveContract.CHECKOUT_FORMAT,"layout_motion_format":SaveContract.LAYOUT_MOTION_FORMAT})
	if held_format:runtime["layout_hold_format"]=LayoutHold.FORMAT
	var checked=codec.validate(runtime,items,cooks,PHASES,source_version,staff_roster(),duty_counts)
	if not checked.ok:return _save_data_error("Could not save inconsistent active service: "+str(checked.error))
	var active_guests=LayoutHold.active_guests(checked.state.customers,checked.state.service)
	var active_service={"staff":LayoutHold.active_staff(checked.state.service)}
	if held_format:
		for host in checked.state.service.layout_hold.hosts:
			if int(host.id)>=_next_item_id:return _save_data_error("Held host exceeds furniture identity sequence")
	var checkout_error=Checkout.state_error(included_checkout_pending,cashiers,items,customers,duty_targets,duty_counts,register_unplaced,operating_open,held_format)
	if checkout_error!="":return _save_data_error(checkout_error)
	# These validators read one layout during this preflight. Codec-normalized
	# openings may differ, in which case they get a separate result.
	var reachability:Dictionary={}
	var draft_reach := func()->Dictionary:
		if not reachability.has("draft"):
			reachability.draft=_wall_reachable(built_walls,items,owned_parcels)
		return reachability.draft
	checkout_error=Checkout.layout_error(self,items,built_walls,owned_parcels,active_guests,null,draft_reach)
	if checkout_error!="":return _save_data_error(checkout_error)
	## Only our explicit reconstructed schema is written; no legacy paths probed.
	var group_check=DiningSets.validate(dining_sets,items,active_guests,review_policy.get("dining_receipts",{}))
	if not group_check.ok:return _save_data_error(str(group_check.error))
	var reserved_error:=_reserved_chair_egress_error(built_walls,items,active_guests,draft_reach.call())
	if reserved_error!="":return _save_data_error("Could not save inconsistent active service: "+reserved_error)
	var queue_check=OutsideQueue.validate(codec.encode({"format":OutsideQueue.FORMAT,"visitors":outside_queue}),customers,_next_customer_id)
	if not queue_check.ok:return _save_data_error(str(queue_check.error))
	var outside=codec.encode(OutsideQueue.save_data(queue_check.visitors))
	var parking=codec.encode({"format":Parking.FORMAT,"owned":parking_owned,"paid_cost":parking_paid_cost,"visits":parking_visits})
	var parking_check=Parking.validate(parking,customers,outside_queue,_next_customer_id,operating_open)
	if not parking_check.ok:return _save_data_error(str(parking_check.error))
	var motion_error=_layout_motion_geometry_error(active_guests,items,built_walls,owned_parcels,wall_attachments)
	if motion_error!="":return _save_data_error("Could not save layout motion: "+motion_error)
	checkout_error=Checkout.staff_floor_error(self,active_service,owned_parcels,items)
	if checkout_error!="":return _save_data_error(checkout_error)
	var data: Dictionary = {
		"schema": SAVE_SCHEMA, "version": source_version, "new_reconstruction": true,"checkout_format":SaveContract.CHECKOUT_FORMAT,"layout_motion_format":SaveContract.LAYOUT_MOTION_FORMAT,
		"cashiers":cashiers,"included_checkout_pending":included_checkout_pending,"register_unplaced":register_unplaced,
		"coins": coins, "expanded": expanded, "owned_parcels": owned_parcels, "cooks": cooks, "served": served,
		"total_earned": total_earned, "total_cleaned": total_cleaned,
		"items": _items_without_stove_levels(), "next_item_id": _next_item_id,"dining_sets":dining_sets,
		"operating_open":operating_open,"included_bin_pending":included_bin_pending,"runtime":runtime,"outside_queue":outside,"parking":parking,
		"waiters":waiters,"cleaners":cleaners,"duty_targets":duty_targets,"duty_counts":duty_counts,"payroll_elapsed":payroll_elapsed,"payroll_accrued":payroll_accrued,"wages_due":wages_due,"total_wages_paid":total_wages_paid,
		"floor_finishes":floor_finishes,"starter_geometry_version":Footprint.SAVE_REVISION,
		"building_format":BuildingCodec.FORMAT,"wall_format":BuildingCodec.WALL_FORMAT,"built_walls":built_walls,"floor_style":floor_style,
		"wall_attachment_format":BuildingCodec.ATTACHMENT_FORMAT,"wall_attachments":wall_attachments,"next_wall_id":_next_wall_id,"next_attachment_id":_next_attachment_id,
	}
	if held_format:data.layout_hold_format=LayoutHold.FORMAT
	if not review_policy.is_empty():
		var validated_progress=Progression.checked(restaurant,customers,_next_customer_id,served,items+storage.items+dining_sets+storage.dining_sets)
		if validated_progress.is_empty():return _save_data_error("Invalid restaurant progress")
		data.restaurant_progress=validated_progress
	if has_storage:data.storage_format=Storage.FORMAT;data.storage=stock_check.storage
	if not tutorial_state.is_empty():data["tutorial"]=preload("res://scripts/gameplay/cafe_tutorial_state.gd").read(tutorial_state)
	if first_guest_pending:data["first_guest_pending"]=true
	var walls_check=_validate_saved_walls(data,owned_parcels)
	if not walls_check.ok:return _save_data_error("Could not save walls: "+str(walls_check.error))
	var floors_check=_validate_saved_floors(data,owned_parcels,floor_style)
	if not floors_check.ok:return _save_data_error("Could not save flooring: "+str(floors_check.error))
	var openings_check=_validate_saved_attachments(data,built_walls)
	if not openings_check.ok:return _save_data_error("Could not save wall attachments: "+str(openings_check.error))
	# Match load's physical safety gates before touching either destination.
	# Active diner intent also keeps the existing structural gates.
	var saved_actors:Array=[]
	for actor in active_service.staff:saved_actors.append(actor.pos)
	# With no diner intent to relocate, save physical bodies without making
	# walking access a placement rule. Active service keeps its existing gates.
	var physical_error=_furniture_body_error(items,saved_actors) if active_guests.is_empty() else ""
	if physical_error!="":return _save_data_error("Could not save physical layout: "+physical_error)
	var egress_error:=""
	if not active_guests.is_empty():
		var openings:Array=openings_check.attachments
		var checked_reach:Callable=draft_reach
		if openings!=wall_attachments:
			checked_reach=func()->Dictionary:
				if not reachability.has("checked"):
					reachability.checked=_wall_reachable(built_walls,items,owned_parcels,openings)
				return reachability.checked
		egress_error=_wall_egress_error(built_walls,saved_actors,items,owned_parcels,active_guests,openings,checked_reach)
	if egress_error!="":return _save_data_error("Could not save invalid walls: "+egress_error)
	var actors=saved_actors.duplicate()
	for guest in active_guests:
		if str(guest.phase) not in ["dirty","cleaning"]:actors.append(Vector2(float(guest.x),float(guest.z)))
	var body_error=_opening_body_error(built_walls,openings_check.attachments,actors)
	if body_error!="":return _save_data_error("Could not save invalid walls: "+body_error)
	var scalar_error=_saved_statistics_error(data)
	if scalar_error!="":return _save_data_error(scalar_error)
	scalar_error=_saved_payroll_error(data)
	if scalar_error!="":return _save_data_error(scalar_error)
	# Match the active-service reader before touching either saved destination.
	if not held_format and not active_guests.is_empty() and not _layout_has_access(items,depth,owned_parcels):
		return _save_data_error("Saved layout blocks access to service stations")
	if not review_policy.is_empty():data.checkout_format=REVIEW_CHECKOUT
	return data


func load_save(path: String = SaveContract.PRIMARY_FILE, allow_enclosed_staff: bool = false) -> bool:
	## Validate all layout, wallet and runtime data before replacing any state.
	## Legacy v1/v2 saves never contained guests; only those open with refreshed tables.
	if not FileAccess.file_exists(path):
		return _fail("No reconstructed save found")
	var file := FileAccess.open(path, FileAccess.READ)
	var length := file.get_length() if file != null else -1
	if length < 0 or length > 1048576:
		return _fail("Save is unreadable or too large")
	var json := JSON.new()
	# Retain the bytes from this read. UTF-8 decoding may consume a BOM.
	var original_payload := file.get_buffer(length)
	file.close()
	if original_payload.size()!=length:return _fail("Save is unreadable or too large")
	var parse_result := json.parse(original_payload.get_string_from_utf8())
	if parse_result != OK or not json.data is Dictionary:
		return _fail("Invalid reconstructed save JSON")
	var data: Dictionary = json.data
	if data.get("checkout_format")==REVIEW_CHECKOUT:
		if review_policy.is_empty() or not data.has("restaurant_progress"):
			return _fail("Economy review requires its policy and settlement record")
		# The ordinary checkout payload still uses the existing codec.
		data.checkout_format=SaveContract.CHECKOUT_FORMAT
	elif data.has("restaurant_progress"):
		return _fail("Unmarked economy review save")
	if data.get("schema") != SAVE_SCHEMA or not _valid_int(data.get("version"), 1, SaveContract.STORAGE_VERSION) or not data.get("new_reconstruction") is bool or data.get("new_reconstruction") != true:
		return _fail("This is not a supported reconstructed cafe save")
	if not SaveContract.accepts_header(data):return _fail("Unsupported or foreign save format")
	var scalar_error=_saved_statistics_error(data)
	if scalar_error!="":return _fail(scalar_error)
	if not data.get("expanded") is bool or not _valid_int(data.get("cooks"), 1, MAX_COOKS):
		return _fail("Invalid expansion or staffing in save")
	var saved_waiters=2;var saved_cleaners=1;var saved_payroll_elapsed=0.0;var saved_payroll_accrued=0.0;var saved_wages_due=0;var saved_total_wages_paid=0
	if int(data.version)>=9:
		if not _valid_int(data.get("waiters"),1,STAFF_CAPS.waiter) or not _valid_int(data.get("cleaners"),1,STAFF_CAPS.cleaner):return _fail("Invalid saved staff counts")
		scalar_error=_saved_payroll_error(data)
		if scalar_error!="":return _fail(scalar_error)
		saved_waiters=int(data.waiters);saved_cleaners=int(data.cleaners);saved_payroll_elapsed=float(data.payroll_elapsed);saved_payroll_accrued=float(data.payroll_accrued);saved_wages_due=int(data.wages_due);saved_total_wages_paid=int(data.total_wages_paid)
	var saved_cashiers=0;var saved_checkout_pending=true;var saved_register_unplaced=false
	if BuildingCodec.is_grid_format(int(data.get("wall_format",0))):
		if not data.get("register_unplaced") is bool:return _fail("Missing register deployment state")
		saved_register_unplaced=bool(data.register_unplaced)
	if SaveContract.has_checkout(int(data.version)):
		if not _valid_int(data.get("cashiers"),0,1) or not data.get("included_checkout_pending") is bool:return _fail("Invalid included cashier state")
		saved_cashiers=int(data.cashiers);saved_checkout_pending=bool(data.included_checkout_pending)
		if saved_checkout_pending!=(saved_cashiers==0):return _fail("Cashier deployment disagrees with entitlement")
	var saved_duty={"chef":int(data.cooks),"waiter":saved_waiters,"cleaner":saved_cleaners};var saved_targets=saved_duty.duplicate()
	if SaveContract.has_checkout(int(data.version)):saved_duty["cashier"]=saved_cashiers;saved_targets["cashier"]=saved_cashiers
	if int(data.version)>=10:
		for key in ["duty_targets","duty_counts"]:
			if not data.get(key) is Dictionary or data[key].size()!=(4 if SaveContract.has_checkout(int(data.version)) else 3):return _fail("Invalid saved shifts")
			for role in saved_duty:
				if not _valid_int(data[key].get(role),0 if role=="cashier" else 1,int(saved_duty[role])):return _fail("Invalid saved shift count")
		for role in saved_duty:
			if int(data.duty_counts[role])<int(data.duty_targets[role]):return _fail("Missing active shift worker")
		saved_duty=data.duty_counts.duplicate();saved_targets=data.duty_targets.duplicate()
	if not SaveContract.has_checkout(int(data.version)):saved_duty["cashier"]=0;saved_targets["cashier"]=0
	elif int(saved_duty.cashier)!=saved_cashiers or int(saved_targets.cashier)!=saved_cashiers:return _fail("Invalid cashier duty")
	if not data.get("items") is Array or data.items.size() > (118 if int(data.version)<6 else MAX_WIDTH*MAX_DEPTH-2):
		return _fail("Invalid saved furniture list")
	preload("res://scripts/persistence/retire_pass.gd").apply(data)
	var saved_parcels: Array[String] = []
	if int(data.version) == 1:
		# Historical expansion meant the complete two-row strip, never one plot.
		if data.expanded:
			saved_parcels.assign(LEGACY_PARCEL_IDS)
	else:
		var valid_ids=LEGACY_PARCEL_IDS if int(data.version)<6 else (FRONT_PARCEL_IDS if int(data.version)<11 else (V11_PARCEL_IDS if int(data.version)<12 else PARCEL_IDS))
		if not data.get("owned_parcels") is Array or data.owned_parcels.size()>valid_ids.size():
			return _fail("Invalid saved plot ownership")
		for parcel_id in data.owned_parcels:
			if not parcel_id is String or not valid_ids.has(parcel_id) or saved_parcels.has(parcel_id):
				return _fail("Invalid or duplicate saved plot identity")
			saved_parcels.append(parcel_id)
		if bool(data.expanded) != (saved_parcels.size() == valid_ids.size()):
			return _fail("Saved plot ownership contradicts expansion status")
	saved_parcels.sort()
	if not _ownership_connected(saved_parcels):return _fail("Saved plots are disconnected")
	var saved_depth:int=(BASE_DEPTH if saved_parcels.is_empty() else 10) if int(data.version)<6 else _depth_for(saved_parcels)
	var validated: Array[Dictionary] = []
	var occupied: Dictionary = {}
	var ids: Dictionary = {}
	var highest_id := 0
	for raw in data.items:
		if not raw is Dictionary:
			return _fail("Invalid furniture entry")
		if not _valid_int(raw.get("id"), 1, 1000000000) or not raw.get("kind") is String or price_of(str(raw.kind)) < 0 or is_dining_product(str(raw.kind)):
			return _fail("Invalid furniture identity")
		if not _valid_int(raw.get("x"), 0, _width_for(saved_parcels)-1) or not _valid_int(raw.get("z"), 0, saved_depth - 1) or not _valid_int(raw.get("rot"), 0, 3):
			return _fail("Invalid furniture position")
		var bounds=furniture_bounds(raw)
		if not bounds.has_area():return _fail("Invalid furnishing footprint")
		for point in _bounds_cells(bounds):
			if not _floor_owned_in(point, saved_parcels) or (int(data.version)<12 and not _legacy_floor_owned(point,saved_parcels,int(data.version))):
				return _fail("Saved furniture is on an unowned plot")
			if (int(data.version)<SAVE_VERSION and point in [ENTRANCE,ENTRY_LANDING]) or occupied.has(point) or ids.has(int(raw.id)):
				return _fail("Overlapping furniture or blocked entrance in save")
			occupied[point] = true
		var item: Dictionary = {"id": int(raw.id), "kind": str(raw.kind), "x": int(raw.x), "z": int(raw.z), "rot": int(raw.rot)}
		if raw.has("paid_cost"):
			if int(data.version)!=SaveContract.STORAGE_VERSION or not _valid_int(raw.paid_cost,0,1000000000):return _fail("Invalid furniture purchase basis")
			item.paid_cost=int(raw.paid_cost)
		if item.kind == "stove":
			if not _valid_int(raw.get("level", 1), 1, LEGACY_STOVE_LEVEL_MAX):
				return _fail("Invalid historical stove level")
			# Accepted old levels are deliberately omitted from reconstructed state.
		validated.append(item)
		ids[int(item.id)] = true
		highest_id = maxi(highest_id, int(item.id))
	var register_count=validated.filter(func(item):return item.kind=="register").size()
	if (not SaveContract.has_checkout(int(data.version)) and register_count!=0) or (SaveContract.has_checkout(int(data.version)) and register_count!=(0 if saved_register_unplaced else saved_cashiers)):return _fail("Register count disagrees with deployment")
	if not _valid_int(data.get("next_item_id"), highest_id + 1, 1000000001):
		return _fail("Invalid saved furniture sequence")
	var stock_check=Storage.validate(self,data.get("storage",Storage.empty()),validated,int(data.next_item_id))
	if not stock_check.ok:return _fail(stock_check.error)
	if stock_check.storage.items.any(func(item):return item.kind=="register") and not saved_register_unplaced:return _fail("Stored register disagrees with deployment")
	var checked_walls=_validate_saved_walls(data,saved_parcels)
	if not checked_walls.ok:return _fail(str(checked_walls.error))
	var checked_floors=_validate_saved_floors(data,saved_parcels,str(checked_walls.floor_style))
	if not checked_floors.ok:return _fail(str(checked_floors.error))
	var checked_attachments=_validate_saved_attachments(data,checked_walls.walls)
	if not checked_attachments.ok:return _fail(str(checked_attachments.error))
	if not BuildingCodec.is_grid_format(int(data.get("wall_format",0))):
		var imported=BuildingCodec.import_validated(checked_walls.shell_products,checked_walls.shell_segment_products,checked_walls.walls,checked_attachments.attachments)
		if not imported.ok:return _fail("Could not import existing building: "+str(imported.error))
		checked_walls.walls=imported.walls;checked_attachments.attachments=imported.attachments
	var saved_open=true
	var saved_bin_pending=not validated.any(func(item):return item.kind=="bin")
	var runtime_state={"customers":[],"service":{},"next_customer_id":1,"arrival_elapsed":0.0,"walking_customer_id":-1,"next_checkout_ticket":1}
	if int(data.version)>=3:
		if not data.get("operating_open") is bool or not data.get("included_bin_pending") is bool:return _fail("Invalid operating or included-equipment state")
		saved_open=bool(data.operating_open);saved_bin_pending=bool(data.included_bin_pending)
		var codec=RuntimeCodec.new(workstation_roles())
		var checked=codec.validate(data.get("runtime"),validated,int(data.cooks),PHASES,int(data.version),{"chef":int(data.cooks),"waiter":saved_waiters,"cleaner":saved_cleaners,"cashier":saved_cashiers},saved_duty)
		if not checked.ok:return _fail("Invalid active service: "+str(checked.error))
		runtime_state=checked.state
	var held_format=data.has("layout_hold_format")
	var active_guests=LayoutHold.active_guests(runtime_state.customers,runtime_state.service)
	var active_service={"staff":LayoutHold.active_staff(runtime_state.service)}
	if held_format:
		for host in runtime_state.service.layout_hold.hosts:
			if int(host.id)>=int(data.next_item_id):return _fail("Held host exceeds furniture identity sequence")
	if not held_format and (int(data.version)<SAVE_VERSION or not runtime_state.customers.is_empty()) and not _layout_has_access(validated,saved_depth,saved_parcels):
		return _fail("Saved layout blocks access to service stations")
	var queue_check=OutsideQueue.validate(data.get("outside_queue",{"format":OutsideQueue.FORMAT,"visitors":[]}),runtime_state.customers,int(runtime_state.next_customer_id))
	if not queue_check.ok:return _fail(str(queue_check.error))
	var saved_first_guest=data.get("first_guest_pending",false)
	if not saved_first_guest is bool:return _fail("Invalid first-visit eligibility")
	if saved_first_guest and (int(runtime_state.next_customer_id)!=1 or not runtime_state.customers.is_empty() or not queue_check.visitors.is_empty() or int(data.served)!=0 or int(data.total_earned)!=0):return _fail("First-visit eligibility disagrees with progress")
	if not saved_open and queue_check.visitors.any(func(v):return v.phase in [OutsideQueue.APPROACH,"outside_queue"]):return _fail("Closed cafe has an active outside request")
	var parking_check=Parking.validate(data.get("parking",Parking.empty_state()),runtime_state.customers,queue_check.visitors,int(runtime_state.next_customer_id),saved_open)
	if not parking_check.ok:return _fail(str(parking_check.error))
	if saved_checkout_pending:
		for guest in runtime_state.customers:
			if str(guest.get("settlement_mode","legacy"))=="register":return _fail("Register-mode guest exists before cashier deployment")
	var stock_service_error=Storage.held_error(stock_check.storage,runtime_state.service)
	if stock_service_error!="":return _fail(stock_service_error)
	var saved_sets:Dictionary
	if int(data.version)>=7:saved_sets=DiningSets.validate(data.get("dining_sets"),validated,active_guests,review_policy.get("dining_receipts",{}))
	else:saved_sets={"ok":true,"groups":DiningSets.migrate(validated,runtime_state.customers)}
	if not saved_sets.ok:return _fail(str(saved_sets.error))
	var checkout_state_error=Checkout.state_error(saved_checkout_pending,saved_cashiers,validated,runtime_state.customers,saved_targets,saved_duty,saved_register_unplaced,saved_open,held_format)
	if checkout_state_error!="":return _fail(checkout_state_error)
	checkout_state_error=Checkout.staff_floor_error(self,active_service,saved_parcels,validated)
	if checkout_state_error!="":return _fail(checkout_state_error)
	var geometry=FurnitureMotion.copy_model(self)
	for item in validated:
		if _split_by_wall(furniture_bounds(item),checked_walls.walls):return _fail("Saved wall splits a furnishing")
	var motion_error=geometry._layout_motion_geometry_error(active_guests,validated,checked_walls.walls,saved_parcels,checked_attachments.attachments)
	if motion_error!="":return _fail("Invalid saved layout motion: "+motion_error)
	var saved_actors:Array=[]
	for actor in active_service.staff:saved_actors.append(actor.pos)
	var idle_physical=int(data.version)>=SAVE_VERSION and active_guests.is_empty()
	var physical_error=_furniture_body_error(validated,saved_actors) if idle_physical else ""
	if physical_error!="":return _fail("Invalid saved physical layout: "+physical_error)
	var egress_error="" if idle_physical else geometry._wall_egress_error(checked_walls.walls,saved_actors,validated,saved_parcels,active_guests,checked_attachments.attachments)
	if egress_error!="" and allow_enclosed_staff and int(data.version)==SaveContract.CHECKOUT_INTRO_VERSION and egress_error=="This wall would seal a staff member away from every exit":
		# Explicit repair import only: preserve the historically enclosed worker,
		# while every entrance, guest, chair and opening check still runs.
		egress_error=geometry._wall_egress_error(checked_walls.walls,[],validated,saved_parcels,active_guests,checked_attachments.attachments)
	if egress_error!="":return _fail("Invalid saved walls: "+egress_error)
	var actors=saved_actors.duplicate()
	for guest in active_guests:
		if str(guest.phase) not in ["dirty","cleaning"]:actors.append(Vector2(float(guest.x),float(guest.z)))
	var body_error=geometry._opening_body_error(checked_walls.walls,checked_attachments.attachments,actors)
	if body_error!="":return _fail("Invalid saved walls: "+body_error)
	# Imported openings keep their exact saved aperture and complete support.
	var progress:Dictionary={}
	if data.has("restaurant_progress"):
		var owned=validated+stock_check.storage.items+saved_sets.groups+stock_check.storage.dining_sets
		progress=Progression.checked(data.restaurant_progress,runtime_state.customers,int(runtime_state.next_customer_id),int(data.served),owned)
		if progress.is_empty():return _fail("Invalid restaurant progress")
	elif not review_policy.is_empty():
		progress=Progression.fresh(int(runtime_state.next_customer_id),int(data.served))
	finish_decoration_session()
	restaurant=progress
	_legacy_building_original=original_payload if int(data.get("wall_format",0))!=BuildingCodec.WALL_FORMAT else PackedByteArray()
	storage=stock_check.storage;storage_used=int(data.version)==SaveContract.STORAGE_VERSION
	items = validated
	dining_sets.assign(saved_sets.groups)
	built_walls.assign(checked_walls.walls)
	wall_attachments.assign(checked_attachments.attachments);_next_wall_id=int(checked_walls.next_wall_id);_next_attachment_id=int(checked_attachments.next_attachment_id)
	floor_finishes=checked_floors.finishes
	floor_style=checked_walls.floor_style
	wall_actor_positions.clear()
	guest_obstacle_positions.clear();checkout_staff_claims.clear()
	coins = int(data.coins)
	owned_parcels = saved_parcels
	_sync_floor_bounds()
	cooks = int(data.cooks);waiters=saved_waiters;cleaners=saved_cleaners;cashiers=saved_cashiers
	included_checkout_pending=saved_checkout_pending;register_unplaced=saved_register_unplaced;next_checkout_ticket=int(runtime_state.get("next_checkout_ticket",1))
	duty_targets=saved_targets;duty_counts=saved_duty
	payroll_elapsed=saved_payroll_elapsed;payroll_accrued=saved_payroll_accrued;wages_due=saved_wages_due;total_wages_paid=saved_total_wages_paid
	served = int(data.served)
	total_earned = int(data.total_earned)
	total_cleaned = int(data.total_cleaned)
	_next_item_id = int(data.next_item_id)
	customers.assign(runtime_state.customers)
	outside_queue.assign(queue_check.visitors)
	parking_owned=parking_check.state.owned;parking_paid_cost=int(parking_check.state.paid_cost);parking_visits.assign(parking_check.state.visits)
	OutsideQueue.resume_legacy_departures(self)
	service_snapshot=runtime_state.service
	operating_open=saved_open;included_bin_pending=saved_bin_pending
	tutorial_state=preload("res://scripts/gameplay/cafe_tutorial_state.gd").read(data.get("tutorial"))
	if int(tutorial_state.get("baseline_served",0))>served:tutorial_state.clear()
	first_guest_pending=saved_first_guest;first_guest_start=Vector2.INF
	loaded_save_version=int(data.version)
	_next_customer_id=int(runtime_state.next_customer_id)
	_arrival_elapsed=float(runtime_state.arrival_elapsed)
	_walking_customer_id=int(runtime_state.walking_customer_id)
	last_error=""
	last_event="Cafe loaded · active service preserved" if int(data.version)>=3 else "Legacy cafe loaded · layout and wallet preserved"
	_notify()
	return true


func _valid_int(value: Variant, low: int, high: int) -> bool:
	if not (value is int or value is float):
		return false
	var number := float(value)
	return is_finite(number) and number >= low and number <= high and floor(number) == number


func _fail(message: String) -> bool:
	last_error = message
	return false


func _notify() -> void:
	_blocked_visitor_id = -1
	var resume=active_routes!=null
	end_routing()
	revision += 1
	changed.emit()
	if resume:begin_routing()


# Player-built walls: explicit purchases, independent of land ownership.
func wall_price(height: String) -> int:
	return int(WallGeometry.PRICES.get(height,-1))

func get_wall(key: String) -> Dictionary:
	for wall in built_walls:
		if WallGeometry.key_of(wall)==key or WallGeometry.identity(wall)==key:return wall
	return {}

func built_wall_segments() -> Array[Dictionary]:
	return built_walls.duplicate(true)

func _built_edge_blocked(a:Vector2i,b:Vector2i,walls:Array,openings=null,keys=null)->bool:
	var key=WallGeometry.edge_between(a,b)
	if key=="":return false
	if keys!=null:return keys.has(key)
	for wall in walls:
		if WallGeometry.key_of(wall)==key:
			return not OpeningGeometry.point_in_door((cell_center(a)+cell_center(b))*.5,OpeningGeometry.wall_host(wall),walls,wall_attachments if openings==null else openings,.23)
	return false

func edge_blocked(a:Vector2i,b:Vector2i)->bool:
	if _wall_index_revision!=revision:
		_wall_index=WallReachability.blocked_grid_edges(built_walls,wall_attachments)
		_wall_index_revision=revision
	return _wall_index.has(WallGeometry.edge_between(a,b))

func segment_blocked(a:Vector2,b:Vector2)->bool:
	if _collision_revision!=revision:
		_wall_collision=WallCollision.new(collision_wall_hosts(),built_walls,wall_attachments)
		_collision_revision=revision
	return _wall_collision.crosses(a,b)

func workface_accessible(item: Dictionary,reverse: bool=false) -> bool:
	if item.is_empty():return false
	if str(item.get("kind",""))=="bin":return not bin_service_cells(item).is_empty()
	var copy:=item.duplicate()
	if reverse:copy.rot=posmod(int(copy.get("rot",0))+2,4)
	return _workface_open_in(copy,items)

func _wall_edge_error(wall:Dictionary,ownership:Array) -> String:
	if not WallGeometry.valid_shape(wall,MAX_WIDTH,MAX_DEPTH):return "Choose a valid one-tile edge, height and wallpaper"
	var sides:=WallGeometry.adjacent_cells(wall)
	if not _floor_owned_in(sides[0],ownership) and not _floor_owned_in(sides[1],ownership):return "Buy the adjacent plot before building a wall"
	return ""

func _furniture_actor_positions(extra:Array) -> Array[Vector2]:
	# Keep the legacy model-only hook, but live edit callers must supply current
	# simulation positions on every preview and commit; runtime never fills it.
	var result:Array[Vector2]=wall_actor_positions.duplicate()
	for point in extra:
		if point is Vector2 and point.is_finite():result.append(point)
	return result

func _furniture_body_error(layout:Array,actors:Array) -> String:
	# Physical clearance only. Reachability never enlarges occupied space.
	for item in layout:
		var bounds=Rect2(furniture_bounds(item))
		for position in actors:
			if position.distance_squared_to(position.clamp(bounds.position,bounds.end))<STAFF_PLACEMENT_RADIUS*STAFF_PLACEMENT_RADIUS:
				return "A staff member is using part of this space"
	return ""

func _furniture_actor_error(parts:Array,layout:Array,actor_positions:Array) -> String:
	var actors:=_furniture_actor_positions(actor_positions)
	# Authoritative body clearance also covers selected-item R rotation, which
	# does not pass through the drag preview.
	for part in parts:
		var bounds=Rect2(furniture_bounds(part))
		for point in actors:
			if point.distance_squared_to(point.clamp(bounds.position,bounds.end))<STAFF_PLACEMENT_RADIUS*STAFF_PLACEMENT_RADIUS:
				return "A staff member is using part of this space"
		# A present guest is a real body; a future route is not a footprint.
		for guest in customers:
			if str(guest.phase) in ["dirty","cleaning"]:continue
			var point=Vector2(float(guest.x),float(guest.z))
			if point.distance_squared_to(point.clamp(bounds.position,bounds.end))<STAFF_PLACEMENT_RADIUS*STAFF_PLACEMENT_RADIUS:
				return "A guest is standing in this footprint"
	return ""

func _furniture_actor_component(start:Vector2i,layout:Array,walls=null,openings=null) -> Dictionary:
	var blocked=solid_cells(layout)
	if blocked.has(start) or not staff_floor_owned(start,layout):return {}
	var wall_edges:Dictionary={}
	if walls!=null:
		wall_edges=WallReachability.blocked_grid_edges(walls,wall_attachments if openings==null else openings)
	var reached:Dictionary={start:true}
	var queue:Array[Vector2i]=[start];var cursor:=0
	while cursor<queue.size():
		var cell:=queue[cursor];cursor+=1
		for direction in DIRECTIONS:
			var next:Vector2i=cell+direction
			if reached.has(next) or blocked.has(next) or not staff_floor_owned(next,layout):continue
			var blocked_edge=edge_blocked(cell,next) if walls==null else wall_edges.has(WallGeometry.edge_between(cell,next))
			if blocked_edge:continue
			reached[next]=true;queue.append(next)
	return reached

func _wall_actor_list(extra:Array) -> Array[Vector2]:
	var result:Array[Vector2]=wall_actor_positions.duplicate()
	for point in extra:
		if point is Vector2 and point.is_finite():result.append(point)
	for guest in customers:
		if str(guest.phase) not in ["dirty","cleaning"]:result.append(Vector2(float(guest.x),float(guest.z)))
	return result

func _wall_reachable(walls:Array,layout:Array,ownership:Array,openings=null,known_keys=null) -> Dictionary:
	# Preserve structural layout/save safety independently of guest admission.
	# These original boundary seeds do not authorize a customer entrance.
	var blocked=solid_cells(layout)
	var keys:Dictionary=WallReachability.blocked_grid_edges(walls,wall_attachments if openings==null else openings) if known_keys==null else known_keys
	return _wall_reachable_from_cells(blocked,ownership,keys)

func _wall_reachable_from_cells(blocked:Dictionary,ownership:Array,keys:Dictionary)->Dictionary:
	var reachable:Dictionary={}
	var queue:Array[Vector2i]=[]
	for z in range(MAX_DEPTH):
		for x in range(MAX_WIDTH):
			var cell:=Vector2i(x,z)
			if not _floor_owned_in(cell,ownership) or blocked.has(cell):continue
			for direction in DIRECTIONS:
				var outside:Vector2i=cell+direction
				if not _floor_owned_in(outside,ownership) and not keys.has(WallGeometry.edge_between(cell,outside)):
					reachable[cell]=true;queue.append(cell);break
	var cursor:=0
	while cursor<queue.size():
		var cell:=queue[cursor];cursor+=1
		for direction in DIRECTIONS:
			var next:Vector2i=cell+direction
			if reachable.has(next) or blocked.has(next) or not _floor_owned_in(next,ownership) or keys.has(WallGeometry.edge_between(cell,next)):continue
			reachable[next]=true;queue.append(next)
	return reachable

func _wall_egress_error(walls:Array,actors:Array,layout:Array,ownership:Array,guests:Array,openings=null, shared_reach:Callable=Callable()) -> String:
	var attachment_rows:Array=wall_attachments if openings==null else openings
	var keys:Variant=WallReachability.direct_edge_snapshot(walls,attachment_rows)
	var motion_error=_layout_motion_geometry_error(guests,layout,walls,ownership,attachment_rows,keys)
	if motion_error!="":return motion_error
	var checkout_error=Checkout.layout_error(self,layout,walls,ownership,guests,openings,shared_reach)
	if checkout_error!="":return checkout_error
	var reachable:Dictionary=shared_reach.call() if shared_reach.is_valid() else _wall_reachable(walls,layout,ownership,openings,keys)
	var reserved_error:=_reserved_chair_egress_error(walls,layout,guests,reachable,openings,keys)
	if reserved_error!="":return reserved_error
	if not reachable.has(ENTRY_LANDING):return "Keep a reachable open entrance and exit for the cafe"
	for point in actors:
		var cell:=Vector2i(floori(point.x),floori(point.y))
		if _floor_owned_in(cell,ownership) and not reachable.has(cell):
			var seated:=false
			for guest in guests:
				if str(guest.phase) in ["dirty","cleaning"]:continue
				var guest_point=Vector2(float(guest.x),float(guest.z))
				# The renderer nudges a seated body .12 tiles toward its table.
				# Its extra collision sample is the same diner, not a worker
				# trapped inside the non-walkable chair tile. Guest egress is
				# checked separately below and still needs a clear adjacent aisle.
				var same_seat=bool(guest.get("seated",false)) and cell==Vector2i(floori(guest_point.x),floori(guest_point.y)) and guest_point.distance_to(point)<=.15
				if guest_point.distance_to(point)<.01 or same_seat:seated=true;break
			if not seated:return "This wall would seal a staff member away from every exit"
	for guest in guests:
		if str(guest.phase) in ["dirty","cleaning"] or bool(guest.get("withdrawn",false)):continue
		var position:=Vector2i(floori(float(guest.x)),floori(float(guest.z)))
		if not _floor_owned_in(position,ownership):continue
		if reachable.has(position):continue
		# A seat is a blocked furniture tile; a legal un-walled adjacent aisle
		# suffices. A walking guest, by contrast, must itself be on reachable floor.
		var chair:Dictionary={}
		for item in layout:
			if int(item.id)==int(guest.chair_id):chair=item;break
		var has_exit:=false
		if not chair.is_empty() and position==Vector2i(int(chair.x),int(chair.z)):
			for direction in DIRECTIONS:
				if reachable.has(position+direction) and not _built_edge_blocked(position,position+direction,walls,openings,keys):has_exit=true;break
		if not has_exit:return "This wall would seal a guest away from every exit"
	return ""

func is_interior_wall_edge(wall:Dictionary)->bool:
	var sides:=WallGeometry.adjacent_cells(wall)
	return is_floor_owned(sides[0]) and is_floor_owned(sides[1])

func _wall_candidate_error(wall:Dictionary,actors:Array,ignore_key:String="") -> String:
	if not wall.has("id"):wall["id"]="wall:%d"%_next_wall_id
	var reason:=_wall_edge_error(wall,owned_parcels)
	if reason!="":return reason
	# Apply only to construction and relocation. Saved partitions must still load.
	if is_interior_wall_edge(wall):return WallGeometry.EXTERIOR_ONLY
	var key:=WallGeometry.key_of(wall)
	if key!=ignore_key and not get_wall(key).is_empty():return "A wall already occupies this edge"
	for point in actors:
		if WallGeometry.body_touches(wall,point):return "An actor is crossing this edge · wait until the edge is clear"
	if key!=ignore_key:
		for item in items:
			if _split_by_wall(furniture_bounds(item),[wall]):return "A wall cannot split a furnishing"
		for group in dining_sets:
			var table=get_item(int(group.table_id));var seat=get_item(int(group.seat_id))
			if not table.is_empty() and not seat.is_empty() and WallGeometry.edge_between(Vector2i(int(table.x),int(table.z)),Vector2i(int(seat.x),int(seat.z)))==key:return "A wall cannot split a table set"
	var proposed:Array=[]
	for current in built_walls:
		if WallGeometry.key_of(current)!=ignore_key:proposed.append(current)
	proposed.append(wall)
	var hosted_error=_attachment_layout_error(proposed,wall_attachments)
	if hosted_error!="":return hosted_error
	return ""

func can_place_wall(axis:String,x:int,z:int,height:String="full",material:String="sage_panels",actor_positions:Array=[]) -> bool:
	last_error=""
	var reason:=_wall_candidate_error(WallGeometry.make(axis,x,z,height,material),_wall_actor_list(actor_positions))
	return true if reason=="" else _fail(reason)

func place_wall(axis:String,x:int,z:int,height:String="full",material:String="sage_panels",actor_positions:Array=[]) -> bool:
	if not can_place_wall(axis,x,z,height,material,actor_positions):return false
	var price:=wall_price(height)
	if coins<price:return _fail("Not enough coins · this wall needs %s"%Money.amount(price))
	var wall=WallGeometry.installed("wall:%d"%_next_wall_id,WallGeometry.make(axis,x,z,height,material),price,price/2);_next_wall_id+=1
	built_walls.append(wall);coins-=price
	if decoration_session_active:decoration_build_purchases[WallGeometry.identity(wall)]=price
	last_error="";last_event="Built %s wall · −%s coins"%[height,Money.amount(price)]
	_notify();return true

func wall_replacement_quote(key:String,height:String,material:String,actor_positions:Array=[]) -> Dictionary:
	# Quoting never changes the wall, attachments, wallet, IDs or revision.
	var wall:=get_wall(key)
	var quote={"valid":false,"new_cost":wall_price(height),"refund":0,"net":0,"reason":""}
	if wall.is_empty():quote.reason="Select a player-built wall first";return quote
	quote.refund=int(wall.get("refund_credit",int(wall.get("paid_cost",wall_price(str(wall.height))))/2))
	# Trying another finish on the same installed wall replaces the pending
	# choice. Returning to its original style releases the entire reservation.
	var original=_replaced_original(wall)
	if not original.is_empty():
		quote.refund=wall_refund(key)
		if original.height==height and original.material==material:
			quote.new_cost=int(original.refund_credit)
	quote.net=int(quote.new_cost)-int(quote.refund)
	if height not in WallGeometry.HEIGHTS:quote.reason="Choose half or full wall height";return quote
	if material not in WallGeometry.MATERIALS:quote.reason="Choose a listed wallpaper";return quote
	if wall.height==height and wall.material==material:quote.reason="This wall already has this style";return quote
	var proposed_wall=wall.duplicate(true);proposed_wall.height=height;proposed_wall.material=material
	var proposed:Array=[]
	for current in built_walls:proposed.append(proposed_wall if WallGeometry.identity(current)==WallGeometry.identity(wall) else current)
	# Keep the same host identity, but validate every host (including a wide
	# opening spanning two segments) before touching either model or wallet.
	var reason=_wall_edge_error(proposed_wall,owned_parcels)
	if reason=="":reason=_attachment_layout_error(proposed,wall_attachments)
	# A replacement retains this solid edge and every hosted aperture. Height
	# and finish never change walkability (both half/full walls block the edge).
	# Support validation above still prevents lowering an attached door/window.
	# Unrelated pre-existing route problems cannot invalidate a cosmetic edit.
	if reason!="":quote.reason=reason;return quote
	if coins<int(quote.net):quote.reason="Not enough coins · replacement needs "+Money.amount(int(quote.net))+" after refund";return quote
	quote.valid=true
	return quote

func can_replace_wall(key:String,height:String,material:String,actor_positions:Array=[]) -> bool:
	var quote=wall_replacement_quote(key,height,material,actor_positions)
	last_error="" if quote.valid else str(quote.reason)
	return bool(quote.valid)

func replace_wall(key:String,height:String,material:String,actor_positions:Array=[]) -> bool:
	var quote=wall_replacement_quote(key,height,material,actor_positions)
	if not quote.valid:return _fail(str(quote.reason))
	var wall=get_wall(key)
	var original=_replaced_original(wall)
	wall.height=height;wall.material=material
	if not original.is_empty() and original.height==height and original.material==material:
		wall.paid_cost=original.paid_cost;wall.refund_credit=original.refund_credit
		decoration_build_purchases.erase(WallGeometry.identity(wall))
	else:
		wall.paid_cost=int(quote.new_cost);wall.refund_credit=int(quote.new_cost)/2
		if decoration_session_active:decoration_build_purchases[WallGeometry.identity(wall)]=int(quote.new_cost)
	# One commit and one notification. There is no intermediate sale, missing
	# host, temporary refund or ID change for a failed/cancelled replacement.
	coins-=int(quote.net)
	last_error="";last_event="Wall replaced · new %s · refund %s · pay %s"%[Money.amount(int(quote.new_cost)),Money.amount(int(quote.refund)),Money.amount(int(quote.net))]
	_notify();return true

func get_editable_wall(key:String)->Dictionary:return WallTransactions.editable(self,key)
func can_remove_wall(key:String) -> bool:
	var reason=WallTransactions.removable_error(self,key)
	last_error=reason
	return reason==""

func remove_wall(key:String,refund:bool=true)->bool:
	if not can_remove_wall(key):return false
	var returned=wall_refund(key) if refund else 0
	var wall=get_wall(key)
	decoration_build_purchases.erase(WallGeometry.identity(wall));built_walls.erase(wall)
	coins+=returned;last_error="";last_event="Sold wall · +%s coins"%Money.amount(returned)
	_notify();return true

func can_move_wall(key:String,axis:String,x:int,z:int,actor_positions:Array=[])->bool:
	var plan=WallTransactions.plan_move(self,key,axis,x,z,actor_positions)
	last_error="" if plan.ok else str(plan.error)
	return bool(plan.ok)

func move_wall(key:String,axis:String,x:int,z:int,actor_positions:Array=[]) -> bool:
	return WallTransactions.commit_move(self,key,WallTransactions.plan_move(self,key,axis,x,z,actor_positions))

func paint_wall(key:String,material:String) -> bool:
	var wall:=get_wall(key)
	if wall.is_empty():return _fail("Select a player-built wall first")
	if material not in WallGeometry.MATERIALS:return _fail("Choose a listed wallpaper")
	if wall.material==material:last_error="";return true
	wall.material=material
	last_error="";last_event="Wallpaper changed"
	_notify();return true

func set_wall_height(key:String,height:String,actor_positions:Array=[]) -> bool:
	var wall:=get_wall(key)
	if wall.is_empty():return _fail("Select a player-built wall first")
	if height not in WallGeometry.HEIGHTS:return _fail("Choose half or full wall height")
	if wall.height==height:last_error="";return true
	if int(wall.paid_cost)!=wall_price(str(wall.height)) or int(wall.refund_credit)!=wall_price(str(wall.height))/2:return replace_wall(key,height,str(wall.material),actor_positions)
	if height=="half" and not attachments_for_wall(WallGeometry.identity(wall)).is_empty():return _fail("Remove or move the attached door/window before lowering its wall")
	var difference:=wall_price(height)-wall_price(str(wall.height))
	if difference>coins:return _fail("Not enough coins · taller wall needs %s"%Money.amount(difference))
	# Height changes never move a solid edge or alter routes; no unsafe new
	# footprint. Downgrading refunds the exact difference, so cycling is neutral.
	wall.height=height;coins-=difference
	wall["paid_cost"]=wall_price(height);wall["refund_credit"]=wall_price(height)/2
	var receipt=WallGeometry.identity(wall)
	if decoration_session_active and decoration_build_purchases.has(receipt):decoration_build_purchases[receipt]=int(decoration_build_purchases[receipt])+difference
	last_error="";last_event="Wall height changed · %s coins"%Money.amount(-difference)
	_notify();return true

static func _floor_key(cell:Vector2i)->String:return "%d,%d"%[cell.x,cell.y]

func floor_style_at(cell:Vector2i)->String:
	return str(floor_finishes.get(_floor_key(cell),{}).get("style","")) if is_floor_owned(cell) else ""

func floor_price(style:String)->int:return int(review_policy.get("floors",FLOOR_COSTS).get(style,-1))

func floor_quote(cell:Vector2i,style:String)->Dictionary:
	var new_cost=floor_price(style)
	var previous=floor_finishes.get(_floor_key(cell),{})
	var refund=int(int(previous.get("paid_cost",0))/2)
	var quote={"valid":false,"new_cost":maxi(0,new_cost),"refund":refund,"net":maxi(0,new_cost)-refund,"reason":""}
	if style not in FLOOR_STYLES:quote.reason="Choose a listed floor finish"
	elif not is_floor_owned(cell):quote.reason="Buy this plot before adding flooring"
	elif floor_style_at(cell)==style:
		quote.reason="This tile already has that flooring";quote.new_cost=0;quote.refund=0;quote.net=0
	elif coins<int(quote.net):quote.reason="Not enough coins · %s needed"%Money.amount(int(quote.net))
	else:quote.valid=true
	return quote

func can_place_floor(cell:Vector2i,style:String)->bool:
	var quote=floor_quote(cell,style)
	if not quote.valid:return _fail(str(quote.reason))
	last_error="";return true

func place_floor(cell:Vector2i,style:String)->bool:
	var quote=floor_quote(cell,style)
	if not quote.valid:return _fail(str(quote.reason))
	coins-=int(quote.net);floor_finishes[_floor_key(cell)]={"style":style,"paid_cost":int(quote.new_cost)}
	last_error="";last_event="Flooring placed · −%s"%Money.amount(int(quote.net));_notify();return true

func floor_removal_quote(cell:Vector2i)->Dictionary:
	var previous=floor_finishes.get(_floor_key(cell),{})
	var valid=is_floor_owned(cell) and not previous.is_empty()
	var refund=int(int(previous.get("paid_cost",0))/2)
	return {"valid":valid,"new_cost":0,"refund":refund,"net":-refund,"reason":"" if valid else "Select an installed floor finish"}

func remove_floor(cell:Vector2i,refund:bool=true)->bool:
	var quote=floor_removal_quote(cell)
	if not quote.valid:return _fail(str(quote.reason))
	var returned=int(quote.refund) if refund else 0
	floor_finishes.erase(_floor_key(cell));coins+=returned
	last_error="";last_event="Removed flooring · +%s coins"%Money.amount(returned);_notify();return true

func set_floor_style(style:String) -> bool:
	if style not in FLOOR_STYLES:return _fail("Choose a listed floor finish")
	if floor_style==style:last_error="";return true
	floor_style=style;last_error="";last_event="Flooring selected · choose an owned tile"
	_notify();return true

func _legacy_floor_owned(cell:Vector2i,ownership:Array,version:int)->bool:
	# Before v12 decorative floor followed the old physical footprint. Keep
	# those exact cells, never shift installed finishes with the parcel ledger.
	if cell.x<0 or cell.y<0:return false
	if cell.x<BASE_WIDTH:
		if cell.y<ORIGINAL_BASE_DEPTH:return true
		var old_limit=10 if version<6 else 17
		if cell.y>=old_limit:return false
		var index=int((cell.y-ORIGINAL_BASE_DEPTH)/PARCEL_DEPTH)*PARCEL_COLUMNS+int(cell.x/PARCEL_WIDTH)
		return ownership.has(FRONT_PARCEL_IDS[index])
	if version<11 or cell.x>=MAX_WIDTH or cell.y>=RIGHT_PARCEL_DEPTH:return false
	var index=int((cell.x-BASE_WIDTH)/PARCEL_WIDTH)*RIGHT_PARCEL_COLUMNS+int(cell.y/PARCEL_DEPTH)
	return ownership.has(RIGHT_PARCEL_IDS[index])

func _validate_saved_floors(data:Dictionary,ownership:Array,legacy_style:String)->Dictionary:
	if data.has("starter_geometry_version") and not _valid_int(data.starter_geometry_version,Footprint.SAVE_REVISION,Footprint.SAVE_REVISION):return {"ok":false,"error":"Invalid starter geometry version"}
	var finishes={}
	if int(data.version)<12:
		for z in range(MAX_DEPTH):
			for x in range(MAX_WIDTH):
				var cell=Vector2i(x,z)
				if _legacy_floor_owned(cell,ownership,int(data.version)):finishes[_floor_key(cell)]={"style":legacy_style,"paid_cost":0}
		_complete_legacy_starter_floor(finishes,data)
		return {"ok":true,"finishes":finishes}
	var failed={"ok":false,"error":"Invalid saved flooring"}
	if not data.get("floor_finishes") is Dictionary or data.floor_finishes.size()>MAX_WIDTH*MAX_DEPTH:return failed
	for key in data.floor_finishes:
		if not key is String or not data.floor_finishes[key] is Dictionary:return failed
		var tile=data.floor_finishes[key]
		if tile.size()!=2 or tile.get("style") not in FLOOR_STYLES or not _valid_int(tile.get("paid_cost"),0,1000000):return failed
		if int(tile.paid_cost) not in [0,FLOOR_COSTS[tile.style],floor_price(str(tile.style))]:return failed
		var parts=key.split(",")
		if parts.size()!=2 or not parts[0].is_valid_int() or not parts[1].is_valid_int():return failed
		var cell=Vector2i(int(parts[0]),int(parts[1]))
		if _floor_key(cell)!=key or not _floor_owned_in(cell,ownership):return failed
		finishes[key]={"style":str(tile.style),"paid_cost":int(tile.paid_cost)}
	_complete_legacy_starter_floor(finishes,data)
	return {"ok":true,"finishes":finishes}

func _complete_legacy_starter_floor(finishes:Dictionary,data:Dictionary)->void:
	# Validate into a new dictionary first; failed loads never alter live state
	# or the imported file. A saved revision makes the repair one-time.
	if data.has("starter_geometry_version"):return
	for z in range(Footprint.LEGACY_DEPTH,Footprint.DEPTH):
		for x in range(Footprint.WIDTH):
			var key=_floor_key(Vector2i(x,z))
			if not finishes.has(key):finishes[key]={"style":"warm_oak","paid_cost":0}

func _wall_warning_layout(rows:Array[Dictionary]=items,preview:bool=false)->Dictionary:
	var cells={};var by_id={};var records={};var tables={};var seats={};var duplicate_ids=false
	for i in rows.size():
		var item:=rows[i]
		if preview and (not item.has("id") or not item.has("x") or not item.has("z") or not item.has("kind")):return {}
		var id=int(item.id);var cell=Vector2i(int(item.x),int(item.z))
		if by_id.has(id):duplicate_ids=true
		if not by_id.has(id):by_id[id]=cell;records[id]=item
		var bounds=furniture_bounds(item)
		if bounds.size==Vector2i.ONE:cells[bounds.position]=true
		else:
			for tile in _bounds_cells(bounds):cells[tile]=true
		if str(item.kind)=="table":tables[id]=cell
		if str(item.kind) in ["chair","bench"] and not seats.has(cell):seats[cell]=i
	var live={};var linked={}
	if not duplicate_ids:
		for guest in customers:
			if preview and (not guest.has("table_id") or not guest.has("chair_id")):return {}
			var table_id=int(guest.table_id);var chair_id=int(guest.chair_id)
			if live.has(table_id) or not tables.has(table_id) or not by_id.has(chair_id):continue
			var delta:Vector2i=by_id[chair_id]-tables[table_id]
			if absi(delta.x)+absi(delta.y)==1:live[table_id]=delta
		for group in dining_sets:
			if preview and (not group.has("table_id") or not group.has("seat_id")):return {}
			for id in [int(group.table_id),int(group.seat_id)]:
				if not linked.has(id):linked[id]=int(group.seat_id)
	return {"cells":cells,"by_id":by_id,"records":records,"seats":seats,"live":live,"linked":linked,"duplicate_ids":duplicate_ids}

func _wall_warning_guest_direction(table:Dictionary,cell:Vector2i,layout:Dictionary,rows:Array[Dictionary]=items)->Vector2i:
	# Legacy rows can have two items of one ID, with only the latter adjacent.
	if layout.duplicate_ids:return _table_guest_direction_in(table,rows)
	var id=int(table.id)
	if layout.live.has(id):return layout.live[id]
	if layout.linked.has(id) and layout.by_id.has(layout.linked[id]):
		var delta:Vector2i=layout.by_id[layout.linked[id]]-cell
		if absi(delta.x)+absi(delta.y)==1:return delta
	var best:=Vector2i.DOWN;var order:=rows.size()
	for direction in DIRECTIONS:
		var rank:int=layout.seats.get(cell+direction,rows.size())
		if rank<order:best=direction;order=rank
	return best

func _wall_operational_warnings(walls:Array,layout:Dictionary={}) -> Dictionary:
	var warnings:Dictionary={}
	if layout.is_empty():layout=_wall_warning_layout()
	var keys:Variant=WallReachability.direct_edge_snapshot(walls,wall_attachments)
	var reach_edges:Dictionary=WallReachability.blocked_grid_edges(walls,wall_attachments) if keys==null else keys
	var reachable:=_wall_reachable_from_cells(layout.cells,owned_parcels,reach_edges)
	for item in items:
		var cell:=Vector2i(int(item.x),int(item.z))
		if str(item.kind)=="table":
			var usable=false
			var guest_side=_wall_warning_guest_direction(item,cell,layout)
			for direction in [Vector2i.LEFT,Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN]:
				var side:Vector2i=cell+direction
				if direction!=guest_side and side.x>=1 and is_floor_owned(side) and not layout.cells.has(side) and not _built_edge_blocked(cell,side,walls,null,keys) and reachable.has(side):usable=true;break
			if not usable:warnings[str(item.id)+":front"]="Table service sides blocked: staff will wait until you move the wall"
		elif str(item.kind)=="bin":
			var usable=false
			for direction in DIRECTIONS:
				var side:Vector2i=cell+direction
				if side.x>=1 and is_floor_owned(side) and not layout.cells.has(side) and not _built_edge_blocked(cell,side,walls,null,keys) and reachable.has(side):usable=true;break
			if not usable:warnings[str(item.id)+":sides"]="Bin sides blocked: staff will wait until you clear an adjacent side"
		elif service_kind(item.kind) in ["stove","beverage","sink"]:
			var front:=workface_cell(item)
			if _built_edge_blocked(cell,front,walls,null,keys) or not reachable.has(front):warnings[str(item.id)+":front"]="%s front blocked: staff will wait until you move the wall"%str(item.kind).capitalize()
	return warnings

func wall_placement_warning(axis:String,x:int,z:int,height:String="full",material:String="sage_panels",_actor_positions:Array=[]) -> String:
	var wall:=WallGeometry.make(axis,x,z,height,material);wall["id"]=_next_wall_id
	if _wall_edge_error(wall,owned_parcels)!="":return ""
	var proposed:Array=built_walls.duplicate();proposed.append(wall)
	var layout:=_wall_warning_layout()
	var before:=_wall_operational_warnings(built_walls,layout)
	var after:=_wall_operational_warnings(proposed,layout)
	for key in after:
		if not before.has(key):return str(after[key])
	return ""

func _validate_saved_walls(data:Dictionary,ownership:Array) -> Dictionary:
	if data.has("building_format") and (not _valid_int(data.get("wall_format"),BuildingCodec.PREVIOUS_WALL_FORMAT,BuildingCodec.WALL_FORMAT)):
		return {"ok":false,"error":"Invalid unified building format marker"}
	if BuildingCodec.is_grid_format(int(data.get("wall_format",0))):
		return BuildingCodec.read_walls(data,MAX_WIDTH,MAX_DEPTH,func(cell):return _floor_owned_in(cell,ownership),FLOOR_STYLES)
	var walls:Array[Dictionary]=[]
	var fail_result:Dictionary={"ok":false,"error":"Invalid saved wall or finish data"}
	if int(data.version)>=4 and (not data.has("wall_format") or not data.has("built_walls") or not data.has("floor_style") or not data.has("shell_material")):return fail_result
	if data.has("wall_format") and (not _valid_int(data.wall_format,1,2)):return fail_result
	if int(data.get("wall_format",1))==2 and int(data.version) not in [SAVE_VERSION,SaveContract.LAYOUT_HOLD_VERSION,SaveContract.STORAGE_VERSION]:return fail_result
	if data.has("built_walls") and (not data.built_walls is Array or data.built_walls.size()>(262 if int(data.version)<6 else MAX_WIDTH*(MAX_DEPTH+1)+(MAX_WIDTH+1)*MAX_DEPTH)):return fail_result
	if data.has("built_walls") and not data.has("wall_format"):return fail_result
	var keys:Dictionary={};var wall_ids={};var highest_wall_id=0
	for raw in data.get("built_walls",[]):
		if not WallGeometry.valid_shape(raw,MAX_WIDTH,MAX_DEPTH):return fail_result
		var wall:=WallGeometry.make(str(raw.axis),int(raw.x),int(raw.z),str(raw.height),str(raw.material))
		var sides=WallGeometry.adjacent_cells(wall)
		var shell_key=ShellSegments.edge_key(wall)
		var saved_segments=data.get("shell_segment_products",{})
		if not saved_segments is Dictionary:return fail_result
		var saved_segment=saved_segments.get(shell_key,{})
		if not saved_segment is Dictionary:return fail_result
		var removed=saved_segment.get("removed",false)
		var edge_error="" if (_floor_owned_in(sides[0],ownership) or _floor_owned_in(sides[1],ownership)) and (shell_key=="" or removed) else "Invalid wall edge"
		# Preserve historical doorway overlays and player walls on the former
		# starter gap. The latter replace, rather than overlap, the default edge.
		var legacy_overlay=(wall.axis=="z" and int(wall.x)==0 and int(wall.z)==5) or Footprint.is_extension_wall(wall)
		if (edge_error!="" and not legacy_overlay) or keys.has(WallGeometry.key_of(wall)):return fail_result
		var id=int(raw.get("id",walls.size()+1))
		if int(data.version)>=5 and not _valid_int(raw.get("id"),1,1000000000):return fail_result
		if wall_ids.has(id):return fail_result
		wall["id"]=id
		for field in ["paid_cost","refund_credit","origin_shell"]:
			if raw.has(field):wall[field]=raw[field]
		wall_ids[id]=true;highest_wall_id=maxi(highest_wall_id,id)
		keys[WallGeometry.key_of(wall)]=true;walls.append(wall)
	var saved_floor=data.get("floor_style","warm_oak")
	var saved_shell=data.get("shell_material","original")
	if saved_floor not in FLOOR_STYLES or (saved_shell!="original" and saved_shell not in WallGeometry.MATERIALS):return fail_result
	var products=_validated_shell_products(data)
	if products.is_empty():return fail_result
	var segments=ShellSegments.from_save(data,walls,products)
	if not segments.ok:return {"ok":false,"error":str(segments.error)}
	var origins={}
	for wall in walls:
		if wall.has("paid_cost")!=wall.has("refund_credit"):return fail_result
		if wall.has("origin_shell"):
			if not wall.origin_shell is String or origins.has(wall.origin_shell):return fail_result
			var original=segments.state.segments.get(wall.origin_shell,{})
			if original.is_empty() or not original.get("removed",false):return fail_result
			for field in ["paid_cost","refund_credit"]:
				if wall.get(field)!=original[field]:return fail_result
			origins[wall.origin_shell]=true
		elif wall.has("paid_cost"):
			if not _valid_int(wall.paid_cost,0,wall_price(wall.height)) or int(wall.paid_cost)!=wall_price(wall.height) or not _valid_int(wall.refund_credit,0,wall_price(wall.height)/2) or int(wall.refund_credit)!=int(wall.paid_cost)/2:return fail_result
		elif wall.material=="original":return fail_result
	var next_id=highest_wall_id+1
	if int(data.version)>=5:
		if not _valid_int(data.get("next_wall_id"),next_id,1000000001):return fail_result
		next_id=int(data.next_wall_id)
	return {"ok":true,"walls":walls,"floor_style":saved_floor,"shell_material":saved_shell,"shell_products":products,"shell_segment_products":segments.state.segments,"next_wall_id":next_id}

func _validated_shell_products(data:Dictionary)->Dictionary:
	var legacy=str(data.get("shell_material","original"))
	if not data.has("shell_products"):
		return OpeningGeometry.initial_shell_products(legacy) if int(data.get("version",0))<=10 else {}
	var raw=data.shell_products
	if not raw is Dictionary or raw.size()!=OpeningGeometry.SHELL_HOSTS.size():return {}
	var result={}
	for key in OpeningGeometry.SHELL_HOSTS:
		if not raw.get(key) is Dictionary:return {}
		var product=raw[key]
		if product.get("height") not in WallGeometry.HEIGHTS:return {}
		if product.get("material")!="original" and product.get("material") not in WallGeometry.MATERIALS:return {}
		var price=int(ShellSegments.LEGACY_PRICES[product.height])*(Footprint.WIDTH if key=="shell:back" else Footprint.DEPTH)
		var legacy_price=int(ShellSegments.LEGACY_PRICES[product.height])*(Footprint.WIDTH if key=="shell:back" else Footprint.LEGACY_DEPTH)
		# Keep the exact amount previously paid; extending the included shell
		# must neither charge the player nor invent refundable value.
		if not _valid_int(product.get("paid_cost"),0,price) or int(product.paid_cost) not in [0,legacy_price,price]:return {}
		result[key]={"height":str(product.height),"material":str(product.material),"paid_cost":int(product.paid_cost)}
	return result

# A saved or previously planned route may predate a station rotation.
func _guest_leg_blocked(start:Vector2,finish:Vector2)->bool:
	var a=Vector2i(start.floor())
	var b=Vector2i(finish.floor())
	if a!=b and _station_tiles.has(b):return true
	if (a-b).abs()==Vector2i.ONE and (_station_tiles.has(Vector2i(a.x,b.y)) or _station_tiles.has(Vector2i(b.x,a.y))):return true
	return segment_blocked(start,finish)

func reroute_guest(guest:Dictionary) -> bool:
	if guest.phase=="checkout_walk":return Checkout._route_to(self,guest,guest.checkout_cell)
	if guest.phase=="leaving" and guest.paid and str(guest.get("settlement_mode","legacy"))=="register" and is_floor_owned(Vector2i(floori(float(guest.x)),floori(float(guest.z)))):
		return Checkout.depart(self,guest)
	# Layout edits may invalidate future legs, but never reset the actor's
	# actual position, meal state, payments or reservation. Route from here.
	if str(guest.phase) not in ["arriving","leaving"] or bool(guest.get("withdrawn",false)):return false
	var position:=Vector2(float(guest.x),float(guest.z))
	var cell:=Vector2i(floori(position.x),floori(position.y))
	var chair:=get_item(int(guest.chair_id))
	if chair.is_empty():return false
	var chair_cell:=Vector2i(int(chair.x),int(chair.z))
	if str(guest.phase)=="leaving" and not is_floor_owned(cell):
		# An already-departing guest keeps its remaining outdoor route. There
		# is no indoor start cell from which to ask for another exit path.
		var route_index=int(guest.route_index)
		if route_index<0 or route_index>=guest.route.size():return false
		var solids=[]
		for item in items:
			solids.append(Rect2(furniture_bounds(item)).grow(.23))
		var previous=position
		for index in range(route_index,guest.route.size()):
			var next:Vector2=guest.route[index]
			if not next.is_finite() or segment_blocked(previous,next):return false
			if absf(next.x-previous.x)>.0001 and absf(next.y-previous.y)>.0001:return false
			# Check the whole remaining body sweep, including just beyond an
			# owned edge; a clear center tile alone can still clip furniture.
			for rect in solids:
				if rect.has_point(previous) or rect.has_point(next):return false
				var corners=[rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)]
				for edge in range(4):
					if Geometry2D.segment_intersects_segment(previous,next,corners[edge],corners[(edge+1)%4])!=null:return false
			previous=next
		return true
	var route:Array[Vector2]=[]
	var best:Dictionary={}
	var best_length:=INF
	if bool(guest.get("dismounting",false)):
		# Preserve the reserved physical step and current continuous position.
		# Rerouting must never turn halfway across the chair or reset its pose.
		if not chair_egress_cells(int(guest.chair_id),int(guest.table_id)).has(guest.egress_cell):return false
		cell=guest.egress_cell
	if is_floor_owned(cell) and _walkable(cell):
		if str(guest.phase)=="arriving":
			for approach in chair_egress_cells(int(guest.chair_id),int(guest.table_id)):
				var path:=Checkout.path(self,cell,approach)
				if path.is_empty():continue
				var candidate:Array[Vector2]=[]
				for step in path:candidate.append(cell_center(step))
				candidate.append(cell_center(chair_cell))
				var length:=_route_length(position,candidate)
				if length<best_length:best_length=length;route=candidate;best={"approach":approach}
		else:
			for entry in boundary_entries():
				var path:=Checkout.path(self,cell,entry.cell)
				if path.is_empty():continue
				var candidate:Array[Vector2]=[]
				for step in path:candidate.append(cell_center(step))
				candidate.append_array(_exterior_approach(entry,false,departure_target_z(guest)))
				var length:=_route_length(position,candidate)
				if length<best_length:best_length=length;route=candidate;best=entry
	elif cell==chair_cell and str(guest.phase)=="leaving":
		_begin_departure(guest)
		return not bool(guest.departure_blocked)
	elif not is_floor_owned(cell) and str(guest.phase)=="arriving":
		# Replan from the actual west corridor only. Other exterior positions
		# cannot invent access through a back edge or an unpurchased plot.
		if not _public_exterior_cell(cell):return false
		var prefix:Array[Vector2]=[Vector2(ARRIVAL_LANE_X,position.y)]
		var access:=guest_access_for(int(guest.chair_id),true,prefix[-1],12.5,int(guest.table_id))
		if not access.is_empty():
			route=prefix;route.append_array(access.route);best=access
	if route.is_empty():return false
	# Do not accept any newly constructed shortcut through a wall at corners.
	var previous:=position
	for point in route:
		if segment_blocked(previous,point):return false
		previous=point
	guest.route=route;guest.route_index=0;guest.departure_blocked=false;guest.waiting=false
	if best.has("entry_cell"):
		guest.entry_cell=best.entry_cell;guest.entry_direction=best.entry_direction;guest.entry_outside=best.entry_outside
	elif best.has("cell"):
		guest.entry_cell=best.cell;guest.entry_direction=best.direction;guest.entry_outside=best.outside
	if best.has("approach"):guest.service_cell=best.approach
	return true

# Hosted doors/windows. Stable wall IDs survive moving a wall; apertures are
# derived from the host, never saved as independent floating floor furniture.
func wall_hosts()->Array[Dictionary]:return OpeningGeometry.installed_hosts(built_walls)
func collision_wall_hosts()->Array[Dictionary]:return wall_hosts()
func get_wall_host(host_id:String)->Dictionary:
	return OpeningGeometry.resolve_installed(host_id,built_walls)

func selectable_wall_hosts()->Array[Dictionary]:return wall_hosts()
func get_wall_attachment(id:int)->Dictionary:
	for attachment in wall_attachments:
		if int(attachment.id)==id:return attachment
	return {}
func attachments_for_wall(wall_id:String)->Array[Dictionary]:
	var result:Array[Dictionary]=[]
	for attachment in wall_attachments:
		if attachment.wall_ids.has(wall_id):result.append(attachment)
	return result

func wall_openings()->Array[Dictionary]:
	return WallCollision.resolved_apertures(built_walls,wall_attachments)
func attachment_price(kind:String)->int:return int(OpeningGeometry.PRICES.get(kind,-1))
func _attachment_layout_error(walls:Array,attachments:Array,_products=null,_segments=null)->String:
	return WallSupportValidation.error(walls,attachments)

func _opening_body_error(walls:Array,attachments:Array,actors:Array)->String:
	if actors.is_empty():return ""
	var collision:=WallCollision.new(OpeningGeometry.installed_hosts(walls),walls,attachments)
	for point in actors:
		if collision.touches_body(point):return "An actor is crossing this opening · wait until the doorway is clear"
	return ""
func _attachment_change_error(proposed:Array,actor_positions:Array)->String:
	var reason=_attachment_layout_error(built_walls,proposed)
	if reason!="":return reason
	if _preserves_existing_doorways(proposed):return ""
	reason=_opening_body_error(built_walls,proposed,_wall_actor_list(actor_positions))
	if reason!="":return reason
	# A logical table/seat pair must remain physically mounted together.
	if dining_sets.is_empty():return ""
	var by_id:=FurnitureMotion.first_by_id(items)
	var proposed_edges:Variant=WallReachability.direct_edge_snapshot(built_walls,proposed)
	var current_edges:Variant=null
	var checked_current:=false
	for group in dining_sets:
		var table:Dictionary=by_id.get(int(group.table_id),{})
		var seat:Dictionary=by_id.get(int(group.seat_id),{})
		if table.is_empty() or seat.is_empty():continue
		var a=Vector2i(int(table.x),int(table.z));var b=Vector2i(int(seat.x),int(seat.z))
		if not _built_edge_blocked(a,b,built_walls,proposed,proposed_edges):continue
		if not checked_current:
			current_edges=WallReachability.direct_edge_snapshot(built_walls,wall_attachments)
			checked_current=true
		if not _built_edge_blocked(a,b,built_walls,null,current_edges):return "A wall cannot split a table set"
	return ""

func _preserves_existing_doorways(proposed:Array)->bool:
	if not wall_attachments.any(func(row):return row.kind=="door"):return true
	var by_support:Dictionary={}
	for candidate in proposed:
		if candidate.kind!="door":continue
		var key=_doorway_support_key(candidate)
		if key==null:return _preserves_existing_doorways_direct(proposed)
		if not by_support.has(key):by_support[key]={}
		var offset:=float(candidate.offset)
		if offset==0.0:offset=0.0 # Treat -0.0 and +0.0 as the original equality did.
		var widths:Dictionary=by_support[key]
		var width:=float(candidate.width)
		if not widths.has(offset) or width>float(widths[offset]):widths[offset]=width
	for existing in wall_attachments:
		if existing.kind!="door":continue
		var key=_doorway_support_key(existing)
		if key==null:return _preserves_existing_doorways_direct(proposed)
		var offset:=float(existing.offset)
		if offset==0.0:offset=0.0
		var widths:Dictionary=by_support.get(key,{})
		if not widths.has(offset) or float(widths[offset])<float(existing.width):return false
	return true

static func _doorway_support_key(row:Dictionary)->Variant:
	var ids=row.get("wall_ids")
	var offset=row.get("offset")
	var width=row.get("width")
	if not ids is Array or ids.size()>18 or not (offset is int or offset is float) or not (width is int or width is float):return null
	if not is_finite(float(offset)) or not is_finite(float(width)):return null
	for id in ids:
		if not id is String:return null
	# Structured encoding keeps support order and avoids ambiguous separators.
	return JSON.stringify(ids)

func _preserves_existing_doorways_direct(proposed:Array)->bool:
	for existing in wall_attachments:
		if existing.kind!="door":continue
		var retained=false
		for candidate in proposed:
			if candidate.kind=="door" and candidate.wall_ids==existing.wall_ids and float(candidate.offset)==float(existing.offset) and float(candidate.width)>=float(existing.width):
				retained=true;break
		if not retained:return false
	return true
func can_place_wall_attachment(kind:String,host_id:String,offset:float,actor_positions:Array=[])->bool:
	last_error=""
	if attachment_price(kind)<0:return _fail("Choose a door or window")
	var attachment={"id":_next_attachment_id,"kind":kind,"wall_ids":get_wall_host(host_id).get("wall_ids",[]),"offset":offset,"width":float(OpeningGeometry.WIDTHS[kind]),"paid_cost":attachment_price(kind)}
	var proposed=wall_attachments.duplicate(true);proposed.append(attachment)
	var reason=_attachment_change_error(proposed,actor_positions)
	return true if reason=="" else _fail(reason)
func place_wall_attachment(kind:String,host_id:String,offset:float,actor_positions:Array=[])->bool:
	if not can_place_wall_attachment(kind,host_id,offset,actor_positions):return false
	var cost=attachment_price(kind)
	if coins<cost:return _fail("Not enough coins · %s needs %s"%[kind,Money.amount(cost)])
	wall_attachments.append({"id":_next_attachment_id,"kind":kind,"wall_ids":get_wall_host(host_id).get("wall_ids",[]),"offset":offset,"width":float(OpeningGeometry.WIDTHS[kind]),"paid_cost":cost})
	record_decoration_build_purchase("opening",_next_attachment_id,cost)
	_next_attachment_id+=1;coins-=cost;last_error="";last_event="Attached %s · −%s coins"%[kind,Money.amount(cost)];_notify();return true
func can_move_wall_attachment(id:int,host_id:String,offset:float,actor_positions:Array=[])->bool:
	last_error=""
	if get_wall_attachment(id).is_empty():return _fail("Select an attached door or window first")
	var proposed=wall_attachments.duplicate(true)
	for attachment in proposed:
		if int(attachment.id)==id:attachment.wall_ids=get_wall_host(host_id).get("wall_ids",[]);attachment.offset=offset
	var reason=_attachment_change_error(proposed,actor_positions)
	return true if reason=="" else _fail(reason)
func move_wall_attachment(id:int,host_id:String,offset:float,actor_positions:Array=[])->bool:
	if not can_move_wall_attachment(id,host_id,offset,actor_positions):return false
	var attachment=get_wall_attachment(id);attachment.wall_ids=get_wall_host(host_id).get("wall_ids",[]);attachment.offset=offset
	last_error="";last_event="Moved %s · old wall restored"%attachment.kind;_notify();return true
func can_remove_wall_attachment(id:int,actor_positions:Array=[])->bool:
	last_error=""
	if get_wall_attachment(id).is_empty():return _fail("Select an attached door or window first")
	var proposed=[]
	for attachment in wall_attachments:
		if int(attachment.id)!=id:proposed.append(attachment)
	var reason=_attachment_change_error(proposed,actor_positions)
	return true if reason=="" else _fail(reason)
func remove_wall_attachment(id:int,actor_positions:Array=[],refund=true)->bool:
	if not can_remove_wall_attachment(id,actor_positions):return false
	var attachment=get_wall_attachment(id);var amount=wall_attachment_refund(id) if refund else 0
	decoration_build_purchases.erase("opening:"+str(id))
	var kind=str(attachment.kind);wall_attachments.erase(attachment);coins+=amount
	last_error="";last_event="Removed %s · wall restored · +%s coins"%[kind,Money.amount(amount)];_notify();return true
func host_for_attachment_width(host_id:String,width:float)->Dictionary:
	var host=get_wall_host(host_id)
	if host.is_empty() or host.a.distance_to(host.b)+.00001>=width:return host
	var candidates=[]
	for wall in built_walls:
		var unit=OpeningGeometry.wall_host(wall)
		if OpeningGeometry.collinear(host,unit):candidates.append(unit)
	candidates.sort_custom(func(a,b):return OpeningGeometry.axis_value(a.a,a.axis)<OpeningGeometry.axis_value(b.a,b.axis))
	for first in candidates.size():
		var ids=[]
		for last in range(first,candidates.size()):
			ids.append(candidates[last].host_id)
			var span=OpeningGeometry.resolve_ids(ids,built_walls)
			if span.is_empty():break
			if ids.has(host_id) and span.a.distance_to(span.b)+.00001>=width:return span
	return {}

func _validate_saved_attachments(data:Dictionary,walls:Array)->Dictionary:
	if BuildingCodec.is_grid_format(int(data.get("wall_format",0))):return BuildingCodec.read_openings(data,walls)
	if int(data.version)<5:
		var legacy=OpeningGeometry.initial_attachments();legacy[0].width=Footprint.LEGACY_DOOR_WIDTH
		return {"ok":true,"attachments":legacy,"next_attachment_id":2}
	var bad={"ok":false,"error":"Invalid hosted door/window data"}
	if not _valid_int(data.get("wall_attachment_format"),1,1) or not data.get("wall_attachments") is Array or data.wall_attachments.size()>300:return bad
	var attachments:Array[Dictionary]=[];var ids={};var highest=0
	for raw in data.wall_attachments:
		if not raw is Dictionary or not _valid_int(raw.get("id"),1,1000000000) or ids.has(int(raw.id)):return bad
		if raw.get("kind") not in OpeningGeometry.PRICES or not raw.get("host_id") is String or raw.host_id.length()>80:return bad
		var width=raw.get("width");var offset=raw.get("offset")
		if not (width is int or width is float) or not (offset is int or offset is float) or not is_finite(float(width)) or not is_finite(float(offset)):return bad
		if not is_equal_approx(float(width),float(OpeningGeometry.WIDTHS[raw.kind])) and not (raw.kind=="door" and (is_equal_approx(float(width),.76) or is_equal_approx(float(width),Footprint.LEGACY_DOOR_WIDTH) or is_equal_approx(float(width),Footprint.DOOR_WIDTH))):return bad
		if not _valid_int(raw.get("paid_cost"),0,int(OpeningGeometry.PRICES[raw.kind])) or int(raw.paid_cost) not in [0,int(OpeningGeometry.PRICES[raw.kind])]:return bad
		attachments.append({"id":int(raw.id),"kind":str(raw.kind),"host_id":str(raw.host_id),"offset":float(offset),"width":float(width),"paid_cost":int(raw.paid_cost)})
		ids[int(raw.id)]=true;highest=maxi(highest,int(raw.id))
	if not _valid_int(data.get("next_attachment_id"),highest+1,1000000001):return bad
	var products=_validated_shell_products(data)
	if products.is_empty():return bad
	var segments=ShellSegments.from_save(data,walls,products)
	if not segments.ok:return {"ok":false,"error":str(segments.error)}
	var reason=ShellSegments.support_error(segments.state,walls,attachments)
	if reason!="":return {"ok":false,"error":reason}
	return {"ok":true,"attachments":attachments,"next_attachment_id":int(data.next_attachment_id)}

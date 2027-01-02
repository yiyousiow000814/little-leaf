extends "res://terrain/stream_quality.gd"
const StationSurvey=preload("res://terrain/stations/trim.gd")
const Sakura=preload("res://terrain/sakura_stop/replace.gd")
# Wheat Hill batch 2, author-owned scopes only. Global resource preflight is
# immutable; near A12/A16 geometry readiness is a separate per-job snapshot.
const A08=preload("res://terrain/places/a08_houses.gd")
const A08Legacy=preload("res://terrain/places/a08_legacy.gd")
const A12Fixtures=preload("res://terrain/places/a12_fixtures.gd")
const MaiJoint=preload("res://terrain/places/mai_joint_snapshot.gd")
const MaiJointAtlas=preload("res://terrain/places/mai_joint_atlas.gd")
# Filled only with the manifest SHA of a verified native offline bake.
const MAI_JOINT_MANIFEST_SHA256="88e5fe5e0919c55f797432735021c84104090193837934e83bf33cada10759a5"
const MAI_PAVING_SHA256="6a39857fd7a26b9e2c1306598ab09c09cf2f642d08a04a8fcb4e72b974e51467"
var mai_batch2_paving=preload("res://terrain/places/maiqiu_batch2_paving.gd").new()
var mai_joint_snapshot=MaiJoint.new()
var direct_a08:Node3D
var a08_ready_ids:Dictionary={}
var a08_legacy_masks:Dictionary={}
var mai_batch2_install_ready:=false
# These state fields are published only by the scene thread under `lock`.
# The reader captures them together with its work key; it never reads a Node.
var mai_batch2_pair_ready:=false
var mai_batch2_generation:=0
var mai_batch2_requests:Dictionary={}
# A rejected ready source key remains held for this world instance. Legacy
# ground replay when the exact pair is not mounted is still allowed. The
# mixed 11067/11096 craft owner is immutable once batch preflight passes.
var mai_batch2_failed_keys:Dictionary={}
## Static world exteriors. All coordinates are in the terrain's metre frame.
## Each stream belongs to its district. atlas.bin holds offsets and far LODs.
const ATLAS := "res://terrain/places/atlas.bin"
# Keep faces in input order. Smaller bounds let the frustum and individual
# shadow cascades reject hidden portions of a street without rebuilding it.
const FULL_BATCH := 36 * 52000 # three Vector3 positions per triangle
var upload_limit := FULL_BATCH
const CELL_METRES := [HOUSE_DETAIL, 425., 115., 365.]
const TREES = preload("res://look/grove_town.gd")
const CROPS = preload("res://wheat/crops.gd")
const SHOP_DOOR = preload("res://terrain/places/station_door.gd")
const FINISHES = {"Walls":0,"Stone":1,"Timber":2,"Roofs":3,"Pane5":4}
var shop_joinery=SHOP_DOOR.new()
var legacy_boats = preload("res://terrain/boats/legacy.gd").new()
var record_finish:Callable
var finishes=preload("res://terrain/places/station_finish.gd").new()
var shop_start := 0
const SHELL_PAINT=preload("res://town/shell_paint.gd")
var west_trim := -1
var water_slot := -1
var antler_slot := -1
var water_parts := {} # Worker only. Use the baked section, not the paint colour.
var atlas_crowns := false
var shop_skin=preload("res://terrain/places/station_skin.gd").new()
var rail_platforms = preload("res://terrain/places/entries.gd").new()
var station_outside = preload("res://terrain/places/entries.gd").new()
var station_detail = preload("res://terrain/places/station_detail.gd").new()
var lamp_shifts = preload("res://terrain/places/lamp_shifts.gd").new()
var power_roofs := preload("res://terrain/power/roofs/cut.gd").new()
var solar_city := preload("res://terrain/power/solar/city.gd").new()
var signals := preload("res://terrain/signals/controller.gd").new()
var signal_moves = preload("res://terrain/places/signal_moves.gd").new()
var hand_lane=preload("res://terrain/hand/lane.gd").new()
var luoyu_lane=preload("res://terrain/hand/lane.gd").new()
var bridge_lane=preload("res://terrain/hand/lane.gd").new()
var fleet=preload("res://terrain/fleet/road.gd").new()
var snow_cars=preload("res://terrain/places/snowgate_cars.gd").new()
const GRANARY=preload("res://terrain/places/nanmai_shop.gd")
const FERRY_SHOP=preload("res://terrain/places/ferry_shop.gd")
var ferry_slot:int
var lake_slot:int
var tea_slot:int
var textile_slot:int
var granary_slot:int
var villages=preload("res://terrain/places/village_survey.gd").new()
var snow_cladding=preload("res://terrain/hand/snowgate.gd").new()
var city_courses=preload("res://terrain/hand/city_courses.gd").new()
var craft=preload("res://terrain/hand/section.gd").new()
var village_wear = preload("res://terrain/places/wear.gd").new()
var diner = preload("res://terrain/places/restaurant864.gd").new()
var jambs = preload("res://terrain/places/jambs.gd").new()
const Terminal=preload("res://terrain/places/terminal91.gd")
var terminal_slot:=-1
var vault_slot:=-1
var pane_slot:=-1
var wheat_porch:=-1
var shop_panes:=-1
var chart_slot:=-1
var mai_paving:=-1
var sail_slot:=-1
var sail_phase:=0.
var island=preload("res://shell/connected.gd").new()
var mill_detail = preload("res://terrain/places/mill_detail.gd").new()
var sylvan = preload("res://terrain/places/sylvan.gd").new()
var entries = preload("res://terrain/places/entries.gd").new()
const Inn=preload("res://terrain/places/onsen_inn.gd")
var bores = preload("res://terrain/tunnels/district.gd").new()
var westbay = preload("res://terrain/places/westbay.gd").new()
var terrace_fix = preload("res://terrain/terraces/grade.gd").new()
var corridors = preload("res://terrain/places/entries.gd").new()
var star_open = preload("res://terrain/places/entries.gd").new()
var star_fronts = preload("res://terrain/places/entries.gd").new()
var cloud_entries = preload("res://terrain/places/entries.gd").new()
var crane_corners = preload("res://terrain/places/entries.gd").new()
var tramhalls = preload("res://terrain/places/entries.gd").new()
var flight_clearance = preload("res://terrain/places/entries.gd").new()
var answered_steps = preload("res://terrain/places/entries.gd").new()
var tree_rim = preload("res://terrain/places/entries.gd").new()
var forest_decks = preload("res://terrain/places/entries.gd").new()
var forest_wells = preload("res://terrain/places/entries.gd").new()
var forest_landings = preload("res://terrain/places/entries.gd").new()
var passages = preload("res://terrain/places/entries.gd").new()
var cars_fix = preload("res://terrain/places/cars_fix.gd").new()
var street_fix = preload("res://terrain/places/street_fix.gd").new()
var b21_crossings = preload("res://terrain/places/b21_crossings.gd").new()
var b21_grates = preload("res://terrain/places/b21_crossings.gd").new("res://terrain/places/b21_grates.bin")
var b14_star_tables = preload("res://terrain/places/b21_crossings.gd").new("res://terrain/places/b14_star_tables.bin")
var tram_grade = preload("res://terrain/places/street_fix.gd").new(true, "tram_grade")
var east_slope = preload("res://terrain/places/east_slope.gd").new()
var bend_shops = preload("res://terrain/places/bend_shop.gd").new()
var stone_lane = preload("res://terrain/places/street_stone.gd").new()
var station_lane = preload("res://terrain/places/street_fix.gd").new(false,"station_lane")
var park48 = preload("res://terrain/places/park48.gd").new()
var pier = preload("res://terrain/places/pier.gd").new()
var stoops = preload("res://terrain/places/stoops.gd").new()
var forecourts = preload("res://terrain/places/entries.gd").new()
var tree_models = TREES.new()
var tree_cache := {}
# Worker-owned. Each river canopy belongs to its actual branch, even if
# adjacent foliage and the trunk are streamed in different chunks.
var maple_layers := {}
var maple_tips := {}
var maple_matches := {}

var crops = CROPS.new()
var paths: Array
var chimneys = preload("res://town/plume.gd").new()
var districts := {}
var regions := {}
var cells := []
var active := {}
var wanted := {}
var materials := []
var b20_shell: ShaderMaterial
var station_exteriors := {}
var homes = preload("res://town/homes/homes.gd").new()
var kasa_roads = preload("res://terrain/places/kasa_roads.gd").new()
var snow_lane = preload("res://terrain/places/snow_lane.gd").new()
var snow_paint = preload("res://terrain/places/snow_paint.gd").new()
var verges = preload("res://terrain/places/verge_paint.gd").new()
var city_marks: Node3D
var food_signs:=false
var reader := Thread.new()
var lock := Mutex.new()
var wake := Semaphore.new()
var work := []
var results := []
var uploading := []
var busy := -2147483648
var finished := false
var replaced_shed := {}
# Use the actual village shells, including replacement windows and shifted doorways.
# Keep the far key so shadow and collision policy still follows the active distance.
var facades := {}
var record_lamps: Callable
var record_entries: Callable
var porch=preload("res://terrain/places/porch.gd").new()
var survey=StationSurvey.enabled()

# The village still uses its old sealed shed in standalone previews. Only
# the full world has the replacement with a working door and an interior.
func locate_shed():
	if not ResourceLoader.exists("res://terrain/outland/main.gd"):return
	var source="res://wheat/nanmai/"
	if not FileAccess.file_exists(source+"homes.bin"):return
	var rows=JSON.parse_string(FileAccess.get_file_as_string(source+"village.json")).homes
	var fp=FileAccess.open(source+"homes.bin",FileAccess.READ)
	for i in 1+3*rows.size():
		if i%3==1 and rows[(i-1)/3][0].ends_with("#13642"):
			replaced_shed[fp.get_position()]=true
		fp.get_32()
		var length=fp.get_32()
		fp.seek(fp.get_position()+length)

func _ready():
	rail_platforms.load_bank("res://terrain/places/platforms.bin")
	rail_platforms.load_bank("res://terrain/places/platforms_out.bin")
	rail_platforms.load_bank("res://terrain/places/ground48.bin")
	station_outside.load_bank("res://terrain/places/station_outside.bin")
	locate_shed()
	entries.load_bank("res://terrain/places/yard_fix.bin")
	entries.load_bank("res://terrain/places/beacon_grade.bin")
	entries.load_bank("res://terrain/places/library.bin")
	passages.load_bank("res://terrain/places/passage.bin")
	corridors.load_bank("res://terrain/places/corridors.bin")
	corridors.load_bank("res://terrain/places/star_sills.bin")
	corridors.load_bank("res://terrain/places/star_roof_tanks.bin")
	corridors.load_bank("res://terrain/places/harbour_shafts.bin")
	corridors.load_bank("res://terrain/places/oasis_mouths.bin")
	star_open.load_bank("res://terrain/places/star_open.bin")
	star_fronts.load_bank("res://terrain/places/star_fronts.bin")
	cloud_entries.load_bank("res://terrain/places/cloud_entries.bin")
	flight_clearance.load_bank("res://terrain/places/flight_clearance.bin")
	answered_steps.load_bank("res://terrain/places/answered_steps.bin")
	answered_steps.load_bank("res://terrain/places/qiao_walls.bin")
	flight_clearance.load_bank("res://terrain/places/clearance19.bin")
	flight_clearance.load_bank("res://terrain/places/crane_flights.bin")
	crane_corners.load_bank("res://terrain/places/crane_corners.bin")
	tramhalls.load_bank("res://terrain/places/tramhalls/shell.bin")
	tree_rim.load_bank("res://terrain/places/sylvan_rim.bin")
	forest_decks.load_bank("res://terrain/places/sylvan_decks.bin")
	forest_wells.load_bank("res://terrain/places/sylvan_wells.bin")
	forest_landings.load_bank("res://terrain/places/sylvan_landings.bin")
	forest_landings.load_bank("res://terrain/places/maple_aisles.bin")
	forest_landings.load_bank("res://terrain/places/village_caps.bin")
	forecourts.load_bank("res://terrain/places/village_sills.bin")
	forecourts.load_bank("res://terrain/places/forecourts.bin")
	forecourts.load_bank("res://terrain/places/winter_links.bin")
	forest_wells.load_bank("res://terrain/places/maple_halls.bin")
	var fp = FileAccess.open("res://terrain/places/index.bin", FileAccess.READ)
	var index = JSON.parse_string(block(fp).get_string_from_utf8())
	paths = index[0]
	for name_key in index[1]:
		var district = index[1][name_key]
		var origin = district[0]
		var size = district[1]
		var region = Rect2(origin[0], origin[1], size[0], size[1])
		regions[name_key] = region
		var path = "res://terrain/places/skyline/%s.bin" % name_key
		if FileAccess.file_exists(path):
			var source = FileAccess.open(path, FileAccess.READ)
			var offsets = JSON.parse_string(block(source).get_string_from_utf8())
			var base = source.get_position()
			for key in offsets:
				# Negative entries contain individual hand-built scenes, kept live.
				if int(offsets[key]) >= 0:
					facades[int(key)] = [path, base + int(offsets[key])]
		var start = cells.size()
		for row in district[4]:
			var box = AABB(Vector3(row[0], row[1], row[2]), Vector3(row[3], row[4], row[5]))
			# The station mesh also carries the apron, platform and footbridge.
			# Include these in the streaming and walker broad phase.
			if name_key=="oldcity" and int(row[6])==0 and box.has_point(Terminal.ORIGIN+Vector3.UP*11.):
				box=box.merge(Terminal.FOOTPRINT)
			if name_key=="westbay":box = box.grow(10.)
			cells.append([box, int(row[6]), int(row[7]), int(row[8]), int(row[9]), int(row[10])])
		districts[name_key] = [region, start, cells.size()]
	var shell_paint = preload("res://town/shell_paint.gd")
	materials.append(shell_paint.make(Color(.565,.565,.575),.87))
	materials.append(shell_paint.make(Color(.86,.96,1.,.39),.24))
	var skyline = ShaderMaterial.new()
	skyline.shader = preload("res://terrain/places/distant.gdshader")
	materials.append(skyline)
	var plaster = ShaderMaterial.new()
	plaster.shader = preload("res://terrain/places/mill.gdshader")
	materials.append(plaster)
	# Keep the three city material IDs in sync with places.py. The remaining
	# districts retain their original paint, glass, skyline and plaster IDs.
	materials.append(materials[0].duplicate())
	for shader in [preload("res://town/star_wash.gdshader"), preload("res://town/star_glass.gdshader")]:
		var city = ShaderMaterial.new()
		city.shader = shader
		materials.append(city)
	var lift = FileAccess.open("res://terrain/places/star_lift.bin",FileAccess.READ)
	var spans = JSON.parse_string(lift.get_buffer(lift.get_32()).get_string_from_utf8())
	for key in spans:
		if spans[key].size() == 4:
			var source = "town/star/houses%02d.bin" % int(spans[key][3])
			if not station_exteriors.has(source):station_exteriors[source] = {}
			station_exteriors[source][int(key)] = true
	# Balcony barriers and retail doors are clear glass, never luminous rooms.
	var clear = StandardMaterial3D.new()
	clear.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	clear.cull_mode = BaseMaterial3D.CULL_DISABLED
	clear.albedo_color = Color(.68,.854,.952,.31)
	clear.roughness = .26
	shop_panes=materials.size()
	materials.append(clear)
	sylvan.reserve(materials)
	shop_start = materials.size()
	for i in 8:
		if i==4:
			materials.append(materials[1])
			continue
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://terrain/places/station_finish.gdshader")
		paint.set_shader_parameter("finish",2 if i==7 else i)
		paint.set_shader_parameter("maps",finishes.maps)
		materials.append(paint)
	kasa_roads.reserve(materials,get_parent())
	snow_lane.reserve(materials)
	west_trim=materials.size()
	materials.append(materials[0])
	var world=get_parent()
	food_signs=bool(world.get("graded"))
	if world.get("connected") and world.get("mats"):
		water_slot=materials.size()
		materials.append(world.mats[1])
	verges.reserve(materials,world)
	wheat_porch=materials.size()
	materials.append(shell_paint.make(Color(.85,.85,.85),.87,Color("ffca83")))
	antler_slot=materials.size()
	materials.append(shell_paint.make(Color(.565,.565,.575),.87,Color("ffc27a")))
	craft.reserve(materials)
	snow_cladding.reserve(materials,craft.maps)
	villages.reserve(materials,craft.maps)
	city_courses.reserve(materials,craft.maps)
	ferry_slot=materials.size()
	for kind in 3:
		var ferry_finish=ShaderMaterial.new()
		ferry_finish.shader=preload("res://terrain/places/ferry_finish.gdshader")
		ferry_finish.set_shader_parameter("kind",kind)
		materials.append(ferry_finish)
	lake_slot=materials.size()
	var siding=ShaderMaterial.new()
	siding.shader=preload("res://terrain/places/lake_board.gdshader")
	materials.append(siding)
	tea_slot=materials.size()
	var limestone=ShaderMaterial.new()
	limestone.shader=preload("res://terrain/places/bridge_tea.gdshader")
	materials.append(limestone)
	materials.append(shell_paint.make(Color.WHITE,.8,Color("ffbc65")))
	textile_slot=materials.size()
	materials.append(shell_paint.make(Color(.96,.95,.94),.89))
	granary_slot=materials.size()
	var grain=ShaderMaterial.new()
	grain.shader=preload("res://terrain/places/nanmai_shop.gdshader")
	materials.append(grain)
	var meadow=ShaderMaterial.new()
	meadow.shader=preload("res://terrain/places/nanmai_meadow.gdshader")
	materials.append(meadow)
	vault_slot=materials.size()
	var vault=ShaderMaterial.new()
	vault.shader=preload("res://terrain/places/terminal91_glass.gdshader")
	materials.append(vault)
	pane_slot=materials.size()
	var windows=materials[0].duplicate()
	windows.set_shader_parameter("storm_windows",true)
	materials.append(windows)
	sail_slot=materials.size()
	var canvas=ShaderMaterial.new()
	canvas.shader=preload("res://terrain/weather/mill_canvas.gdshader")
	materials.append(canvas)
	hand_lane.reserve(materials)
	luoyu_lane.reserve(materials,materials[hand_lane.slot])
	bridge_lane.bind_surface(materials,"lane21.bin",preload("res://terrain/hand/bridge_lane.gdshader"),{
		"aggregate":materials[hand_lane.slot].get_shader_parameter("aggregate"),
		"chips":materials[luoyu_lane.slot].get_shader_parameter("chips")})
	homes.reserve(materials)
	stone_lane.reserve(materials,finishes.maps)
	terminal_slot=materials.size()
	var terminal=ShaderMaterial.new()
	terminal.shader=preload("res://terrain/places/terminal91.gdshader")
	materials.append(terminal)
	Terminal.signboard(self)
	# A11. Batch the village stone, painted walls and joinery together.
	chart_slot=materials.size()
	var chart:=ShaderMaterial.new()
	chart.shader=preload("res://terrain/places/mai_colour.gdshader")
	chart.set_shader_parameter("life_maps",finishes.maps)
	chart.set_shader_parameter("life",1 if quality.number("scenery","ground")>0 else -1)
	materials.append(chart)
	mai_paving=materials.size()
	var paving:=ShaderMaterial.new()
	paving.shader=preload("res://terrain/places/mai_surface.gdshader")
	materials.append(paving)
	bores.reserve(materials)
	shop_quality()
	quality.changed.connect(shop_quality)
	add_child(crops)
	add_child(signals)
	island.prepare()
	add_child(island)
	# World created the batch coordinator before adding Places. Preflight all
	# supplied resources before Rooms/Entries initialize their ownership maps.
	var batch2=get_parent().get("mai_batch2")
	if is_instance_valid(batch2):
		mai_joint_snapshot.prepare(MAI_JOINT_MANIFEST_SHA256)
		a08_ready_ids=A08.ready_snapshot()
		if a08_ready_ids.size()==A08.POSES.size():a08_legacy_masks=A08Legacy.prepare(a08_ready_ids)
		mai_batch2_install_ready=batch2.install_preflight(self)
	if mai_batch2_install_ready:
		direct_a08=A08.new()
		add_child(direct_a08)
	else:
		# Never hide original owners where any authored dependency is absent.
		a08_ready_ids={}
		a08_legacy_masks={}
	a08_ready_ids.make_read_only()
	a08_legacy_masks.make_read_only()
	reader.start(_worker)

# Called by the source coordinator during immutable install preflight, not
# by the decoder or by a per-frame resource probe. All eleven houses must
# be available because the combined pavement bank includes their courtyard cuts.
func mai_batch2_sources_valid()->bool:
	if not mai_batch2_paving.valid or not mai_joint_snapshot.valid:return false
	var atlas_guard:=MaiJointAtlas.verify(paths,cells,districts,facades,ATLAS)
	if not atlas_guard.ok:
		push_warning("Maiqiu authored atlas HOLD: "+str(atlas_guard.reason))
		return false
	if not villages.mai_author_parking_ready():return false
	if FileAccess.get_sha256("res://terrain/places/maiqiu_batch2_paving.bin")!=MAI_PAVING_SHA256:return false
	# Covered prior fixtures and corridor lineages are validated by offline
	# snapshot preflight. The uncovered paving adapter retains its own hash.
	if A08.POSES.size()!=11 or a08_ready_ids.size()!=11 or a08_legacy_masks.size()!=8:return false
	for id in A08.POSES:
		if not a08_ready_ids.has(id):return false
	return true

func shop_quality(_keys=[]):
	# Only change the packing of newly decoded data. Replacing resident
	# surfaces would stall a live quality switch and reset the moving doors.
	lock.lock()
	upload_limit = 36 * 2048 if int(quality.number("scenery","ground")) < 2 else FULL_BATCH
	lock.unlock()
	craft.material.set_shader_parameter("detail",int(quality.number("scenery","ground")))
	materials[hand_lane.slot].set_shader_parameter("detail",int(quality.number("scenery","ground")))
	materials[luoyu_lane.slot].set_shader_parameter("detail",int(quality.number("scenery","ground")))
	materials[bridge_lane.slot].set_shader_parameter("detail",int(quality.number("scenery","ground")))
	for i in [0,1,2,3,5,6,7]:materials[shop_start+i].set_shader_parameter("detail",int(quality.number("scenery","ground")))
	for coat in materials:
		if coat is ShaderMaterial and coat.shader==SHELL_PAINT.SHELL:
			coat.set_shader_parameter("life_maps",finishes.maps)
			coat.set_shader_parameter("life",1 if quality.number("scenery","ground")>0 else -1)
	if b20_shell:
		b20_shell.set_shader_parameter("life_maps",finishes.maps)
		b20_shell.set_shader_parameter("life",materials[0].get_shader_parameter("life"))

func _exit_tree():
	if reader.is_started():
		lock.lock()
		finished = true
		lock.unlock()
		wake.post()
		reader.wait_to_finish()
	work.clear()
	results.clear()
	if not uploading.is_empty():
		uploading[2].free()
		uploading.clear()
	TREES.Cards.release()

static func block(fp):
	var size = fp.get_32()
	var packed = fp.get_32()
	var raw = fp.get_buffer(packed).decompress(size, FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size() == size)
	return raw

# A far building cell is keyed by the negative complement of its near cell.
# Keep the previous representation until its replacement is ready.
# The interior stream is faster than the house worker on a cold entry.
# Keep a short list of pending full shells, never count skyline proxies.
var pending_shells := {}

func waiting_at(point: Vector3) -> bool:
	for box in pending_shells.values():
		if box.has_point(point):return true
	return false

# A12/A16 retires only the original Wheat Hill ground/props owner cell kinds.
# Neither other regions nor the globally preflighted A08 near/far home owners
# participate in this dynamic pair generation. Data-only; safe under reader lock.
func _mai_batch2_ground_key(key:int)->bool:
	var region:Array=districts.get("wheat",[])
	return not region.is_empty() and key>=int(region[1]) and key<int(region[2]) and cells[key][1] in [1,2]

# Independently guarded mixed 11067/11096 house craft cell. Do not extend
# the dynamic A12/A16 pair lifetime to house façade streams.
func _mai_batch2_craft_key(key:int)->bool:
	var idx:=key if key>=0 else ~key
	var region:Array=districts.get("wheat",[])
	return not region.is_empty() and idx>=int(region[1]) and idx<int(region[2]) and cells[idx][1]==0 and cells[idx][2]==17481374

# Called under the reader lock. A08 install ownership is immutable.
func _mai_batch2_key_held(key:int)->bool:
	return mai_batch2_failed_keys.has(key) and (mai_batch2_pair_ready or (mai_batch2_install_ready and _mai_batch2_craft_key(key)))

# Keep the physical source pair alive while a relevant result is being decoded
# or uploaded, even if its camera target was just released. Called on scene thread.
func mai_batch2_has_pending()->bool:
	lock.lock()
	var pending:=_mai_batch2_ground_key(busy)
	for key in work:
		if _mai_batch2_ground_key(int(key)):pending=true
	for output in results:
		if _mai_batch2_ground_key(int(output[0])):pending=true
	lock.unlock()
	return pending or (not uploading.is_empty() and _mai_batch2_ground_key(int(uploading[0])))

# Publish the next complete request generation; reject stale decoded data before
# it can reach the scene. This leaves other districts' queue/results untouched.
func _mai_batch2_publish(ready:bool,targets:Dictionary)->bool:
	var next:Dictionary={}
	for key in targets:
		if _mai_batch2_ground_key(int(key)):next[key]=true
	next.make_read_only()
	lock.lock()
	mai_batch2_requests=next
	var changed:=mai_batch2_pair_ready!=ready
	if changed:
		mai_batch2_pair_ready=ready
		mai_batch2_generation+=1
		for i in range(results.size()-1,-1,-1):
			if _mai_batch2_ground_key(int(results[i][0])):results.remove_at(i)
	lock.unlock()
	return changed

# The two source-locked cuts fail before any surrounding result can publish.
# `status` belongs to one decoder job and may be written only on that worker.
func _mai_batch2_cut_lane(source:String,offset:int,meshes:Array,before:int,status:Dictionary)->bool:
	if mai_batch2_paving.apply_lane(source,offset,meshes,before):return true
	status["fault"]="places exact lane source guard %s:%d"%[source,offset]
	return false

func _mai_batch2_cut_late(source:String,offset:int,geometry:Array,status:Dictionary)->bool:
	if mai_batch2_paving.apply_late(source,offset,geometry):return true
	status["fault"]="places exact late source guard %s:%d"%[source,offset]
	return false

# scene thread only: current-generation fault reports are sticky and never
# become a partial rendered stream. Do not eject the already mounted source
# pair above any already-retired neighbouring geometry.
func _mai_batch2_hold_result(key:int,generation:int,reason:String)->void:
	var ground_fault:=generation==mai_batch2_generation and _mai_batch2_ground_key(key)
	var craft_fault:=generation==-1 and mai_batch2_install_ready and _mai_batch2_craft_key(key)
	if not ground_fault and not craft_fault:return
	lock.lock()
	mai_batch2_failed_keys[key]=true
	work.erase(key)
	lock.unlock()
	var batch2=get_parent().get("mai_batch2")
	if is_instance_valid(batch2):batch2.reject_entries(reason)
	else:push_error("Maiqiu batch2 source guard HOLD: "+reason)

func _stream(eye: Vector3):
	if is_instance_valid(direct_a08):direct_a08.follow(eye,get_parent(),scenery_scale,horizon_scale,flight_radius())
	chimneys.focus(self,regions,eye)
	pier.focus(self,eye)
	park48.focus(self,eye)
	snow_cars.focus(self,eye)
	stoops.focus(self,districts,eye)
	var targets := {}
	var air=flight_radius()
	var skyline := 1700. * horizon_scale
	var reach := PackedFloat32Array()
	for metres in CELL_METRES:
		reach.append(metres * scenery_scale)
	var grace := HOUSE_GRACE * scenery_scale
	var point = Vector2(eye.x, eye.z)
	for slug in districts:
		var region = districts[slug]
		var separate_doors:bool = slug in preload("res://terrain/entries/main.gd").VILLAGES
		if not region[0].grow(maxf(skyline,air) + 180.).has_point(point):
			continue
		var star_region:bool = slug=="star"
		for i in range(region[1], region[2]):
			var cell = cells[i]
			# The former 1978 cell contains only that workshop (8 submeshes).
			if slug=="crane" and cell[2]==5500425 and cell[5]==4396:continue
			var box: AABB = cell[0]
			var kind = cell[1]
			if slug=="shell" and kind==0:continue
			var distance = eye.distance_to(eye.clamp(box.position, box.end))
			var key = i
			# Dense high-rises dominate shadow passes. Reserve their fine
			# geometry for the street and its immediate neighbours.
			var city_block = kind == 0 and star_region
			var range_end:float = reach[kind]
			if kind==1 and slug in villages.NAMES:range_end=maxf(range_end,790.)
			if kind==0 and cell[3]:
				# Full cells extend up to 64 m beyond the nearest facade.
				# Leave small villages on the shared hinged-door radius.
				if slug=="snowgate" or slug in villages.NAMES:range_end=maxf(range_end,360.)
				elif city_block:range_end=90.*scenery_scale
				elif not separate_doors:range_end=maxf(76.,104.*scenery_scale)
			# This cell contains the moving mill. Its default skyline mesh is a block of flats.
			var landmark=slug=="wheat" and cell[2]==17445738
			if landmark:range_end=maxf(skyline,air+120.)
			var score = distance - 68. if kind == 1 and distance < 68. else distance
			if distance > range_end + (grace if active.has(i) else 0.):
				var delta=eye-eye.clamp(box.position,box.end)
				var visible_from_air=air>0. and Vector2(delta.x,delta.z).length()<air
				if kind==0 and cell[3] and (distance<=skyline or visible_from_air):
					# 11202 moved off its old footprint. Its legacy silhouette
					# is baked into a shared packet, keep the corrected cell.
					key = i if cell[2]==16745466 else ~i
					score = 18. + distance * .024
				elif not visible_from_air or kind not in [1,3]:
					continue
			elif kind == 0 and (distance < 14. or (slug=="qiaotou" and distance<55.)):
				# A sealed skyline proxy can fill the screen from inside a home.
				# Stream the nearby open shell first on a cold district load.
				score = distance - 86.
			elif kind == 0 and cell[3] and facades.has(cell[2]) and distance>100. and not active.has(i) and not active.has(~i):
				# Put the silhouette on screen while the full geometry streams in.
				targets[~i] = -1. + distance * .005
			targets[key] = -90. if landmark else score
			if kind == 3 and active.has(key):
				tree_detail(active[key])
	# The real authored pair must be mounted BEFORE old ground packets queue;
	# this also covers a direct focus triggered by the existing quality changes.
	var batch2=get_parent().get("mai_batch2")
	var batch_ready:bool=mai_batch2_install_ready and is_instance_valid(batch2) and batch2.prepare_targets(self,targets)
	var mai_changed:=_mai_batch2_publish(batch_ready,targets)
	villages.focus(self,eye)
	if mai_changed:
		# A previous-generation upload can never coexist with the new source.
		# Preserve all unrelated active cells and requeue affected targets below.
		if not uploading.is_empty() and _mai_batch2_ground_key(int(uploading[0])):
			uploading[2].free()
			uploading.clear()
		for key in active.keys():
			if not _mai_batch2_ground_key(int(key)):continue
			var old_cell:Node3D=active[key]
			remove_child(old_cell)
			old_cell.queue_free()
			active.erase(key)
	wanted = targets
	for key in active.keys():
		if not targets.has(key) and not targets.has(~key):
			active[key].queue_free()
			active.erase(key)
	var todo := []
	pending_shells.clear()
	for key in targets:
		if key>=0 and cells[key][1]==0 and not active.has(key):
			pending_shells[key]=cells[key][0].grow(.15)
		if not active.has(key):
			todo.append(key)
	todo.sort_custom(func(a,b): return targets[a] > targets[b])
	lock.lock()
	work.clear()
	var existing = {busy: true}
	if not uploading.is_empty():
		existing[uploading[0]] = true
	for output in results:
		existing[output[0]] = true
	for key in todo:
		if not existing.has(key) and not _mai_batch2_key_held(key):
			work.append(key)
	lock.unlock()
	wake.post()
	if is_instance_valid(batch2):batch2.finish(self,get_parent().loaded)

# This worker owns the file handles and decodes into packed arrays.
# It never changes the running scene, camera, environment or lighting.
func _worker():
	var atlas = FileAccess.open(ATLAS, FileAccess.READ)
	var files = {}
	while true:
		lock.lock()
		if finished:
			lock.unlock()
			break
		if work.is_empty() or results.size() >= 10:
			lock.unlock()
			wake.wait()
			continue
		var key = work.pop_back()
		busy = key
		var limit := upload_limit
		var mai_relevant:=_mai_batch2_ground_key(int(key))
		var mai_ready_snapshot:=mai_relevant and mai_batch2_pair_ready
		var mai_generation_snapshot:=mai_batch2_generation if mai_relevant else -1
		var a08_ready_snapshot:=a08_ready_ids
		var a08_mask_snapshot:=a08_legacy_masks
		var mai_job_status:Dictionary={}
		lock.unlock()
		var cell = cells[key if key >= 0 else ~key]
		atlas.seek(cell[2])
		var batch
		if cell[1] == 3:
			batch = JSON.parse_string(block(atlas).get_string_from_utf8())
			westbay.grove(cell[2],batch)
		elif key < 0 and facades.has(cell[2]):
			var facade = facades[cell[2]]
			if not files.has(facade[0]):
				files[facade[0]] = FileAccess.open(facade[0], FileAccess.READ)
			var source = files[facade[0]]
			source.seek(facade[1])
			var data = []
			data.resize(Mesh.ARRAY_MAX)
			data[Mesh.ARRAY_VERTEX] = block(source).to_vector3_array()
			if facade[0].ends_with("/cherry.bin"):
				var far_raw=[data[Mesh.ARRAY_VERTEX].to_byte_array()]
				Sakura.mask("atlas",cell[2],far_raw)
				data[Mesh.ARRAY_VERTEX]=far_raw[0].to_vector3_array()
			var onsen:bool=facade[0].ends_with("/onsen.bin")
			if onsen and cell[2]==13492655:
				# This far cell contains only the inn and its attached wing.
				var vertices:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
				for j in vertices.size():vertices[j]+=Inn.SHIFT
				data[Mesh.ARRAY_VERTEX]=vertices
			# The archive contains four packed bytes per vertex. The GL
			# backend can expose CUSTOM0 as red only. Use native colours
			# on every skyline, as on the near model. Decode in the worker.
			var rgba:PackedByteArray = block(source)
			var colors:=PackedColorArray()
			colors.resize(rgba.size()>>2)
			assert(colors.size()==data[Mesh.ARRAY_VERTEX].size())
			for j in colors.size():
				var start:=j<<2
				colors[j]=Color8(rgba[start],rgba[start+1],rgba[start+2])
			data[Mesh.ARRAY_COLOR] = colors
			batch = [[data, 2]]
		else:
			atlas.seek(cell[2] + cell[3])
			var records = atlas.get_buffer(16 * cell[4]).to_int32_array()
			batch = detailed(records, files, limit,mai_ready_snapshot,a08_ready_snapshot,a08_mask_snapshot,mai_job_status)
		preload("res://terrain/stations/oasis_world.gd").clear_old(batch,cell[0],cell[1])
		# B36 includes the complete old main hall and freight packets, including
		# the roof overhang west of x=9297 and their indexed distance meshes.
		if cell[1]==0 and (cell[0].position.distance_to(Vector3(9293.5,62.96,7077.45))<.05 or cell[0].position.distance_to(Vector3(9354.58,63.8,7085.45))<.05):
			batch.clear()
		elif cell[1]!=3:
			StationSurvey.clear_old(batch,StationSurvey.area(cell[0]),cell[1])
		lock.lock()
		if mai_relevant and mai_generation_snapshot!=mai_batch2_generation:
			# _stream omitted `busy` from its new queue. If that same key is
			# still requested, decode it again with the current source snapshot.
			if mai_batch2_requests.has(key) and not work.has(key) and not _mai_batch2_key_held(key):work.append(key)
		else:
			var fault:String=mai_job_status.get("fault","")
			results.append([key,[] if not fault.is_empty() else batch,mai_generation_snapshot,fault])
		busy = -2147483648
		lock.unlock()

func surface(v, n, c, mat):
	var data = []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = v.to_vector3_array()
	data[Mesh.ARRAY_NORMAL] = n.to_vector3_array()
	var paint = c.to_color_array()
	if mat == 5:
		var verts: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		for k in range(0,verts.size(),3):
			var rail := maxf(verts[k].y,maxf(verts[k+1].y,verts[k+2].y))
			for j in range(k,k+3):paint[j].a = clampf(rail-verts[j].y,0.,1.)
	if water_slot>=0 and mat==water_slot:
		# UV.y=2 tags pre-elevated district water. World grid vertices use 0.
		var tags=PackedVector2Array()
		tags.resize(paint.size())
		tags.fill(Vector2(0,2))
		data[Mesh.ARRAY_TEX_UV]=tags
	data[Mesh.ARRAY_COLOR] = paint
	return [data, mat]

func can_pass(world_foot: Vector3) -> bool:
	return entries.can_pass(world_foot)

func index_maples():
	var metadata = JSON.parse_string(FileAccess.get_file_as_string("res://town/maple/leaves.json"))
	if metadata.get("river_tips",[]).is_empty():
		return
	for i in metadata.streams.size():
		var path := "town/maple/leaves%02d.bin" % i
		var stream := FileAccess.open("res://"+path,FileAccess.READ)
		var parts := {}
		for part in metadata.streams[i]:
			parts[stream.get_position()] = part[0]
			for channel in 4:
				stream.get_32()
				var length := stream.get_32()
				stream.seek(stream.get_position()+length)
		maple_layers[path] = parts
		maple_matches[path] = {}
	for tip in metadata.river_tips:
		# Stream vertices and survey points have millimetre quantisation.
		var p := Vector3(tip[0],tip[1],tip[2])
		var lo := Vector3i(((p-Vector3.ONE*.004)*40.).floor())
		var hi := Vector3i(((p+Vector3.ONE*.004)*40.).floor())
		for x in range(lo.x, hi.x+1):
			for y in range(lo.y, hi.y+1):
				for z in range(lo.z, hi.z+1):
					maple_tips[Vector3i(x,y,z)] = tip

func on_branches(path, offset, vertices):
	if not maple_matches[path].has(offset):
		var found := {}
		for p in vertices.to_vector3_array():
			var cell := Vector3i((p*40.).floor())
			if maple_tips.has(cell):
				var tip = maple_tips[cell]
				var target := Vector3(tip[0],tip[1],tip[2])
				if p.distance_squared_to(target)<.000016:
					found[target] = tip
		maple_matches[path][offset] = found.values()
	return maple_matches[path][offset]

func local_water(source: String, offset: int) -> bool:
	var village=source.get_file()=="village.bin"
	if water_slot<0 or not (village or source.get_file().begins_with("earth")):return false
	if not water_parts.has(source):
		var offsets={}
		var info=JSON.parse_string(FileAccess.get_file_as_string("res://"+source.get_base_dir()+("/village.json" if village else "/earth.json")))
		var input=FileAccess.open("res://"+source,FileAccess.READ)
		# Village files store five terrain channels before the mesh stream.
		if village:
			skip_channels(input,5)
		var sections=info.village if village else info.streams[int(source.get_basename().right(2))]
		for section in sections:
			if section[0]=="Water":offsets[input.get_position()]=true
			skip_channels(input,3 if village else 4)
		water_parts[source]=offsets
	return water_parts[source].has(offset)

static func skip_channels(input: FileAccess, count: int):
	for channel in count:
		input.get_32()
		var size=input.get_32()
		input.seek(input.get_position()+size)

func detailed(rows, files, limit:=FULL_BATCH,mai_ready_snapshot:bool=false,a08_ready_snapshot:Dictionary={},a08_mask_snapshot:Dictionary={},mai_job_status:Dictionary={}):
	var moving := {}
	var homes_built := {}
	var meshes := []
	var forest := {}
	var batches = [0,1]
	for k in range(0,rows.size(),4):
		var glazing=craft.glazing(paths[rows[k]][0],rows[k+1])
		if paths[rows[k]][0]=="wheat/homes.bin" and villages.shells["wheat/homes.bin"].wheat_glass.has(rows[k+1]):
			rows[k+2]=1
		elif glazing>=0:rows[k+2]=glazing
		elif rows[k+2]==1 and paths[rows[k]][0].begins_with("town/star/houses"):
			rows[k+2]=7
		elif preload("res://terrain/places/antler_walk.gd").paper(paths[rows[k]][0],rows[k+1]):
			rows[k+2]=antler_slot
	for k in range(2,rows.size(),4):
		if rows[k] >= 4 and not rows[k] in batches:batches.append(rows[k])
	for mat in batches:
		var v = PackedByteArray()
		var n = PackedByteArray()
		var c = PackedByteArray()
		for i in range(0, rows.size(), 4):
			if rows[i+2] != mat:
				continue
			var file_id = rows[i]
			var source: String = paths[file_id][0]
			if source=="shell/island.bin" and island.old_slots.has(rows[i+1]):continue
			if source.begins_with("town/sylvan/fixtures"):
				var tree_slot: int = int(sylvan.index_for(source,rows[i+1])) - sylvan.first - sylvan.WATER.size()
				if tree_slot in [0,1,2]:continue
			if village_wear.city_copy(source,rows[i+1]):
				continue
			# #740 station 91 replaces the old terminal 90, including its closed south wall.
			if source=="terrain/places/junctions.bin" and rows[i+1] in [1414155,1414352,1424293,1432201,1432590,1442872,1444218,1452320]:
				continue
			if source=="wheat/nanmai/homes.bin" and replaced_shed.has(int(rows[i+1])):
				continue
			if crane_corners.banks.has(source) and crane_corners.banks[source][3].has(rows[i+1]):
				var shell=crane_corners.patch(source,rows[i+1],[PackedByteArray(),PackedByteArray(),PackedByteArray()],moving,mat)
				v.append_array(shell[0])
				n.append_array(shell[1])
				c.append_array(shell[2])
				continue
			var timber := false
			if source.begins_with("town/maple/leaves"):
				if maple_layers.is_empty():
					index_maples()
				var part = maple_layers.get(source,{}).get(rows[i+1])
				if part == "RiverCrown":
					continue
				timber = part == "Timber"
			if not files.has(file_id):
				if files.size() >= 32:
					files.clear()
				var path = paths[file_id]
				var stream = FileAccess.open("res://" + path[0], FileAccess.READ)
				if not stream or stream.get_length() != int(path[1]):
					push_error("Rebuild tools/country/places.py after changing " + path[0])
					return []
				files[file_id] = stream
			if source=="wheat/homes.bin":
				var old_owner=villages.shells[source].owners.get(rows[i+1])
				if old_owner in ["11082","11084","11051","11090"] or a08_ready_snapshot.has(str(old_owner)):continue
			# B34: the old 11063 garage plus the 17 withdrawn facade pages.
			# Skip before reading their geometry or collecting collision.
			if source=="wheat/village.bin" and rows[i+1] in [11831628,11837919,11844136,11850313,11856628,11862904,11868968,11875121,11881318,11887556,11893444,11899735,11905962,11912142,11918578,11924712,11930890,11937191]:continue
			# The author supplied exact raw IDs for these eleven records. The
			# native offline bake preserves every old operation before the
			# final author transforms, so do not repeat a stock transform,
			# card generation, or an older owner mask in the live worker.
			if mai_ready_snapshot and MaiJoint.SOURCES.has(rows[i+1]) and mai_joint_snapshot.covers(source,rows[i+1]):
				if mat!=0:
					mai_job_status["fault"]="Maiqiu authored snapshot material changed %s:%d"%[source,rows[i+1]]
					return []
				var baked:Dictionary=mai_joint_snapshot.read(source,rows[i+1])
				if baked.is_empty():
					mai_job_status["fault"]="Maiqiu authored snapshot unavailable %s:%d"%[source,rows[i+1]]
					return []
				var lane:Array=baked.lane
				if not lane.is_empty() and not lane[0].is_empty():
					var panel=surface(lane[0],lane[1],lane[2],hand_lane.slot)
					panel[0][Mesh.ARRAY_TEX_UV]=lane[3].to_vector2_array()
					panel[0][Mesh.ARRAY_TEX_UV2]=lane[4].to_vector2_array()
					meshes.append(panel)
				var final_geo:Array=baked.geometry
				# Crop the verified old Cobbles page only after the authored A12/A16 streams are present.
				if source=="terrain/places/junctions.bin" and rows[i+1]==6514775:
					if not preload("res://terrain/places/mai_bay_road.gd").apply(final_geo):
						mai_job_status["fault"]="Maiqiu A12 bay road clip: source stream changed"
						return []
				if not final_geo[0].is_empty():
					if rows[i+1] in [4657422,5008170,5714268,5735881,6514775,7010570]:
						meshes.append(surface(final_geo[0],final_geo[1],final_geo[2],mai_paving))
					else:
						if not forest.has(chart_slot):forest[chart_slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
						for ch in 3:forest[chart_slot][ch].append_array(final_geo[ch])
				continue
			var fp = files[file_id]
			fp.seek(rows[i+1])
			var edges := []
			var packet=[block(fp),block(fp),block(fp)]
			if A08Legacy.craft_pending(source,rows[i+1],a08_mask_snapshot) and not A08Legacy.verify_craft_raw(source,rows[i+1],packet,a08_mask_snapshot):
				mai_job_status["fault"]="A08 mixed 11096 raw source preimage changed %s:%d"%[source,rows[i+1]]
				return []
			preload("res://terrain/places/coach_markings.gd").align_paint(source,rows[i+1],packet)
			if source=="shell/island.bin" and island.island_keys.has(rows[i+1]):
				for slot in 3:
					packet[slot]=preload("res://shell/pearl.gd").adjust(island.island_keys[rows[i+1]],packet[slot].to_color_array() if slot==2 else packet[slot].to_vector3_array(),slot==0).to_byte_array()
			if source=="town/snowgate/fixtures00.bin" and rows[i+1] in [0,133248]:
				var vertices=packet[0].to_vector3_array()
				if rows[i+1]==0:
					for j in range(7494*3,7629*3):vertices[j]+=Vector3(1.85,1.23,.74)
				else:
					for j in range(3722*3,3818*3):vertices[j]+=Vector3(1.85,-.14,.397)
				packet[0]=vertices.to_byte_array()
			if source=="wheat/qiaotou/homes.bin":preload("res://terrain/hand/bridge_sash.gd").open_frames(rows[i+1],packet)
			if source=="wheat/homes.bin" and rows[i+1] in [1964185,2222128,1413796,632878]:
				var pack:String={1964185:"produce11059",2222128:"tables11063",1413796:"allium11067",632878:"swallow13607"}[rows[i+1]]
				var cart=FileAccess.open("res://terrain/places/"+pack+".bin",FileAccess.READ)
				block(cart)
				meshes.append(surface(block(cart),block(cart),block(cart),0))
				if pack=="swallow13607":
					meshes.append(surface(block(cart),block(cart),block(cart),shop_panes))
			if source=="wheat/village.bin" and rows[i+1]==5714268:
				preload("res://terrain/places/mai_verges.gd").shop_crossing(packet)
			if source=="wheat/village.bin" and rows[i+1] in [11943514,21237359]:
				preload("res://terrain/places/mai_verges.gd").beds(rows[i+1],packet)
				if rows[i+1]==21237359:preload("res://terrain/places/mai_verges.gd").crossing_piece(packet,true)
			var raw = village_wear.patch(source,rows[i+1],packet)
			if source=="town/star/streets00.bin" or source=="town/fogport/streets00.bin":
				raw = tram_grade.base_patch(source,rows[i+1],raw)
			if source=="town/leaf/town_traffic00.bin" and rows[i+1]==1098088:preload("res://terrain/places/rail_lifts.gd").align(raw)
			if source=="town/cherry/town_traffic00.bin":preload("res://terrain/places/rail_fixtures.gd").cherry(rows[i+1],raw)
			if source=="town/crane/town_traffic00.bin":preload("res://terrain/places/rail_fixtures.gd").crane(rows[i+1],raw)
			if source=="town/crane/yards00.bin":preload("res://terrain/places/moat48.gd").notch(rows[i+1],raw)
			if source=="town/kasa/yards00.bin":preload("res://terrain/places/kasa_caps.gd").trim(rows[i+1],raw)
			if source=="town/crane/town_traffic00.bin" and rows[i+1]==1260135:preload("res://terrain/places/moat48.gd").deck(raw)
			if source=="town/maple/yards00.bin" and rows[i+1]==19576064:preload("res://terrain/places/rail_fixtures.gd").maple(raw)
			if food_signs and source.begins_with("town/star/houses"):
				preload("res://terrain/night/star_arcade.gd").recesses(rows[i+1],raw)
			if food_signs and source=="town/star/houses02.bin":
				preload("res://terrain/night/star_trim.gd").cases(rows[i+1],raw)
			if source=="town/star/yards00.bin" and rows[i+1]==6083447:
				var sill=raw[0].to_vector3_array()
				preload("res://town/star_plaza.gd").lower_sill(sill)
				raw[0]=sill.to_byte_array()
			if source=="town/oyster/earth00.bin" and rows[i+1]==799406:preload("res://terrain/cliffs/river.gd").inlet(raw)
			if local_water(source,rows[i+1]):
				if source=="wheat/village.bin":preload("res://terrain/places/mai_slope.gd").remove_old(rows[i+1],raw)
				if not forest.has(water_slot):forest[water_slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
				for channel in 3:forest[water_slot][channel].append_array(raw[channel])
				continue
			if homes.covers(source,rows[i+1]):
				homes.take(source,rows[i+1],raw,meshes,homes_built)
				# Only the leaf and its trigger are wanted from the old door.
				entries.patch(source,rows[i+1],raw,moving,mat)
				continue
			if homes.dresses(source,rows[i+1]):
				homes.dress(source,rows[i+1],raw,meshes)
				if raw[0].is_empty():continue
			bores.filter(source,rows[i+1],raw)
			if source in ["town/maple/houses00.bin","town/maple/fixtures00.bin","town/maple/streets00.bin"]:preload("res://terrain/tunnels/maple.gd").open_hall(rows[i+1],raw)
			if raw[0].is_empty():continue
			if source=="town/leaf/town_traffic00.bin" and rows[i+1]==1898860:preload("res://terrain/places/station_signals.gd").turn_heads(raw)
			if source=="town/fogport/yards00.bin":preload("res://terrain/places/harbour_yards.gd").yard(rows[i+1],raw)
			if source=="town/fogport/town_traffic00.bin" and rows[i+1]==1483682:preload("res://terrain/places/harbour_yards.gd").stop(raw)
			if source.begins_with("town/westbay/"):
				westbay.props(source,rows[i+1],raw)
			if source=="town/snow/houses00.bin" and rows[i+1]==6465242:preload("res://terrain/places/snow_joinery.gd").bench(raw)
			if (source=="town/snow/houses00.bin" and rows[i+1]==6447301) or (source=="town/snow/yards00.bin" and rows[i+1]==2096691):
				preload("res://terrain/places/snow_joinery.gd").new().append(rows[i+1],raw,mat,meshes)
			station_detail.fit_deck(source,rows[i+1],raw)
			var parts = jambs.fit(source,rows[i+1],raw,edges)
			preload("res://terrain/rooms/decor/linings.gd").fit(source,rows[i+1],parts,edges)
			var finish: int = FINISHES.get(station_detail.kind(source,rows[i+1]),-1)
			if station_detail.kind(source,rows[i+1])=="PorchLight":continue
			if finish>=0 and mat==1:finish=4
			if source=="town/snowgate/streets00.bin" and rows[i+1]==199812:finish=6
			if finishes.streets.has(source):
				var kind=finishes.streets[source].get(str(int(rows[i+1])))
				if kind!=null:finish=5 if kind=="Sidewalk" else 6
			var geometry:Array
			if tramhalls.banks.has(source) and tramhalls.banks[source][3].has(rows[i+1]):
				# Replace the old portal cut before it can spawn a second door.
				var rolling := {}
				geometry = tramhalls.patch(source,rows[i+1],raw,rolling,mat)
				for uid in rolling:moving["depot:"+uid]=rolling[uid]
				edges.clear()
				if geometry[0].is_empty():continue
			else:
				geometry = entries.patch(source,rows[i+1],parts,moving,shop_start+finish if finish>=0 else mat)
			if source=="town/fogport/houses00.bin" and rows[i+1] in [10760145,10761635,10763666,10789883]:
				if rows[i+1]!=10763666:continue
				geometry=preload("res://terrain/places/fog_tower.gd").new().shell()
				edges=[]
			if source=="town/sheaves/houses00.bin":preload("res://terrain/places/boat_workshop.gd").finish(rows[i+1],geometry)
			if source=="town/oldcity/houses00.bin" and rows[i+1]==9433996:preload("res://terrain/rooms/junctions.gd").sill_5454(geometry)
			if source=="town/oldcity/houses01.bin" and rows[i+1]==2485985:preload("res://terrain/rooms/oldcity_rebate.gd").fit(geometry)
			if station_exteriors.has(source) and station_exteriors[source].has(rows[i+1]):
				geometry=preload("res://terrain/places/star_lift.gd").patch(str(rows[i+1]),true)
			if source=="town/leaf/houses00.bin" and rows[i+1] in [12014934,12024625,12019589,12018088]:
				diner.fit(rows[i+1],geometry,edges,meshes,moving,bend_shops.frames[864],raw)
			if (source=="town/leaf/streets00.bin" and rows[i+1] in [8974397,10870952,24212635,26514355]) or (source=="town/leaf/earth00.bin" and rows[i+1]==5401242):
				diner.approach(geometry)
			if source.begins_with("town/leaf/"):bend_shops.apply(source,rows[i+1],geometry,homes,meshes)
			if source.begins_with("town/fogport/"):
				east_slope.apply(source,rows[i+1],geometry,homes,meshes,bend_shops)
				stone_lane.take(source,rows[i+1],geometry,forest)
			geometry = street_fix.patch(paths[file_id][0],rows[i+1],geometry)
			if station_lane.covers(source,rows[i+1]):
				finish=5
			if source.begins_with("town/leaf/"):
				geometry = station_lane.patch(source,rows[i+1],geometry)
				stone_lane.take(source,rows[i+1],geometry,forest)
			if source=="wheat/dongcha/village.bin":
				stone_lane.take(source,rows[i+1],geometry,forest)
				if rows[i+1]==3319747:
					var fair=FileAccess.open("res://terrain/places/dongcha_fair.bin",FileAccess.READ)
					block(fair)
					meshes.append(surface(block(fair),block(fair),block(fair),textile_slot))
			geometry = cars_fix.patch(paths[file_id][0],rows[i+1],geometry)
			geometry = b21_crossings.patch(source,rows[i+1],geometry)
			geometry = b21_grates.patch(source,rows[i+1],geometry)
			geometry = b14_star_tables.patch(source,rows[i+1],geometry)
			if source=="town/snowgate/fixtures00.bin" or source=="town/oasis/earth00.bin":park48.patch(source,rows[i+1],geometry)
			if passages.banks.has(source):
				geometry = passages.patch(source,rows[i+1],geometry,moving,mat)
			if corridors.banks.has(source) and corridors.banks[source][3].has(rows[i+1]):
				geometry = corridors.patch(source,rows[i+1],geometry,moving,mat)
			if star_open.banks.has(source) and star_open.banks[source][3].has(rows[i+1]):
				geometry = star_open.patch(source,rows[i+1],geometry,moving,mat)
			if star_fronts.banks.has(source) and star_fronts.banks[source][3].has(rows[i+1]):
				geometry = star_fronts.patch(source,rows[i+1],geometry,moving,mat)
			if cloud_entries.banks.has(source) and cloud_entries.banks[source][3].has(rows[i+1]):
				geometry = cloud_entries.patch(source,rows[i+1],geometry,moving,mat)
			if flight_clearance.banks.has(source) and flight_clearance.banks[source][3].has(rows[i+1]):
				geometry = flight_clearance.patch(source,rows[i+1],geometry,moving,mat)
			if forest_wells.banks.has(source) and forest_wells.banks[source][3].has(rows[i+1]):
				geometry = forest_wells.patch(source,rows[i+1],geometry,moving,mat)
			if source=="town/sylvan/houses00.bin":
				if rows[i+1] in [4986091,20715475]:geometry=tree_rim.patch(source,rows[i+1],geometry,moving,mat)
				preload("res://terrain/places/sylvan.gd").house(rows[i+1],geometry)
			if forest_landings.banks.has(source) and forest_landings.banks[source][3].has(rows[i+1]):
				geometry = forest_landings.patch(source,rows[i+1],geometry,moving,mat)
			if forest_decks.banks.has(source) and forest_decks.banks[source][3].has(rows[i+1]):
				geometry=forest_decks.patch(source,rows[i+1],geometry,moving,mat)
			geometry = preload("res://terrain/places/lookout.gd").adjust(source,rows[i+1],geometry)
			if forecourts.banks.has(source) and forecourts.banks[source][3].has(rows[i+1]):
				geometry=forecourts.patch(source,rows[i+1],geometry,moving,mat)
			geometry = terrace_fix.patch(paths[file_id][0],rows[i+1],geometry)
			if answered_steps.banks.has(source) and answered_steps.banks[source][3].has(rows[i+1]):
				geometry = answered_steps.patch(source,rows[i+1],geometry,moving,mat)
			if source=="town/leaf/houses01.bin":
				shop_skin.west(source,rows[i+1],geometry,edges)
				if shop_skin.shade(forest,west_trim,rows[i+1],geometry,mat):continue
			if source=="town/kasa/houses00.bin" and rows[i+1] in [797901,799150]:preload("res://terrain/places/kasa_plates.gd").trim(geometry,rows[i+1])
			if source=="town/kiln/houses00.bin" and rows[i+1]==1327713:preload("res://terrain/places/oasis_lip.gd").kiln(geometry)
			if source=="town/oasis/yards00.bin" and rows[i+1]==3146921:preload("res://terrain/places/oasis_gate.gd").fold(raw)
			if source=="town/oasis/earth00.bin" and rows[i+1]==319991:preload("res://terrain/places/oasis_lip.gd").fit(geometry)
			if source.begins_with("town/oldcity/"):preload("res://terrain/places/oldcity_ped.gd").fit(source,rows[i+1],geometry)
			if source.begins_with("town/breeze/"):preload("res://terrain/places/breeze.gd").fit(source,rows[i+1],geometry)
			if source.begins_with("town/westbay/houses"):
				westbay.shell(rows[i+1],geometry,edges)
			if station_outside.banks.has(source) and station_outside.banks[source][3].has(rows[i+1]):
				geometry = station_outside.patch(source,rows[i+1],geometry,moving,mat)
			if lamp_shifts.index.has(source) and lamp_shifts.index[source].has(rows[i+1]):
				lamp_shifts.apply(source,rows[i+1],geometry)
				if geometry[0].is_empty() and edges.is_empty():continue
			if signal_moves.index.has(source):
				signal_moves.apply(source,rows[i+1],geometry)
				if geometry[0].is_empty() and edges.is_empty():continue
			power_roofs.patch(source,rows[i+1],geometry)
			if source=="town/breeze/fixtures00.bin":
				preload("res://terrain/power/solar/main.gd").clear_breeze(rows[i+1],geometry)
				if geometry[0].is_empty() and edges.is_empty():continue
			solar_city.fix(source,rows[i+1],geometry)
			preload("res://terrain/places/leafhall.gd").fit(source,rows[i+1],geometry,moving)
			if not edges.is_empty():preload("res://terrain/places/leafhall.gd").fit(source,rows[i+1],edges,moving)
			preload("res://terrain/places/rail_halls.gd").fit(source,rows[i+1],geometry)
			if source.begins_with("town/oldcity/"):Terminal.retire_bays(source,rows[i+1],geometry)
			if source=="town/oldcity/town_traffic00.bin" and rows[i+1]==1474923:
				Terminal.kiosks(geometry)
			if source=="town/oldcity/fixtures00.bin" and rows[i+1]==186167:
				Terminal.entrance(geometry)
			if source=="town/oldcity/fixtures00.bin" and rows[i+1]==1366755:
				Terminal.seating(geometry)
			if source=="town/oldcity/earth00.bin" and rows[i+1] in [550088,922874]:
				Terminal.square(geometry)
			if source=="town/oldcity/houses00.bin" and rows[i+1]==518056:
				var facing=Terminal.partition(geometry)
				var dress=FileAccess.open("res://terrain/places/terminal91.bin",FileAccess.READ)
				for channel in 3:facing[channel].append_array(block(dress))
				meshes.append(surface(facing[0],facing[1],facing[2],terminal_slot))
			if source=="town/oldcity/town_traffic00.bin" and rows[i+1]==1223748:
				# Replace only the 24 original bench runs baked by rail_halls.py.
				var first_bench:=int(geometry[0].size()/12)-24*504
				assert(first_bench>0)
				for channel in 3:geometry[channel].resize(first_bench*(16 if channel==2 else 12))
				var glass=FileAccess.open("res://terrain/places/halls_glass.bin",FileAccess.READ)
				meshes.append(surface(block(glass),block(glass),block(glass),vault_slot))
			if rail_platforms.banks.has(source) and rail_platforms.banks[source][3].has(rows[i+1]):
				if source=="town/oldcity/town_traffic00.bin" and rows[i+1]==1223748:
					var deck=rail_platforms.patch(source,rows[i+1],[PackedByteArray(),PackedByteArray(),PackedByteArray()],moving,mat)
					Terminal.deck(deck)
					meshes.append(surface(deck[0],deck[1],deck[2],terminal_slot))
				else:
					geometry = rail_platforms.patch(source,rows[i+1],geometry,moving,mat)
			if legacy_boats.batches.has(source):legacy_boats.retire(source,rows[i+1],geometry)
			if source=="town/snowgate/houses00.bin" and snow_cladding.relocate(rows[i+1],geometry,edges):continue
			if geometry[0].is_empty() and edges.is_empty():continue
			if source=="town/cherry/houses00.bin":
				Sakura.mask(source,rows[i+1],geometry)
				if not edges.is_empty():Sakura.mask(source,rows[i+1],edges)
				if geometry[0].is_empty() and edges.is_empty():continue
			if finish>=0:
				geometry=station_detail.patch(source,rows[i+1],geometry)
				if finish<4:
					if not edges.is_empty():
						for channel in 3:geometry[channel].append_array(edges[channel])
						edges=[]
					if record_finish.is_valid():record_finish.call(rows[i+1],finish,geometry)
				if finish==4:
					preload("res://terrain/places/station_lights.gd").tag_windows(geometry)
				var finish_slot := shop_start+finish
				if not forest.has(finish_slot):
					forest[finish_slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
					if finish<4:
						for j in 4:forest[finish_slot].append(PackedByteArray())
				if not record_finish.is_valid() and shop_skin.cut(forest[finish_slot],source,rows[i+1],geometry,edges,finish,finishes):continue
				if finish<4 and not record_finish.is_valid():
					finishes.append(forest[finish_slot],rows[i+1],geometry[0].size()/12)
				for channel in 3:
					forest[finish_slot][channel].append_array(geometry[channel])
					if not edges.is_empty():forest[finish_slot][channel].append_array(edges[channel])
				continue
			if source.begins_with("town/kasa/") and kasa_roads.take(source,rows[i+1],geometry,forest):continue
			if source.begins_with("town/snow/") and not bores.street.get(source,{}).has(str(rows[i+1])) and snow_lane.batch(source,rows[i+1],geometry,forest):
				continue
			if snow_lane.rims.has(source):snow_lane.rim(source,rows[i+1],forest)
			snow_paint.clear(source,rows[i+1],geometry)
			if source=="town/snowgate/yards00.bin":
				preload("res://terrain/places/snowgate_walls.gd").fit(rows[i+1],geometry,true)
			if source=="town/snowgate/earth00.bin":
				preload("res://terrain/places/snowgate_walls.gd").fit(rows[i+1],geometry)
			if verges.banks.has(source):verges.take(source,rows[i+1],geometry,forest)
			if source=="wheat/homes.bin":
				geometry=mill_detail.patch(rows[i+1],geometry)
				preload("res://terrain/hand/mai_goods.gd").fit(rows[i+1],geometry)
				preload("res://terrain/places/mai_verges.gd").steps(rows[i+1],geometry)
			if source=="terrain/places/junctions.bin" and rows[i+1]==6514775:preload("res://terrain/places/mai_verges.gd").aprons(geometry)
			if source=="wheat/luoyu/village.bin" and rows[i+1]==3128365:preload("res://terrain/places/luoyu_verges.gd").passage(geometry)
			if source=="wheat/qiaotou/homes.bin" and rows[i+1]==1507620:preload("res://terrain/places/qiaotou_verges.gd").return_cap(geometry)
			if source=="wheat/qiaotou/homes.bin" and rows[i+1]==1518501:preload("res://terrain/places/qiaotou_verges.gd").flight(geometry)
			var before_mai_lane:=meshes.size()
			hand_lane.take(source,rows[i+1],geometry,meshes)
			if mai_ready_snapshot and not _mai_batch2_cut_lane(source,rows[i+1],meshes,before_mai_lane,mai_job_status):return []
			luoyu_lane.take(source,rows[i+1],geometry,meshes)
			bridge_lane.take(source,rows[i+1],geometry,meshes)
			if source=="wheat/qiaotou/village.bin" and rows[i+1]==2421085:preload("res://terrain/places/qiaotou_bays.gd").bank(geometry)
			if source=="wheat/luoyu/village.bin" and rows[i+1]==10429184:preload("res://terrain/places/luoyu_hedge.gd").trim(geometry)
			if source==snow_cars.MASK:snow_cars.trim(rows[i+1],geometry)
			if source.begins_with("town/snowgate/"):preload("res://terrain/places/snow_court.gd").retire(source,rows[i+1],geometry)
			if source=="town/snowgate/houses00.bin" and villages.apply_windows(source,rows[i+1],geometry,edges):continue
			if source=="town/snowgate/houses00.bin" and snow_cladding.take(rows[i+1],geometry,edges,forest):continue
			if source==GRANARY.HOME and villages.shells[source].owners.get(rows[i+1])=="11367" and rows[i+1]!=489779:
				if rows[i+1]==469099:GRANARY.new().build(meshes,granary_slot)
				continue
			if source=="wheat/dongcha/homes.bin" and rows[i+1] in [1999426,2023388,722684]:
				bend_shops.tiled_faces(geometry,homes,meshes,Transform3D(Basis.IDENTITY,Vector3(10704.,68.,6800.)),[null,null,null,null,"bb6c53"])
			if source=="wheat/dongcha/homes.bin" and rows[i+1] in [1997844,2021895,721142]:
				var ochre=geometry[2].to_color_array()
				for j in ochre.size():ochre[j]=Color("e9cd9f") if ochre[j].g>.77 else Color("e2b271")
				geometry[2]=ochre.to_byte_array()
				meshes.append(surface(geometry[0],geometry[1],geometry[2],textile_slot))
				if edges.is_empty():continue
				geometry=edges
				edges=[]
			if source=="wheat/dukou/homes.bin":
				var id=rows[i+1]
				FERRY_SHOP.open(id,geometry)
				if id==563179:
					var booth=FileAccess.open("res://terrain/places/ferry_store.bin",FileAccess.READ)
					block(booth)
					for slot in [ferry_slot,textile_slot,tea_slot+1,ferry_slot+1]:
						meshes.append(surface(block(booth),block(booth),block(booth),slot))
				if id in FERRY_SHOP.SURFACES:
					meshes.append(surface(geometry[0],geometry[1],geometry[2],ferry_slot+FERRY_SHOP.SURFACES[id]))
					if edges.is_empty():continue
					geometry=edges
					edges=[]
			if source=="wheat/dukou/village.bin":
				stone_lane.take(source,rows[i+1],geometry,forest)
			if source=="wheat/huwei/homes.bin":
				preload("res://terrain/places/lake_shop.gd").open(rows[i+1],geometry)
				if rows[i+1]==317205:
					var lake=FileAccess.open("res://terrain/places/lake_store.bin",FileAccess.READ)
					block(lake)
					for slot in [lake_slot,textile_slot,tea_slot+1]:
						meshes.append(surface(block(lake),block(lake),block(lake),slot))
				if rows[i+1] in [317205,224686,318142,225581]:
					meshes.append(surface(geometry[0],geometry[1],geometry[2],lake_slot))
					if edges.is_empty():continue
					geometry=edges
					edges=[]
			if source=="wheat/huwei/village.bin" or source=="terrain/places/junctions.bin" and rows[i+1]==2613153:
				stone_lane.take(source,rows[i+1],geometry,forest)
			if source=="wheat/qiaotou/homes.bin":
				preload("res://terrain/places/bridge_tea.gd").open(rows[i+1],geometry)
				if rows[i+1]==105461:
					var tea=FileAccess.open("res://terrain/places/qiaotou_tea.bin",FileAccess.READ)
					block(tea)
					for slot in [textile_slot,tea_slot+1,tea_slot]:
						meshes.append(surface(block(tea),block(tea),block(tea),slot))
				if rows[i+1] in [105461,105883]:
					meshes.append(surface(geometry[0],geometry[1],geometry[2],tea_slot))
					if edges.is_empty():continue
					geometry=edges
					edges=[]
				if rows[i+1]==121081:
					bend_shops.tiled_faces(geometry,homes,meshes,Transform3D(Basis.IDENTITY,Vector3(7762.,78.72,5035.30)),[null,null,null,null,"a4634c"])
					if geometry[0].is_empty() and edges.is_empty():continue
			if source=="wheat/qiaotou/village.bin":
				stone_lane.take(source,rows[i+1],geometry,forest)
			if source=="wheat/qiaotou/village.bin" and rows[i+1]==3879743:
				preload("res://terrain/places/bridge_tea.gd").utility(geometry)
			if record_entries.is_valid():record_entries.call(source,rows[i+1],geometry,edges)
			else:porch.patch(source,rows[i+1],geometry,edges)
			if source=="wheat/homes.bin" and rows[i+1] in [1419060,1417889,651559,650242,787593,786306]:
				if villages.apply_windows(source,rows[i+1],geometry,edges):continue
				if rows[i+1]==651559:
					# The propped front sash is in swallow13607. Keep the other four panes.
					if geometry[0].size()==10*36:
						for channel in 3:
							geometry[channel]=geometry[channel].slice(96 if channel==2 else 72)
					else:push_error("Check 13607 glazing archive")
				var front_material:=shop_panes if rows[i+1] in [1419060,651559,787593] else wheat_porch
				meshes.append(surface(geometry[0],geometry[1],geometry[2],front_material))
				continue
			# Two furnished shops. Keep the separate round attic pane in its original finish.
			if source=="wheat/homes.bin" and rows[i+1] in [1968581,2226072]:
				if villages.apply_windows(source,rows[i+1],geometry,edges):continue
				var count:=48 if rows[i+1]==1968581 else 54
				meshes.append(surface(geometry[0].slice(0,count*12),geometry[1].slice(0,count*12),geometry[2].slice(0,count*16),shop_panes))
				if geometry[0].size()>count*12:
					meshes.append(surface(geometry[0].slice(count*12),geometry[1].slice(count*12),geometry[2].slice(count*16),mat))
				continue
			if source=="wheat/homes.bin" and villages.shutters.has(rows[i+1]):
				meshes.append([villages.shutters[rows[i+1]],-11089])
			if source=="wheat/homes.bin" and not A08Legacy.craft_pending(source,rows[i+1],a08_mask_snapshot):A08Legacy.trim(source,rows[i+1],geometry,a08_mask_snapshot)
			if villages.take(source,rows[i+1],geometry,edges,forest):continue
			if source=="wheat/village.bin" and rows[i+1]==11943514:
				preload("res://terrain/places/mai_verges.gd").pumpkin_path(geometry)
			if source=="wheat/village.bin" and rows[i+1]==21237359:
				preload("res://terrain/places/mai_verges.gd").retire_awning(geometry)
				preload("res://terrain/places/mai_verges.gd").replace_bale(geometry)
			if source=="wheat/dukou/village.bin" and rows[i+1]==13110765:
				FERRY_SHOP.clear_pavement(geometry)
			if source=="terrain/places/junctions.bin" and rows[i+1]==2921245:
				preload("res://terrain/places/lake_shop.gd").retire_canopy(geometry)
			if source=="wheat/dongcha/village.bin" and rows[i+1] in [24343910,29927616]:
				if preload("res://terrain/places/dongcha_loom.gd").retire(rows[i+1],geometry):
					var weave=FileAccess.open("res://terrain/places/dongcha_cloth.bin",FileAccess.READ)
					block(weave)
					meshes.append(surface(block(weave),block(weave),block(weave),textile_slot))

			if source==GRANARY.YARD:
				if rows[i+1]==4217826:GRANARY.new().sidewalk(geometry,meshes,granary_slot)
				else:GRANARY.cut(rows[i+1],geometry)
			if mat==0 and villages.shells.has(source):
				var address=villages.shells[source].room_light.get(rows[i+1])
				if address and geometry[0].size()>=72:
					# Each rectangular opening is one pair of triangles. Keep
					# the rest of the bank in the original unlit material.
					var bytes=mini(144,geometry[0].size())
					var paint=geometry[2].slice(0,bytes/3*4).to_color_array()
					for j in paint.size():paint[j].a=fposmod(float(address)*13.71+floori(j/6)*6.9,56.)/56.
					meshes.append(surface(geometry[0].slice(0,bytes),geometry[1].slice(0,bytes),paint.to_byte_array(),pane_slot))
					geometry[0]=geometry[0].slice(bytes)
					geometry[1]=geometry[1].slice(bytes)
					geometry[2]=geometry[2].slice(bytes/3*4)
					if geometry[0].is_empty() and edges.is_empty():continue
			if record_lamps.is_valid():record_lamps.call(source,rows[i+1],geometry)
			if lamp_shifts.district_cuts.has(source):
				lamp_shifts.apply_page(lamp_shifts.district_cuts,source,rows[i+1],geometry)
				if geometry[0].is_empty() and edges.is_empty():continue
			cars_fix.free_entrance(source,rows[i+1],geometry)
			if "/town_traffic" in source:
				var replaced=fleet.extract(source,rows[i+1],geometry,meshes)
				if source=="town/oldcity/town_traffic00.bin" and rows[i+1]==1474923 and replaced==0:
					Terminal.replace_wheels(geometry)
				if geometry[0].is_empty() and edges.is_empty():continue
			# Keep the original offsets intact until lamp and car spans have been read.
			if source in ["town/cherry/town_traffic00.bin","town/cherry/fixtures00.bin"]:
				Sakura.mask(source,rows[i+1],geometry)
				if not edges.is_empty():Sakura.mask(source,rows[i+1],edges)
				if geometry[0].is_empty() and (edges.is_empty() or edges[0].is_empty()):continue
			if A08Legacy.craft_pending(source,rows[i+1],a08_mask_snapshot):
				if craft.capture.is_valid():
					craft.take(source,rows[i+1],geometry,edges,forest)
					A08Legacy.trim(source,rows[i+1],geometry,a08_mask_snapshot)
				else:
					var craft_fault:=A08Legacy.take_crafted(craft,source,rows[i+1],geometry,edges,forest,a08_mask_snapshot)
					if not craft_fault.is_empty():
						mai_job_status["fault"]=craft_fault
						return []
					continue
			elif craft.take(source,rows[i+1],geometry,edges,forest):continue
			if mat==0 and city_courses.books.has(source):
				if city_courses.plaster.has(source) and city_courses.plaster[source].has(rows[i+1]):
					preload("res://terrain/hand/coast_plaster.gd").remove_chips(geometry)
					preload("res://terrain/hand/coast_plaster.gd").remove_chips(edges)
				city_courses.split(source,rows[i+1],geometry,forest)
				city_courses.split(source,rows[i+1],edges,forest)
				if geometry[0].is_empty() and (edges.is_empty() or edges[0].is_empty()):continue
			if source=="wheat/homes.bin":
				if mill_detail.groups.get(rows[i+1])=="Rotor":
					var rotor=surface(geometry[0],geometry[1],geometry[2],sail_slot)
					var pivot=Vector3(7307.92472,76.57,8454.48816)
					rotor[0][Mesh.ARRAY_VERTEX]=Transform3D(Basis.IDENTITY,-pivot)*rotor[0][Mesh.ARRAY_VERTEX]
					meshes.append([rotor[0],sail_slot,null,pivot])
					continue
				if mat==0 and mill_detail.groups.get(rows[i+1]) in ["Walls","Stone","Timber","Roofs"]:
					meshes.append(surface(geometry[0],geometry[1],geometry[2],3))
					continue
			if source.begins_with("town/sylvan/"):
				var slot := int(sylvan.index_for(source, rows[i+1]))
				if slot >= 0:
					if not forest.has(slot):
						forest[slot] = [PackedByteArray(), PackedByteArray(), PackedByteArray()]
					for channel in 3:
						forest[slot][channel].append_array(geometry[channel])
					continue
			if source=="town/onsen/houses00.bin":
				Inn.move_house(rows[i+1],geometry)
				Inn.move_house(rows[i+1],edges)
				if rows[i+1]==6041:
					var porch_inn=Inn.new()
					meshes.append(porch_inn.shrubs())
					var terrace=porch_inn.terrace()
					meshes.append(surface(terrace[0],terrace[1],terrace[2],0))
			if source=="town/onsen/streets00.bin" and rows[i+1] in [2206395,3289757]:
				Inn.trim(geometry,false)
			if source=="wheat/village.bin" or source=="terrain/places/junctions.bin":
				preload("res://terrain/places/mai_sample.gd").remove_old(rows[i+1],geometry)
			if source=="wheat/village.bin" and rows[i+1]==11943514:
				preload("res://terrain/places/mai_verges.gd").hedge(geometry,meshes) # Original fallback only.
			if source=="wheat/village.bin" or source=="terrain/places/junctions.bin":
				preload("res://terrain/places/mai_slope.gd").remove_old(rows[i+1],geometry)
				preload("res://terrain/places/mai_stone.gd").remove_old(rows[i+1],geometry)
			# Old production fixed spans and intermediate counts remain original.
			if mai_ready_snapshot:
				if not _mai_batch2_cut_late(source,rows[i+1],geometry,mai_job_status):return []
				if source=="wheat/village.bin" and rows[i+1] in [7228955,21237359]:
					A12Fixtures.retire(rows[i+1],geometry)
					if not edges.is_empty():A12Fixtures.retire(rows[i+1],edges)
			if source=="wheat/village.bin" and rows[i+1]==11943514:
				preload("res://terrain/places/mai_verges.gd").hedge(geometry,meshes,true) # Original fallback only.
			# Cobbles and the ten A08 Stone faces are already in the combined adapter.
			if source=="wheat/village.bin" and rows[i+1]!=5577270:
				var old_count:=int(geometry[0].size()/36)
				A08Legacy.trim(source,rows[i+1],geometry,a08_mask_snapshot)
				if mai_ready_snapshot and rows[i+1]==11943514 and old_count-int(geometry[0].size()/36)!=7901:
					mai_job_status["fault"]="A08 old hedge exact owner count changed after corridor: %d"%(old_count-int(geometry[0].size()/36))
					return []
			if source=="wheat/homes.bin" and rows[i+1]==1994643:
				preload("res://terrain/places/mai_verges.gd").attic(geometry)
			if (source=="wheat/village.bin" and rows[i+1] in [4657422,5008170,5714268,5735881]) or (source=="terrain/places/junctions.bin" and rows[i+1] in [6514775,7010570]):
				meshes.append(surface(geometry[0],geometry[1],geometry[2],mai_paving))
				continue
			if mat==0 and bores.street.has(source) and bores.street[source].has(str(rows[i+1])) and not geometry[0].is_empty():
				var street_piece=surface(geometry[0],geometry[1],geometry[2],bores.street_slot)
				var uv=PackedVector2Array()
				uv.resize(geometry[0].size()/12)
				uv.fill(Vector2(bores.street[source][str(rows[i+1])],0.))
				street_piece[0][Mesh.ARRAY_TEX_UV]=uv
				meshes.append(street_piece)
				if edges.is_empty():continue
				geometry=edges
				edges=[]
			if mat==0 and source in ["wheat/homes.bin","wheat/village.bin"]:
				if not forest.has(chart_slot):
					forest[chart_slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
				for batch in [geometry,edges]:
					if batch.is_empty():continue
					for ch in 3:forest[chart_slot][ch].append_array(batch[ch])
				continue
			if timber:
				var tips = on_branches(source,rows[i+1],geometry[0])
				if not tips.is_empty():
					meshes.append([tips])
			if not edges.is_empty():
				v.append_array(edges[0])
				n.append_array(edges[1])
				c.append_array(edges[2])
			v.append_array(geometry[0])
			n.append_array(geometry[1])
			c.append_array(geometry[2])
			if v.size() >= limit:
				for start in range(0, v.size(), limit):
					var end = mini(v.size(), start + limit)
					meshes.append(surface(v.slice(start, end), n.slice(start, end),
						c.slice(start / 3 * 4, end / 3 * 4), mat))
				v.clear()
				n.clear()
				c.clear()
		if not v.is_empty():
			meshes.append(surface(v, n, c, mat))
	for slot in forest:
		var chunk = forest[slot]
		if chunk[0].is_empty():continue
		var output=surface(chunk[0],chunk[1],chunk[2],slot)
		if slot==stone_lane.slot:output[0][Mesh.ARRAY_TEX_UV]=chunk[3]
		if chunk.size()==5:
			output[0][Mesh.ARRAY_TEX_UV]=chunk[3]
			output[0][Mesh.ARRAY_TEX_UV2]=chunk[4]
		if chunk.size()==7:finishes.apply(output[0],chunk)
		if slot==west_trim or slot==kasa_roads.slot:
			output[0][Mesh.ARRAY_TEX_UV]=chunk[3].to_vector2_array()
			output[0][Mesh.ARRAY_TEX_UV2]=chunk[4].to_vector2_array()
		meshes.append(output)
	if moving.has("fogport:556"):
		preload("res://terrain/places/fog_tower.gd").new().door(moving)
	Inn.split(moving)
	for uid in moving:
		var active_entry = moving[uid]
		# Older door cuts captured the overlapping plaster on the leaf.
		if uid.begins_with("coast:") and active_entry[1].has(0):
			preload("res://terrain/hand/coast_plaster.gd").remove_chips(active_entry[1][0])
		var gate = active_entry[0]
		if uid.begins_with("oasis:") and str(gate[0]) in ["116","16611"]:continue
		if (survey or uid.begins_with("leaf:")) and str(gate[0]) in StationSurvey.CLOSED.get(uid.get_slice(":",0),[]):continue
		# The station replaces the middle 18.8 metres of the freight shed.
		if uid.begins_with("leaf:") and str(gate[0])=="1929" and gate[3]>7099.5 and gate[3]<7118.3:continue
		if shop_skin.front(gate):continue
		if uid.begins_with("leaf:") and homes.homes.has(str(gate[0])):
			meshes.append([gate,homes.leaf(gate),-1])
			continue
		# Queue only arrays and material slots. The headless renderer cannot
		# allocate meshes here while the scene thread is freeing old cells.
		var panels := []
		# Of the six sliding pairs on 91, only the main entrance is 3 m wide.
		if uid.begins_with("oldcity:") and str(gate[0])=="91" and gate[6]==3. and int(gate[8]) in [3,4]:
			var side="left" if gate[8]==3 else "right"
			var door_file=FileAccess.open("res://terrain/places/terminal91_"+side+".bin",FileAccess.READ)
			var door=surface(block(door_file),block(door_file),block(door_file),terminal_slot)
			door[0][Mesh.ARRAY_VERTEX]=door[0][Mesh.ARRAY_VERTEX]*entries.hinge_frame(gate)
			meshes.append([gate,[door],terminal_slot])
			continue
		if SHOP_DOOR.WOOD.has(str(gate[0])):
			var baked = shop_joinery.cached_surfaces(gate)
			if baked:
				panels = [[baked[1],shop_start+2],[baked[2],shop_start+4]]
			meshes.append([gate,panels,-1])
			continue
		for material_index in active_entry[1]:
			var chunks = active_entry[1][material_index]
			if uid.begins_with("oldcity:") and str(gate[0])=="91" and int(gate[8]) in [3,4]:
				Terminal.close_seams(gate,chunks)
			if uid.begins_with("leaf:"):
				if material_index==0:bend_shops.finish_door(int(gate[0]),chunks)
				elif material_index==1:bend_shops.door_glass(int(gate[0]),chunks)
				if str(gate[0])=="864":diner.front(gate,chunks)
			var arr = surface(chunks[0],chunks[1],chunks[2],material_index)
			# Store door vertices at their actual pivot instead of rotating
			# the full island coordinates against a second large translation.
			arr[0][Mesh.ARRAY_VERTEX] = arr[0][Mesh.ARRAY_VERTEX] * entries.hinge_frame(active_entry[0])
			panels.append(arr)
		if uid.begins_with("sylvan:") and gate[0]=="137":
			gate=gate.duplicate()
			preload("res://terrain/places/sylvan.gd").move_origin(gate)
		if uid.begins_with("snowgate:"):
			if gate[0]=="2312":continue
			if snow_cladding.MOVES.has(gate[0]):
				var shift=snow_cladding.MOVES[gate[0]]
				gate=gate.duplicate()
				gate[1]+=shift.x
				gate[3]+=shift.z
		if uid.begins_with("onsen:") and gate[0]=="226":
			gate=gate.duplicate()
			gate[1]+=Inn.SHIFT.x
			gate[2]+=Inn.SHIFT.y
			gate[3]+=Inn.SHIFT.z
		if uid.begins_with("westbay:"):gate = westbay.door(gate)
		if uid.begins_with("star:"):gate = preload("res://terrain/places/star_fronts.gd").door(gate)
		gate=porch.door(uid.get_slice(":",0),gate)
		meshes.append([gate,panels,-1])
	return meshes

func door_mesh(gate, panels: Array) -> ArrayMesh:
	if panels.is_empty() and SHOP_DOOR.WOOD.has(str(gate[0])):
		# A changed survey can invalidate the baked leaf. Carve its exact
		# replacement here too, never on the atlas reader.
		return shop_joinery.carve(gate,materials[shop_start+2],materials[shop_start+4])
	var mesh := ArrayMesh.new()
	for panel in panels:
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,panel[0])
		mesh.surface_set_material(mesh.get_surface_count()-1,materials[panel[1]])
	return mesh

var station_grove=preload("res://terrain/stations/spruce.gd").new()
func tree_model(kind: String, variant: int, far: bool, skyline: bool=false):
	if kind=="station_round":
		var plaza_id="station_round.%s.%s"%[variant,far]
		if not tree_cache.has(plaza_id):
			tree_cache[plaza_id]=preload("res://terrain/stations/trees.gd").plaza(tree_model("round",variant,far))
		return tree_cache[plaza_id]
	if kind=="station_fir":
		var tree_id="station_fir.%s.%s"%[variant,far]
		if not tree_cache.has(tree_id):
			tree_cache[tree_id]=TREES.fit(station_grove.model(crops,"fir",variant,far))
		return tree_cache[tree_id]
	if kind.begins_with("kasa_"):return preload("res://terrain/places/kasa_boughs.gd").model(tree_cache,int(kind.right(1)),2 if skyline else int(far),variant)
	if far and (skyline or atlas_crowns or flight_radius()>0.):
		var outside=get_parent().get_node_or_null("forest97")
		var alias={"fir":"pine","canopy":"round"}.get(kind,kind)
		var id=outside.species.find(alias) if outside else -1
		if id>=0:return outside._mesh(id,2,variant)
	var key := "%s.%s.%s" % [kind, variant, far]
	if not tree_cache.has(key):
		tree_cache[key] = TREES.fit(tree_models.model(crops, kind, variant, far))
	return tree_cache[key]

# A town grove can span 136 m. LOD and culling operate on smaller stands,
# keeping the source variant, survey transform and all trees in the stand.
func tree_detail(parent):
	for node in parent.get_children():
		var box:AABB=node.get_meta("stand")
		var d:=stream_eye.distance_to(stream_eye.clamp(box.position,box.end))
		var old:int=node.get_meta("tier",-1)
		var tier:=0 if d<scenery_scale*(78. if old==0 else 61.) else 1
		if tier>0 and (atlas_crowns or flight_radius()>0. or d>scenery_scale*(148. if old==2 else 172.)):
			tier=2
		if old==tier:continue
		node.set_meta("tier",tier)
		node.multimesh.mesh=tree_model(node.get_meta("kind"),node.get_meta("variant"),tier>0,tier==2)
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if tier==0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

var wild_stems = preload("res://look/wild_stems.gd").new()

func grove(parent, groups, _distance, cell):
	wild_stems.prune(groups, districts, cell)
	if cells[cell][2] in [11316854,11398145]:
		# These four trunks stood in the new cut or in the river path.
		# Keep the remaining mature trees on the uncut upper bank.
		for kind in groups:
			for j in range(groups[kind].size()-1,-1,-1):
				var tree=groups[kind][j]
				var p=Vector2(tree[0],tree[2])
				if p in [Vector2(25051.,7226.7),Vector2(25052.3,7232.),Vector2(25035.5,7191.),Vector2(25039.1,7192.4)]:
					groups[kind].remove_at(j)
				elif p==Vector2(25034.,7184.):tree[1]=19.96
	# #740 moved 11082 into this old tree site. Only the southern
	# tree at (7292.9, 8539.4) remains in the new courtyard plan.
	if cells[cell][2]==17526756 and groups.has("round"):
		var trees:Array=groups["round"]
		for j in range(trees.size()-1,-1,-1):
			if absf(trees[j][0]-7295.)<.01 and absf(trees[j][2]-8532.8)<.01:
				trees.remove_at(j)
			elif absf(trees[j][0]-7292.9)<.01 and absf(trees[j][2]-8539.4)<.01:
				# The survey still has the old, higher bank under this trunk.
				trees[j][1]=get_parent().height_at(trees[j][0],trees[j][2])
	for tree in groups.get("birch",[]):
		if absf(tree[0]-7358.8)<.01 and absf(tree[2]-8663.6)<.01:tree[1]=67.077
	# Keep the transplanted courtyard tree clear of 12239's new kitchen.
	for row in groups.get("round",[]):
		if absf(row[0]-6570.2)<.02 and absf(row[2]-7006.7)<.02:
			row[2]=7002.8
			row[1]=79.22
	preload("res://terrain/places/kasa_boughs.gd").grove(groups)
	# Thaw the southern edge of the snow belt without drawing a line
	# through a stand. Keep the full shape and the surveyed trunk position.
	for winter in ["snowfir", "snowbirch"]:
		if not groups.has(winter):
			continue
		var green := "fir" if winter=="snowfir" else "birch"
		var keep := []
		for row in groups[winter]:
			var pos := Vector2(row[0], row[2])
			# Low trees in the west gully shed their baked-white crowns
			# earlier. The shared leaf shader adds back partial frost.
			var melt := smoothstep(3200., 3400., pos.y)
			if absf(pos.x-11082.) < 234. and pos.y < 3400.:
				var elevation := float(row[1])+clampf((3820.-pos.y)*.052,-20.,25.)
				var valley := (1.-smoothstep(115.,234.,absf(pos.x-11082.)))*smoothstep(2860.,3040.,pos.y)
				melt = maxf(melt, valley*(1.-smoothstep(188.,238.,elevation)))
			if pos.x >= 10900. and pos.x <= 11810. and posmod(hash(pos), 1000) < 1000. * melt:
				if not groups.has(green):
					groups[green] = []
				groups[green].append(row)
			else:
				keep.append(row)
		if keep.is_empty():
			groups.erase(winter)
		else:
			groups[winter] = keep
	if survey and cells[cell][0].grow(170.).has_point(StationSurvey.ORIGINS[1]):
		var conifers=[]
		for name in ["fir","round","orange_t","birch","lime","canopy","阔叶树","橙黄秋叶树"]:
			if not groups.has(name):continue
			var remaining=[]
			for tree in groups[name]:
				var pos=Vector2(tree[0],tree[2])
				var distance=pos.distance_to(Vector2(3987.,7840.))
				if distance>138.+posmod(hash(pos),25) or tree[3]<1.5:
					remaining.append(tree)
					continue
				if Rect2(3956.,7794.,58.,100.).has_point(pos) or Rect2(3982.,7775.,29.,163.).has_point(pos):continue
				var stem=tree.duplicate()
				stem[4]=maxf(stem[4],clampf(stem[3]*4.75,12.,22.))
				if distance>42.:stem[3]*=1.+.14*smoothstep(42.,70.,distance)
				conifers.append(stem)
			if remaining.is_empty():groups.erase(name)
			else:groups[name]=remaining
		if not conifers.is_empty():
			if not groups.has("fir"):groups["fir"]=[]
			groups["fir"].append_array(conifers)
	# The original town packet also places a trunk under the plaza tree at
	# (6108.38,10882.14). Match roots horizontally as paving changed grade.
	if groups.has("round"):
		for k in [0,2]:
			if k!=0 and not survey:continue
			if not cells[cell][0].grow(120.).has_point(StationSurvey.ORIGINS[k]):continue
			var plaza=[]
			var keep=[]
			for row in groups.round:
				var point=Vector2(row[0],row[2])
				var duplicate=false
				for root in preload("res://terrain/stations/trees.gd").ROWS[k]:
					if point.distance_squared_to(Vector2(root[0],root[2]))<.16:
						duplicate=true
						break
				if duplicate:continue
				if k==2 and point.distance_to(Vector2(6100.11,10864.06))<.4:
					plaza.append(row)
				else:keep.append(row)
			groups.round=keep
			if not plaza.is_empty():groups["station_round"]=plaza
			break
	for species in groups:
		var data: Array = groups[species]
		if data.is_empty():continue
		if StationSurvey.area(cells[cell][0])>=0:
			var k=StationSurvey.area(cells[cell][0])
			if k==0:
				data=data.filter(func(r):return not Rect2(9294,7077,72,76).has_point(Vector2(r[0],r[2])))
			else:
				data=data.filter(func(r):return not StationSurvey.retired(Vector3(r[0],r[1],r[2]),k,false))
			if data.is_empty():continue
		if TREES.near_workshop(data[0][0],data[0][2]):
			data = data.filter(func(r):return not TREES.workshop(r[0],r[2],r[3]))
		if data.is_empty():continue
		var kind = {"白桦":"birch", "橙黄秋叶树":"orange_t", "针叶树":"pine", "阔叶树":"round"}.get(species, species)
		var variant := posmod(hash(Vector2(data[0][0],data[0][2])),4)
		if species=="round":data=wild_stems.without_station_stems(data,districts,cell)
		var stands:={}
		for row in data:
			var loc:=Vector2i(floori(row[0]/40.),floori(row[2]/40.))
			if not stands.has(loc):stands[loc]=[]
			stands[loc].append(row)
		for stand in stands.values():
			var root_pos := Vector2(stand[0][0],stand[0][2])
			var local_kind := TREES.spring_species(kind,root_pos,regions.get("cherry",Rect2()))
			if survey and local_kind=="fir" and root_pos.distance_to(Vector2(3987.,7840.))<178.:
				local_kind="station_fir"
			add_stand(parent,species,local_kind,variant,stand)
	tree_detail(parent)

func add_stand(parent,species,kind,variant,data):
	var forest = MultiMesh.new()
	forest.transform_format = MultiMesh.TRANSFORM_3D
	forest.instance_count = data.size()
	var box:=AABB(Vector3(data[0][0],data[0][1],data[0][2]),Vector3.ZERO)
	for j in data.size():
		var row = data[j]
		var basis = Basis(Vector3.UP, row[5]).scaled(Vector3(row[3], row[4], row[3]))
		var origin := Vector3(row[0],row[1],row[2])
		# 樱花车站四周的绿树照设计图画小一圈，不会连成一面墙挡住樱花。樱花树不动
		if kind=="round":
			var gap:=Vector2(row[0]-21448.,row[2]-13106.).length()
			if gap<330.:basis=basis.scaled(Vector3.ONE*lerpf(.82,1.,smoothstep(170.,330.,gap)))
		# Sandpost 11349: transplant the one acacia rooted on the new
		# stair into the sandy garden, retaining its size and orientation.
		if species == "acacia" and origin.distance_squared_to(Vector3(12338.57,97.249,6783.03)) < .0025:
			origin = Vector3(12338.16,97.46,6780.39)
		box=box.expand(origin).expand(origin+Vector3.UP*row[4])
		forest.set_instance_transform(j, Transform3D(basis, origin))
	var node = MultiMeshInstance3D.new()
	node.multimesh = forest
	node.set_meta("kind",kind)
	node.set_meta("variant",variant)
	node.set_meta("stand",box)
	node.extra_cull_margin = 3.
	parent.add_child(node)

func update_star(eye: Vector3):
	if not regions.has("star"):return
	var world = get_parent()
	if not world.get("sky"):return
	var inside = regions.star.grow(340. if city_marks else 220.).has_point(Vector2(eye.x,eye.z))
	if not inside:
		if city_marks:
			city_marks.queue_free()
			city_marks = null
		return
	if not city_marks:
		city_marks = preload("res://town/star_marks.gd").new()
		add_child(city_marks)
		city_marks.add_child(preload("res://town/star_shows.gd").new())
	materials[5].set_shader_parameter("rain",world.sky.rain)
	materials[6].set_shader_parameter("hour",world.sky.hour)
	materials[6].set_shader_parameter("day",world.sky.day)

func _process(_dt):
	var camera = get_viewport().get_camera_3d()
	if camera:
		if is_instance_valid(direct_a08):direct_a08.follow(camera.global_position,get_parent(),scenery_scale,horizon_scale,flight_radius())
		var rolled:float=get_parent().get_meta("storm_furl",0.)
		sail_phase=fposmod(sail_phase+_dt*.24*(1.-rolled),TAU)
		if sail_slot>=0:
			materials[sail_slot].set_shader_parameter("roll",rolled)
			materials[sail_slot].set_shader_parameter("spin",sail_phase)
		island.follow(camera,_dt)
		entries.tick(camera.global_position,_dt)
		update_star(camera.global_position)
		homes.daylight(self,camera)
		if get_parent().get("sky")!=null:fleet.daylight(get_parent().sky.day)
	var start = Time.get_ticks_usec()
	while Time.get_ticks_usec() - start < 1750:
		if uploading.is_empty():
			lock.lock()
			if results.is_empty():
				lock.unlock()
				return
			var output = results.pop_front()
			var resume = results.size() == 9
			lock.unlock()
			if resume:
				wake.post()
			if not String(output[3]).is_empty():
				_mai_batch2_hold_result(int(output[0]),int(output[2]),output[3])
				continue
			uploading = [output[0],output[1],Node3D.new(),output[2]]
		var key = uploading[0]
		var parent = uploading[2]
		if _mai_batch2_ground_key(int(key)) and int(uploading[3])!=mai_batch2_generation:
			parent.free()
			uploading.clear()
			continue
		if not wanted.has(key) or (key < 0 and active.has(~key) and wanted.has(~key)):
			parent.free()
			uploading.clear()
			continue
		if key >= 0 and cells[key][1] == 3:
			grove(parent, uploading[1],wanted[key], key)
		elif not uploading[1].is_empty():
			var item = uploading[1].pop_back()
			if item.size()==2 and item[1]==-11089:
				for row in item[0]:
					preload("res://terrain/places/mai_shutters.gd").new().mount(parent,row,materials[chart_slot])
				continue
			if item.size()==2 and item[1]==-11040:
				preload("res://terrain/places/mai_verges.gd").leaves(parent,item[0],quality)
				continue
			if item.size()==6:
				fleet.park(parent,item,get_parent().get("sky"))
				continue
			if item.size()==5:
				homes.mount(parent,item,quality)
				continue
			if item.size()==1:
				TREES.river(parent,item[0],true)
				continue
			if item.size()==3:
				item[1] = door_mesh(item[0],item[1])
				entries.mount(parent,item)
				if item[2]==terminal_slot and int(item[0][8])==3:
					Terminal.hall_floor(parent)
					Terminal.avenue(parent,self)
				if item[0][0] in ["17336","17337"] and item[0][8]==2:
					preload("res://terrain/places/tramhalls/shutter.gd").new().attach(parent,item[0])
				continue
			if item[1] == sylvan.first:
				sylvan.attach_pool(self, parent)
				continue
			var node = MeshInstance3D.new()
			var mesh = ArrayMesh.new()
			var flags=finishes.FLAGS if item[1]!=2 and item[0][Mesh.ARRAY_CUSTOM0]!=null else 0
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,item[0],[],{},flags)
			node.mesh = mesh
			if materials[item[1]] == null:
				sylvan.prepare(self)
			if item.size()==4:
				node.position=item[3]
				if item[1]==homes.slot and item[2] is String and item[2]=="pendants":
					node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if item[1]==sail_slot:node.custom_aabb=AABB(Vector3.ONE*-11.,Vector3.ONE*22.)
			node.material_override = materials[item[1]]
			# Compatibility receiver only on the ordinary Oasis opaque shell.
			if b20_shell and key>=0 and item[1]==0 and districts.has("oasis") and key>=districts["oasis"][1] and key<districts["oasis"][2]:
				node.material_override=b20_shell
			if item[1]==lake_slot and node.get_aabb().position.x>5890. and node.get_aabb().position.y>99.:
				var tender=preload("res://terrain/boats/m10_0.scn").instantiate()
				parent.add_child(tender)
				tender.rotation.y=.683
				tender.position=Vector3(5900.7,95.061,5871.5)
			# Loose leaves never stop anyone. The hedge behind them does.
			if item[1]==granary_slot+1:
				node.add_to_group("loose_leaves")
				node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if item[1]==homes.slot+2:node.add_to_group("loose_leaves")
			if item[1] in [4,5]:
				quality.distance(node,"scenery",0.,87.,14.)
				node.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			if key < 0 or cells[key][1] == 1:
				node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			parent.add_child(node)
			if not uploading[1].is_empty():
				continue
		if active.has(~key):
			active[~key].queue_free()
			active.erase(~key)
		if key >= 0:
			# A cold load can request both ranges. Once the street mesh
			# arrives the temporary facade is no longer pending.
			wanted.erase(~key)
		pending_shells.erase(key)
		active[key] = parent
		add_child(parent)
		uploading.clear()

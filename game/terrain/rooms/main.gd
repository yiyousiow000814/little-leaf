extends Node3D
## Near-field interior stream for the existing world-space facade anchors.
## No camera, input or environment ownership. World.focus is coarse (48 m);
## only the few nearby district grids require frame updates.

class District extends "res://town/interiors.gd":
	var plans := []
	var cell := Vector2i(-1,-1)
	var pending := false
	var allowance := 0
	var warm_frame := -1
	var last_area := Vector3.INF
	var a18_owned := false
	var batch_a08_ids: Dictionary = {}

	func select(which: Vector2i, ids: Array):
		var a18=site.get_node_or_null("../../entries/wheat/A18Rooms") if district=="wheat" else null
		var owned: bool=a18!=null and a18.owns("11082")
		if which == cell and owned==a18_owned:
			return
		a18_owned=owned
		cell = which
		index = []
		for id in ids:
			if district=="crane" and plans[int(id)][0]=="1978":continue
			if district=="wheat":
				var owner=plans[int(id)][0]
				# The source-ready owner set is frozen by the world before any
				# legacy cell is opened. Unavailable A08 keeps the old rooms.
				if owner in ["11084","11051","11090"] or batch_a08_ids.has(str(owner)):continue
			if a18_owned and plans[int(id)][0]=="11082":continue
			if district=="oasis" and plans[int(id)][0] in ["116","16611"]:continue
			index.append(plans[int(id)])
		last = Vector3.INF

	var capture_source := false
	var decor
	var exteriors

	func _payload(plan: Array) -> PackedByteArray:
		if district=="wheat" and preload("res://terrain/places/village_survey.gd").MAI_LANDINGS.has(plan[0]):
			return FileAccess.get_file_as_bytes("res://terrain/places/mai_"+plan[0]+".bin")
		if district=="dukou":
			var halls = preload("res://terrain/places/dukou_halls.gd")
			if halls.header.cases.has(plan[0]):return halls.blob(halls.header.cases[plan[0]][1])
		if district=="leaf" and plan[0]=="13308":
			return FileAccess.get_file_as_bytes("res://terrain/places/leafhall_room.bin")
		if district=="oldcity" and plan[0]=="91":
			return FileAccess.get_file_as_bytes("res://terrain/places/halls_91.bin")
		if district=="star" and plan[0]=="17337":
			return FileAccess.get_file_as_bytes("res://terrain/places/tramhalls/star.bin")
		if district=="leaf" and plan[0]=="1929":
			return FileAccess.get_file_as_bytes("res://terrain/places/freight22.bin")
		if district=="qiaotou" and plan[0] in preload("res://terrain/rooms/decor/qiaotou.gd").IDS:
			if not decor:
				decor=preload("res://terrain/rooms/decor/qiaotou.gd").new()
				decor.entries=site.get_node_or_null("../../entries")
			return decor.payload(plan[0])
		if district=="luoyu" and plan[0] in preload("res://terrain/rooms/decor/luoyu.gd").IDS:
			if not decor:
				decor=preload("res://terrain/rooms/decor/luoyu.gd").new()
				decor.entries=site.get_node_or_null("../../entries")
			return decor.payload(plan[0])
		if district=="wheat" and plan[0] in preload("res://terrain/rooms/decor/mai.gd").HOMES:
			if not decor:
				decor=preload("res://terrain/rooms/decor/mai.gd").new()
				decor.entries=site.get_node_or_null("../../entries")
			return decor.payload(plan[0])
		if district=="leaf":
			if not decor:decor=preload("res://terrain/rooms/decor/park.gd").new()
			var replacement: PackedByteArray=decor.payload(plan[0])
			if not replacement.is_empty():return replacement
		if district=="crane":return preload("res://terrain/rooms/crane_landings.gd").rail_payload(plan[0],super._payload(plan))
		if not capture_source and preload("res://terrain/places/porch.gd").plan.get(district,{}).has(plan[0]):
			return preload("res://terrain/places/porch.gd").room(district,plan[0])
		return super._payload(plan)

	func _bind(plan: Array, parent: Node3D):
		# Keep nearest-first order but avoid constructing four sets of
		# furniture in the same frame. Re-evaluate after movement.
		if exteriors and exteriors.waiting_at(Vector3(plan[1],plan[2],plan[3])):
			pending = true
			return
		if allowance == 0:
			pending = true
			return
		allowance -= 1
		super._bind(plan,parent)
		if district=="canopy" and plan[0]=="8630":
			preload("res://terrain/rooms/decor/fiddle.gd").mount(occupants[plan[0]])
		if district=="coast":preload("res://terrain/rooms/decor/market.gd").mount(occupants[plan[0]],plan[0])
		if decor:
			decor.decorate(occupants[plan[0]],plan[0],layers[plan[0]])

	func warm():
		# At the edge of a populated 24 m cell, prepare the district
		# directory first, then its print textures on another frame.
		# Never touch the live GPU resources from a background thread.
		if warm_frame == Engine.get_process_frames():
			return
		warm_frame = Engine.get_process_frames()
		if furniture.region != district:
			furniture._load_plan(district)
		elif furniture.paints.is_empty():
			furniture._palette()

	func refresh(eye: Vector3):
		allowance = 1
		pending = false
		focus(eye)
		if decor:
			decor.refresh(occupants, lights, eye)
			if district=="leaf":decor.station.warm(plans,eye)
		if pending:
			last = Vector3.INF
			sample = Vector3.INF


const DATA := "res://terrain/rooms/areas.bin"
var file: FileAccess
var origin := 0
var step := 0
var bounds := {}
var zones := {}
var active := {}
var cells := {}

func _ready():
	file = FileAccess.open(DATA,FileAccess.READ)
	var meta = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	origin = file.get_position()
	step = int(meta[0])
	zones = meta[1]
	for key in zones:
		var row = zones[key]
		var lo := Vector3(row[0]*step,row[1],row[2]*step)
		var hi := Vector3((row[3]+1)*step,row[4],(row[5]+1)*step)
		bounds[key] = AABB(lo,hi-lo).grow(55.)
	set_process(false)

func _exit_tree():
	set_process(false)
	for local in active.values():
		if local.decor:local.decor.station.finish_job()
	active.clear()
	cells.clear()
	file = null

func _read(key: String):
	var row = zones[key]
	file.seek(origin+int(row[6]))
	var raw := file.get_buffer(int(row[7])).decompress(int(row[8]),FileAccess.COMPRESSION_DEFLATE)
	var table := {}
	# The static area builder assumed four ordinary floors for Star tower.
	# Resolve the actual id once per district load, including high-altitude starts.
	var tower_id := -1
	var top := 0.
	if key=="star":
		var source := FileAccess.open("res://town/interior_data/star.bin",FileAccess.READ)
		var plans: Array = JSON.parse_string(source.get_buffer(source.get_32()).get_string_from_utf8())
		for i in plans.size():
			if plans[i][0]=="176":
				tower_id=i
				top=float(plans[i][2])+District.STAR_TOWER_HEIGHT+5.
				break
	for item in JSON.parse_string(raw.get_string_from_utf8()):
		if tower_id>=0 and item[4].has(float(tower_id)):item[3]=maxf(item[3],top)
		var cell := Vector2i(item[0],item[1])
		# The cell index used unraised ground floors for two timber lookouts.
		var towers: Dictionary = preload("res://terrain/places/lookout.gd").TOWERS
		if towers.has(key):
			var tower: Array = towers[key]
			var location: Vector3 = tower[2]
			if Rect2(Vector2(cell*step),Vector2.ONE*step).grow(21.).has_point(Vector2(location.x,location.z)):
				item[3]+=tower[1]
		table[cell] = item
	if key=="snow":preload("res://terrain/rooms/snow_school.gd").cover(table,step)
	if key=="crane":preload("res://terrain/rooms/crane_landings.gd").cover(table)
	if key in ["crane","cedar"]:preload("res://terrain/rooms/crane_landings.gd").barn(key,table,row[10],step)
	cells[key] = table

# Called only after the exact A18 author scenes are mounted. Remove just the
# superseded generic 11082 occupant, including its collider and hinge records.
func claim_a18_11082(owner):
	if not owner.owns("11082") or not active.has("wheat"):return
	var local: District=active.wheat
	if local.occupants.has("11082"):
		var old: Node3D=local.occupants["11082"]
		old.get_parent().remove_child(old)
		old.queue_free()
		local.occupants.erase("11082")
		local.hinges.erase("11082")
		if local.tracks:local.tracks.live.erase("11082")
		local.layers.erase("11082")
	local.index=local.index.filter(func(plan):return plan[0]!="11082")
	local.cell=Vector2i(-1,-1)
	local.last=Vector3.INF
	local.sample=Vector3.INF

func _drop(key: String):
	if active.has(key):
		if active[key].decor:active[key].decor.station.finish_job()
		var site: Node3D = active[key].site
		site.hide()
		site.queue_free()
		active.erase(key)

func focus(eye: Vector3):
	for key in bounds:
		if bounds[key].has_point(eye):
			if not cells.has(key):
				_read(key)
		elif cells.has(key):
			_drop(key)
			cells.erase(key)
	set_process(not cells.is_empty())
	_near(eye)

func _process(_delta: float):
	var camera := get_viewport().get_camera_3d()
	if camera:
		_near(camera.global_position)

func _near(eye: Vector3):
	var here := Vector2i(floori(eye.x/step),floori(eye.z/step))
	for key in cells:
		var info = cells[key].get(here)
		var found: bool = info != null and eye.y >= info[2] and eye.y <= info[3]
		if not found and not active.has(key):
			continue
		if not active.has(key):
			var site := Node3D.new()
			site.name = "Rooms_"+key
			add_child(site)
			var rooms := District.new()
			rooms.exteriors=get_node_or_null("../places")
			var batch = get_parent().get("mai_batch2")
			if key=="wheat" and rooms.exteriors and is_instance_valid(batch) and batch.install_valid:
				var ids = rooms.exteriors.get("a08_ready_ids")
				if ids is Dictionary and ids.size()==11:rooms.batch_a08_ids=ids
				else:push_error("Maiqiu A08 frozen room ownership snapshot incomplete")
			rooms.setup(site,key)
			if key in ["luoyu","qiaotou"]:
				var moves=preload("res://terrain/places/village_survey.gd").survey(key).get("moves",{})
				for plan in rooms.index:
					if moves.has(plan[0]):
						plan[1]+=moves[plan[0]][0]
						plan[3]+=moves[plan[0]][1]
			if key=="wheat":
				var moves=preload("res://terrain/places/village_survey.gd").MAI_MOVES
				for plan in rooms.index:
					if moves.has(plan[0]):
						plan[1]+=moves[plan[0]].x
						plan[3]+=moves[plan[0]].z
			if key=="onsen":
				var inn=preload("res://terrain/places/onsen_inn.gd")
				for plan in rooms.index:
					if plan[0]=="226":
						plan[1]=inn.FRONT.x
						plan[2]=inn.FRONT.y
						plan[3]=inn.FRONT.z
			if key=="dukou":
				var shift = preload("res://terrain/places/dukou_halls.gd").SHIFT
				for plan in rooms.index:
					if plan[0]=="11202":
						plan[1]+=shift.x
						plan[3]+=shift.z
			if key=="snowgate":
				var moves=preload("res://terrain/hand/snowgate.gd").MOVES
				for plan in rooms.index:
					if moves.has(plan[0]):
						plan[1]+=moves[plan[0]].x
						plan[3]+=moves[plan[0]].z
			if key=="leaf":
				for plan in rooms.index:
					if plan[0]=="13308":plan[2]=70.1
			if key=="fogport":
				for plan in rooms.index:
					if plan[0]=="17336":
						# Map-local walls, fixtures and collision rotate as a single unit.
						plan[1]=24436.9
						plan[3]=13412.
						plan[4]=-1.
						plan[5]=0.
			rooms.warm_frame = Engine.get_process_frames()
			for lamp in rooms.lights:
				lamp.light_energy = .94
				get_node("/root/Quality").lamp(lamp,true,lamp==rooms.lights[0])
				lamp.shadow_bias = .04
				lamp.shadow_normal_bias = .65
				lamp.light_size = .12
				lamp.shadow_blur = 1.48
			rooms.plans = rooms.index
			assert(rooms.plans.size() == int(zones[key][9]))
			active[key] = rooms
		var local: District = active[key]
		if not found:
			# Guard against a slow boundary crossing where focus() would
			# otherwise keep stale rooms for one more sampling interval.
			if not local.occupants.is_empty():
				local.last = Vector3.INF
			local.select(Vector2i(-2,-2),[])
		else:
			local.last_area = eye
			var targets=info[4]
			var trim=preload("res://terrain/stations/trim.gd")
			if (key=="leaf" or trim.enabled()) and trim.CLOSED.has(key):
				targets=targets.filter(func(i):return str(local.plans[int(i)][0]) not in trim.CLOSED[key])
			local.select(here,targets)
		local.refresh(eye)
		var sky = get_parent().get("sky")
		if sky and sky.rain > 0.:
			preload("res://terrain/rooms/shelter.gd").register(local,sky.drops)
		if found and local.occupants.is_empty() and local.furniture.paints.is_empty():
			local.warm()
		# Keep a district's reusable furniture palette through short gaps,
		# then release the bank, surface resources and fixtures together.
		if not found and local.last_area.distance_squared_to(eye) > 32. * 32.:
			_drop(key)

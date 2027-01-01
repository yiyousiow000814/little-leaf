extends "res://terrain/stream_quality.gd"
## Wheat village doors use the same world-space pivots as the connected shells.
const Leaves = preload("res://wheat/entry_leaves.gd")
const VILLAGES = ["wheat", "dongcha", "dukou", "huwei", "luoyu", "nanmai", "qiaotou"]
var regions := {}
var active := {}
var eye := Vector3.ZERO

func _ready():
	for slug in VILLAGES:
		var folder = "res://wheat/" if slug == "wheat" else "res://wheat/"+slug+"/"
		var info = JSON.parse_string(FileAccess.get_file_as_string(folder+"village.json"))
		if slug in ["luoyu","qiaotou"]:
			var moves=preload("res://terrain/places/village_survey.gd").survey(slug).get("moves",{})
			for id in moves:
				for door in info.entries[id]:
					door[0]+=moves[id][0]
					door[2]+=moves[id][1]
		if slug=="wheat":
			# The swallows come and go above the latched lower leaf.
			info.entries["13607"][0][7]=true
			var survey=preload("res://terrain/places/village_survey.gd")
			for id in survey.MAI_MOVES:
				for door in info.entries[id]:
					door[0]+=survey.MAI_MOVES[id].x
					door[2]+=survey.MAI_MOVES[id].z
			for id in ["11082","11084","11051","11090"]:info.entries.erase(id)
			for id in survey.MAI_LANDINGS:info.entries[id][0][1]-=survey.MAI_LANDINGS[id]
		if slug=="dukou":preload("res://terrain/places/dukou_halls.gd").entries(info.entries)
		var area := Rect2(info.origin[0],info.origin[1],info.size[0],info.size[1])
		var low := INF
		var high := -INF
		for spans in info.entries.values():
			for span in spans:
				low = minf(low,span[1])
				high = maxf(high,span[1]+span[5])
		regions[slug] = [area,info.entries,low,high]
	set_process(false)

func _stream(world_eye: Vector3):
	eye = world_eye
	var xz := Vector2(eye.x,eye.z)
	for slug in regions:
		var region = regions[slug]
		var radius := scenery_scale * (HOUSE_DETAIL + (HOUSE_GRACE if active.has(slug) else 0.))
		if eye.y < region[2]-radius or eye.y > region[3]+radius or not region[0].grow(radius).has_point(xz):
			if active.has(slug):
				active[slug][0].queue_free()
				active.erase(slug)
			continue
		if active.has(slug):
			continue
		var root := Node3D.new()
		root.name = slug
		add_child(root)
		var leaves = Leaves.new()
		leaves.wood.albedo_color = Color.WHITE if slug=="wheat" else Color(.565,.565,.575)
		# The world shell bank binds by district, not by individual home.
		# All hinges are absolute, including 230701 in the 2307 building.
		var homes := {}
		for key in region[1]:
			homes["2307" if key == "230701" else key] = root
		leaves.setup({"info":{"entries":region[1]}, "homes":homes})
		# At skyline distances only the low-detail solid hull is present.
		for portal in leaves.rows:
			for blade in portal[1]:
				quality.distance(blade,"scenery",0.,HOUSE_DETAIL)
		if slug=="wheat":
			root.add_child(preload("res://terrain/places/mai_sample.gd").new())
			root.add_child(preload("res://terrain/places/mai_slope.gd").new())
			root.add_child(preload("res://terrain/places/mai_stone.gd").new())
		if slug == "qiaotou":
			_tea_sill(root,region[1]["2012"][0])
		active[slug] = [root,leaves]
	set_process(not active.is_empty())

func _process(delta):
	# The terrain refreshes LODs in 48 m strides. Hinges need the current
	# eye on every frame to open in the original 2.47 m approach zone.
	var camera := get_viewport().get_camera_3d()
	if camera:
		eye = camera.global_position
	if active.has("wheat"):
		active.wheat[0].get_node("Sample11082").follow(eye,get_parent())
		active.wheat[0].get_node("SlopeHomes").follow(eye,get_parent())
		active.wheat[0].get_node("Stone11090").follow(eye,get_parent())
	for row in active.values():
		row[1].focus(eye,delta)

# The existing street ends at 78.611 m, 39 cm above the sunken entrance.
# A single stone sill bridges the drop before the three interior steps.
func _tea_sill(parent: Node3D, door: Array):
	var sill := MeshInstance3D.new()
	sill.name = "TeaHouseSill"
	var stone := BoxMesh.new()
	stone.size = Vector3(door[4]-.06,.18,.44)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("646057")
	stone.material = mat
	sill.mesh = stone
	sill.rotation.y = -door[3]
	sill.position = Vector3(door[0],door[1],door[2])+sill.basis*Vector3(0,.102,-.22)
	quality.distance(sill,"scenery",0.,HOUSE_DETAIL)
	parent.add_child(sill)
	var body := StaticBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	var volume := BoxShape3D.new()
	volume.size = stone.size
	var shape := CollisionShape3D.new()
	shape.shape = volume
	body.add_child(shape)
	sill.add_child(body)

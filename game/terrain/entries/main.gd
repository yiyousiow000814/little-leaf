extends "res://terrain/stream_quality.gd"
## Wheat village doors use the same world-space pivots as the connected shells.
const Leaves = preload("res://wheat/entry_leaves.gd")
const VILLAGES = ["wheat", "dongcha", "dukou", "huwei", "luoyu", "nanmai", "qiaotou"]
var regions := {}
var active := {}
var eye := Vector3.ZERO
var a18_pending_drop := false
var batch_a08_ids: Dictionary = {}
var batch_entry_failed := false

func _batch() -> Node:
	return get_parent().get("mai_batch2")

func _batch_ready() -> bool:
	var batch = _batch()
	return is_instance_valid(batch) and batch.is_ready()

func _snapshot_a08() -> Dictionary:
	var batch = _batch()
	if not is_instance_valid(batch) or not batch.install_valid:return {}
	var places = get_parent().get_node_or_null("places")
	if places == null:return {}
	var ids = places.get("a08_ready_ids")
	if ids is Dictionary and ids.size()==11:return ids
	push_error("Maiqiu A08 frozen ownership snapshot incomplete")
	return {}

func _ready():
	batch_a08_ids = _snapshot_a08()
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
				if slug=="wheat":
					var a18 = active[slug][0].get_node_or_null("A18Rooms")
					if a18 and not a18.can_unload():
						a18_pending_drop=true
						continue
					a18_pending_drop=false
				var retired: Node3D = active[slug][0]
				if slug=="wheat":remove_child(retired)
				retired.queue_free()
				active.erase(slug)
			continue
		if active.has(slug):
			if slug=="wheat":a18_pending_drop=false
			continue
		if slug=="wheat":
			if batch_entry_failed:continue
			var batch_ready := _batch_ready()
			var wheat := _build_wheat(batch_ready)
			if wheat.is_empty() and batch_ready:
				# The active pair can already own cut terrain and paving.
				# Do not remount the conflicting old whole 11090 yard.
				batch_entry_failed=true
				_batch().reject_entries("future wheat entry mount failed")
				continue
			if not wheat.is_empty():_commit_wheat(wheat)
			else:push_error("Maiqiu could not mount the legacy entry root")
			continue
		var root := Node3D.new()
		root.name = slug
		add_child(root)
		var leaves = _mount_leaves(root,slug,region[1])
		if slug == "qiaotou":
			_tea_sill(root,region[1]["2012"][0])
		active[slug] = [root,leaves]
	set_process(not active.is_empty())

# Reuse the original leaf constructor/range for every district.
func _mount_leaves(root: Node3D, slug: String, table: Dictionary):
	var leaves = Leaves.new()
	leaves.wood.albedo_color = Color.WHITE if slug=="wheat" else Color(.565,.565,.575)
	var homes := {}
	for key in table:
		homes["2307" if key == "230701" else key] = root
	leaves.setup({"info":{"entries":table}, "homes":homes})
	for portal in leaves.rows:
		for blade in portal[1]:
			quality.distance(blade,"scenery",0.,HOUSE_DETAIL)
	return leaves

func _wheat_table() -> Dictionary:
	var table: Dictionary = regions.wheat[1].duplicate()
	# A08 source suppression uses only the complete immutable world snapshot.
	for id in batch_a08_ids:table.erase(id)
	if batch_a08_ids.has("13607"):
		for id in ["13608","13609"]:table.erase(id)
	return table

# Build synchronously. A staging root is never committed until all source
# owners have mounted. Original outer scene, pivots, and leaf API are reused.
func _build_wheat(install: bool, staging := false) -> Array:
	var root := Node3D.new()
	root.name = "MaiqiuEntryPending" if staging else "wheat"
	if install:
		# No visible or active physics owner before a complete commit.
		root.hide()
		root.process_mode=Node.PROCESS_MODE_DISABLED
	add_child(root)
	var table := _wheat_table()
	var leaves = _mount_leaves(root,"wheat",table)
	var sample=preload("res://terrain/places/mai_sample.gd").new()
	var slope=preload("res://terrain/places/mai_slope.gd").new()
	root.add_child(sample)
	root.add_child(slope)
	if install:
		var batch = _batch()
		if not is_instance_valid(batch) or not batch.is_ready() or not batch.ensure_stone(root):
			remove_child(root)
			root.queue_free()
			return []
		var a18=preload("res://terrain/entries/a18_rooms.gd").new()
		root.add_child(a18)
		if not a18.mount(slope.houses,sample.house):
			remove_child(root)
			root.queue_free()
			return []
		sample.a18=a18
		if not _staged_physics_inactive(root):
			push_error("Maiqiu staged entry root still has active physics")
			remove_child(root)
			root.queue_free()
			return []
		root.set_meta("mai_batch2_installed",true)
	else:
		root.add_child(preload("res://terrain/places/mai_stone_legacy.gd").new())
	return [root,leaves,table]

func _staged_physics_inactive(root: Node3D) -> bool:
	for body in root.find_children("*","CollisionObject3D",true,false):
		if body is PhysicsBody3D and PhysicsServer3D.body_get_space(body.get_rid()).is_valid():return false
		if body is Area3D and PhysicsServer3D.area_get_space(body.get_rid()).is_valid():return false
	return true

func _claim_a18(root: Node3D):
	var a18 = root.get_node_or_null("A18Rooms")
	if a18 and a18.owns("11082"):
		get_parent().get_node("rooms").claim_a18_11082(a18)

func _commit_wheat(row: Array):
	active.wheat=row
	_claim_a18(row[0])
	# Claim the old generic room before making the authored bodies active.
	if row[0].get_meta("mai_batch2_installed",false):
		row[0].process_mode=Node.PROCESS_MODE_INHERIT
		row[0].show()

# Called by the atomic pair before its first legacy retirement. If quality
# loaded an original root first, stage the complete replacement while the old
# root remains intact; a failed assembly must not remove any of its owners.
func ensure_batch_entries_for_ready() -> bool:
	if not _batch_ready() or batch_entry_failed:return false
	if not active.has("wheat"):return true
	var previous: Array = active.wheat
	if previous[0].get_meta("mai_batch2_installed",false):return true
	var next := _build_wheat(true,true)
	if next.is_empty():return false
	_preserve_leaf_state(previous,next)
	var old: Node3D = previous[0]
	remove_child(old)
	old.queue_free()
	next[0].name="wheat"
	_commit_wheat(next)
	return true

# Existing untouched generic doors retain their exact open progress and leaf
# rotation when the rare pre-readiness root has to be replaced.
func _preserve_leaf_state(previous: Array, next: Array):
	var old_rows: Array = previous[1].rows
	var old_table: Dictionary = previous[2]
	var new_rows: Array = next[1].rows
	var new_table: Dictionary = next[2]
	var by_owner := {}
	var cursor := 0
	for id in old_table:
		by_owner[id] = old_rows.slice(cursor,cursor+old_table[id].size())
		cursor += old_table[id].size()
	assert(cursor==old_rows.size())
	cursor=0
	for id in new_table:
		var old_group: Array = by_owner.get(id,[])
		for i in new_table[id].size():
			var row: Array = new_rows[cursor]
			if i<old_group.size():
				var prior: Array = old_group[i]
				row[4]=prior[4]
				for j in mini(row[1].size(),prior[1].size()):
					row[1][j].rotation=prior[1][j].rotation
			cursor+=1
	assert(cursor==new_rows.size())

func _process(delta):
	# The terrain refreshes LODs in 48 m strides. Hinges need the current
	# eye on every frame to open in the original 2.47 m approach zone.
	var camera := get_viewport().get_camera_3d()
	if camera:
		eye = camera.global_position
	if a18_pending_drop and active.has("wheat"):
		var a18=active.wheat[0].get_node_or_null("A18Rooms")
		if not a18 or a18.can_unload():_stream(eye)
	if active.has("wheat"):
		var a18=active.wheat[0].get_node_or_null("A18Rooms")
		if a18:a18.follow(eye,get_parent().sky)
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

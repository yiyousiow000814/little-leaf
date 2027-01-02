extends RefCounted
## In world space, +Z of the local frame points out from the door.
## Shared geometry for the playable stream and the headless traversal probe.
var by_place := {}
var active := {}
var stone := StandardMaterial3D.new()

func _init():
	by_place = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/stoops.json"))
	for index in ["stoops2", "highland_stoops", "return_stoops", "onsen_stoops", "return19_stoops", "portal20_stoops", "street21_stoops"]:
		var extra: String = "res://terrain/places/"+index+".json"
		if not FileAccess.file_exists(extra):continue
		var more: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(extra))
		for district in more:
			if not by_place.has(district):by_place[district]=[]
			by_place[district].append_array(more[district])
	for key in preload("res://terrain/places/lookout.gd").TOWERS:
		if not by_place.has(key):by_place[key]=[]
	stone.albedo_color = Color("675f55")
	stone.roughness = .91

func focus(parent: Node3D, districts: Dictionary, eye: Vector3):
	for slug in by_place:
		var region: Rect2 = districts[slug][0]
		if region.grow(parent.scenery_scale * 580.).has_point(Vector2(eye.x,eye.z)):
			if not active.has(slug):
				active[slug] = mount(parent,slug)
		elif active.has(slug):
			active[slug].queue_free()
			active.erase(slug)

func mount(parent: Node3D, slug: String):
	var holder := Node3D.new()
	parent.add_child(holder)
	preload("res://terrain/places/lookout.gd").mount(holder,slug)
	if slug=="leaf":preload("res://terrain/places/leaf_approach.gd").new().mount(holder)
	if slug in ["leaf","canopy"]:preload("res://terrain/places/forecourts.gd").new().build(holder,slug)
	if slug=="crane":preload("res://terrain/places/water_gate.gd").new().mount(holder)
	if slug=="crane":preload("res://terrain/places/moat48.gd").install(parent.get_parent())
	if slug=="antler":holder.add_child(preload("res://terrain/places/antler_walk.gd").new())
	if slug=="kasa":preload("res://terrain/places/kasa_caps.gd").mount(holder)
	if slug=="wheat":preload("res://terrain/places/wheat_sills.gd").new().mount(holder)
	if slug=="wheat":preload("res://terrain/places/mai_verges.gd").new().mount(holder)
	if slug=="onsen":preload("res://terrain/places/garden_gallery.gd").new().mount(holder)
	if slug=="onsen":preload("res://terrain/places/hill_decks.gd").new().mount(holder)
	if slug in ["onsen","kasa"]:preload("res://terrain/places/snow_sills.gd").mount(holder,slug,stone)
	if slug in ["cherry","onsen","oldcity"]:preload("res://terrain/places/portal20_rails.gd").new().mount(holder,slug,by_place.get(slug,[]))
	if slug in ["cherry","maple"]:preload("res://terrain/places/spring22.gd").mount(holder,slug,stone)
	if slug=="luoyu":preload("res://terrain/places/luoyu_verges.gd").new().mount(holder)
	if slug=="qiaotou":preload("res://terrain/places/qiaotou_verges.gd").new().mount(holder)
	var moves={}
	if slug in ["luoyu","qiaotou"]:moves=preload("res://terrain/places/village_survey.gd").survey(slug).get("moves",{})
	for row in by_place.get(slug,[]):
		if preload("res://terrain/places/porch.gd").plan.get(slug,{}).has(str(row[0])):continue
		if moves.has(str(row[0])):
			row=row.duplicate()
			row[1]+=moves[str(row[0])][0]
			row[2]+=moves[str(row[0])][1]
		if slug=="wheat":
			var survey=preload("res://terrain/places/village_survey.gd")
			var a08=parent.get("a08_ready_ids")
			if str(row[0]) in ["11082","11084","11051","11090"] or survey.MAI_LANDINGS.has(str(row[0])) or (a08 is Dictionary and a08.has(str(row[0]))):continue
			if survey.MAI_MOVES.has(str(row[0])):
				row=row.duplicate()
				row[1]+=survey.MAI_MOVES[str(row[0])].x
				row[2]+=survey.MAI_MOVES[str(row[0])].z
		if slug=="dukou" and preload("res://terrain/places/dukou_halls.gd").header.cases.has(str(row[0])):continue
		if slug=="qiaotou" and str(row[0])=="11740":continue # Use the five original dressed treads.
		if slug=="luoyu" and str(row[0])=="12314":row=preload("res://terrain/places/luoyu_verges.gd").flight(row)
		if slug=="leaf" and str(row[0])=="13308":continue # Aligned to 1925, no threshold flight.
		if slug=="star" and str(row[0])=="16695":continue # Side stairs in star_fronts.bin.
		if slug=="fogport" and str(row[0])=="10761":
			# Match the 9.62 m paved approach, not the earth 23 cm below.
			# One intermediate step at 9.66 m, from jamb to paving edge.
			row=row.duplicate()
			row[7]=9.62
			row[4]=-.19
			row[6]=1.26
			row.append_array([.51,false,-.088,.408,.27])
		var rot := Basis(Vector3.UP,-float(row[3]))
		var pivot := Vector3(row[1],row[7],row[2])
		var run: float = row[10] if row.size()>10 else .364
		var rise: float = (row[8]-row[7])/(row[9]+1)
		var sill: bool = row.size() > 11 and bool(row[11])
		# In a deep reveal the indoor floor begins behind the inner trim.
		# Set the stone's two edges separately from the flight's outer edge.
		var lip: float = row[12] if row.size() > 12 else -.088
		var heel: float = row[13] if row.size() > 13 else .408
		# Bedding goes below the lowest sampled support. It cannot change
		# tread heights, and is identical for mesh and collision.
		var filled := len(row) > 15  # Solid landing, with optional extra width on the left.
		var bed: float = row[14] if row.size() > 14 else .089
		var overlap := .0 if filled else .09
		for i in range(-1 if sill else 0, int(row[9])):
			var height: float = rise*(row[9]-i)
			var node := MeshInstance3D.new()
			var mesh := BoxMesh.new()
			mesh.size = Vector3(row[6],height+bed,run+overlap if i==0 else run)
			if i == -1:
				# A dressed stone across the recessed opening, resting on the plinth.
				var extension: float = row[15] if filled else 0.
				mesh.size = Vector3(row[6]+extension,height+bed if filled else rise+.075,heel-lip)
			node.mesh = mesh
			node.material_override = stone
			parent.get_node("/root/Quality").distance(node,"scenery",0.,104.)
			node.transform = Transform3D(rot,pivot + rot*Vector3(0,(height-bed)*.5,-row[4]-row[5]*((i+.5)*run-(.044 if i==0 and not filled else 0.))))
			if i == -1:
				node.transform = Transform3D(rot, pivot + rot*Vector3((row[6]-mesh.size.x)*.5,height-mesh.size.y*.5,-(heel+lip)*.5))
			holder.add_child(node)
			var body := StaticBody3D.new()
			body.collision_layer = 8
			body.collision_mask = 0
			body.set_meta("source","stoop")
			var shape := CollisionShape3D.new()
			var solid := BoxShape3D.new()
			solid.size = mesh.size
			shape.shape = solid
			body.add_child(shape)
			node.add_child(body)
	return holder

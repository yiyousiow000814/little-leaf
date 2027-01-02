extends RefCounted

# One draw per nearby flue. All chimneys share the same cloud of soft volumes.
var cloud: MultiMesh
var outlets := {}
var active := {}

func mount(parent: Node3D, at: Vector3) -> MultiMeshInstance3D:
	if cloud == null:
		var puff := SphereMesh.new()
		puff.radial_segments = 12
		puff.rings = 7
		puff.radius = 1.
		puff.height = 2.
		var paint := ShaderMaterial.new()
		paint.shader = preload("res://town/plume.gdshader")
		puff.material = paint
		cloud = MultiMesh.new()
		cloud.transform_format = MultiMesh.TRANSFORM_3D
		cloud.mesh = puff
		cloud.instance_count = 26
		for i in cloud.instance_count:
			cloud.set_instance_transform(i, Transform3D.IDENTITY)
		cloud.custom_aabb = AABB(Vector3(-7.,-.5,-7.), Vector3(14.,7.,14.))
	var smoke := MultiMeshInstance3D.new()
	smoke.name = "Flue"
	smoke.multimesh = cloud
	smoke.position = at
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	preload("res://quality/access.gd").current().distance(smoke,"scenery",0.,116.)
	parent.add_child(smoke)
	return smoke

static func outlet(region: String, row: Array) -> Vector3:
	var at := Vector3(row[1],row[3],row[2])
	# The snow cap is solid. Start in the opening between its two supports.
	if region == "snow":
		at += Vector3(row[4]*.51,-.34,row[5]*.51)
	return at

func focus(host: Node3D, regions: Dictionary, eye: Vector3):
	var point := Vector2(eye.x,eye.z)
	# 11063 kitchen chimney, measured at the lip of the fired-clay pot.
	if not outlets.has("wheat"):
		outlets["wheat"] = PackedVector3Array([Vector3(7366.37,74.56,8640.70)])
	for region in ["snow","kasa","wheat"]:
		if not regions.has(region) or not regions[region].grow(150.).has_point(point):
			if not active.has(region):continue
			for node in active[region].values():node.queue_free()
			active.erase(region)
			continue
		if not outlets.has(region):
			var data = JSON.parse_string(FileAccess.get_file_as_string("res://town/"+region+"/houses.json"))
			var mouths := PackedVector3Array()
			for row in data.chimneys:mouths.append(outlet(region,row))
			outlets[region] = mouths
		if not active.has(region):active[region] = {}
		var live: Dictionary = active[region]
		var mouths: PackedVector3Array = outlets[region]
		for i in mouths.size():
			var d2 := eye.distance_squared_to(mouths[i])
			if live.has(i):
				if d2 > 142.*142.:
					live[i].queue_free()
					live.erase(i)
			elif d2 < 126.*126.:
				live[i] = mount(host,mouths[i])

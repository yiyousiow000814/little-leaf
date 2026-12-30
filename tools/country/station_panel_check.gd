extends SceneTree

# Isolated in-engine S1 check. Only frame and moving leaf are mounted here.
# The separate through_walk run covers pavement, steps, stock and upstairs.
const PanelScript = preload("res://town/station/panel.gd")
var doors := []
var walk
var failures := 0

func _initialize() -> void:
	call_deferred("_run")

func _check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func _mount(h: Dictionary) -> void:
	var id := str(int(h["编号"]))
	var shop := Node3D.new()
	root.add_child(shop)
	var origin: Array = h["门面正中"]
	var r: Array = h["往右"]
	var i: Array = h["往屋里"]
	shop.transform = Transform3D(Basis(Vector3(r[0],0,r[1]).normalized(), Vector3.UP, -Vector3(i[0],0,i[1]).normalized()), Vector3(origin[0],h["地板海拔"],origin[1]))
	var original := {}
	for part in [id + "_front", id + "_glass"]:
		var node := MeshInstance3D.new()
		node.name = part
		node.mesh = load("res://town/station/meshes/" + part + ".res")
		original[part] = node.mesh
		shop.add_child(node)
	var panel := PanelScript.attach(shop, id)
	for part in original:
		var moving := panel.get_node_or_null(part + "_swing") as MeshInstance3D
		var row: Array = PanelScript.DATA[id]
		if not moving:
			_check(row[2] == 78 and part.ends_with("_glass"), part + " missing")
			continue
		var data: Array = row[4 if part.ends_with("_glass") else 3]
		var leaf := moving.mesh.surface_get_arrays(0)
		var authored: Array = original[part].surface_get_arrays(0)
		var frame: Array = shop.get_node(part).mesh.surface_get_arrays(0)
		for attr in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TANGENT, Mesh.ARRAY_COLOR, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
			var off: int = data[2] * (4 if attr == Mesh.ARRAY_TANGENT else 1)
			_check(leaf[attr] == authored[attr].slice(off, off + leaf[attr].size()), part + " vertex attribute " + str(attr))
		var restored: PackedInt32Array = leaf[Mesh.ARRAY_INDEX]
		for k in restored.size():
			restored[k] += int(data[2])
		var fixed: PackedInt32Array = frame[Mesh.ARRAY_INDEX]
		var start: int = data[4][0]
		_check(fixed.slice(0, start) + restored + fixed.slice(start) == authored[Mesh.ARRAY_INDEX], part + " triangle order")
	var frame_body := StaticBody3D.new()
	var frame_shape := CollisionShape3D.new()
	var shape: ConcavePolygonShape3D = shop.get_node(id + "_front").mesh.create_trimesh_shape()
	shape.backface_collision = true
	frame_shape.shape = shape
	frame_body.collision_layer = 8
	frame_body.add_child(frame_shape)
	shop.add_child(frame_body)
	doors.append([id, shop, panel])

func _run() -> void:
	var street: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for h in street["房子"]:
		_mount(h)
	walk = load("res://terrain/footpath.gd").new(doors[0][1])
	await physics_frame
	await physics_frame
	for side in [1., -1.]:
		for row in doors:
			var pivot = row[2]
			var shut: bool = PanelScript.DATA[row[0]][2] == 0
			var blocked: bool = walk.barrier(row[1].to_global(Vector3(pivot.centre, 0, -.085)))
			_check(blocked == shut and pivot.fraction == 0., row[0] + " rest collision")
		for step in 109:
			for row in doors:
				var pivot = row[2]
				var p: Vector3 = row[1].to_global(Vector3(pivot.centre, 0., side * (3.6 - step / 15.)))
				pivot.approach(p + Vector3.UP * 1.51, 1. / 60.)
				_check(not walk.barrier(p), row[0] + " blocked at " + str(step))
				if step == 54:
					_check(pivot.fraction == 1., row[0] + " did not open")
			await physics_frame
		for step in 90:
			for row in doors:
				row[2].approach(Vector3.ZERO, 1. / 60.)
			await physics_frame
	for row in doors:
		_check(row[2].fraction == 0., row[0] + " did not settle")
	print("S1 PANELS ", doors.size(), " shops, ", 218 * doors.size(), " capsule probes, ", failures, " failures")
	quit(1 if failures else 0)

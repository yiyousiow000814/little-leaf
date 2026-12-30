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
	var panel=PanelScript.new()
	panel.setup(h["门"])
	shop.add_child(panel)
	panel.install_shape(h["门"])
	for part in ["_door","_doorglass","_front"]:
		var node:=MeshInstance3D.new()
		node.name=id+part
		node.mesh=load("res://town/station/meshes/"+id+part+".res")
		_check(node.mesh!=null,id+part+" missing")
		if part=="_front":shop.add_child(node)
		else:panel.add_child(node)
	_check(is_equal_approx(rad_to_deg(absf(panel.rotation.y)),float(h["门"]["营业时开几度"])),id+" rest angle")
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
			var shut: bool = pivot.business_angle == 0
			var blocked: bool = walk.barrier(row[1].to_global(Vector3(pivot.centre, 0, -.085)))
			_check(blocked == shut and pivot.fraction == pivot.business_angle, row[0] + " rest collision")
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
		_check(row[2].fraction == row[2].business_angle, row[0] + " did not settle")
	# Exercise production policy for dry, wet and closed hours, including
	# passenger clearance before a leaf is allowed to shut.
	var shops = preload("res://town/station/street.gd").new()
	root.add_child(shops)
	shops.build()
	shops.solid()
	_check(shops.panels.size()==12, "twelve separate doors")
	for mode in [0,1,2,3]:
		shops.set_trading(mode!=2, mode==1)
		var count:=0
		for id in shops.doors:
			var leaf=shops.doors[id]
			for i in 90:leaf.approach(Vector3.ZERO,1./60.)
			if leaf.fraction>0.:count+=1
			if mode==2:
				var outer=leaf.get_parent().to_global(Vector3(leaf.centre,1.5,1.))
				for i in 60:leaf.approach(outer,1./60.)
				_check(leaf.fraction==0., id+" opened from outside after closing")
				var inner=leaf.get_parent().to_global(Vector3(leaf.centre,1.5,-1.))
				for i in 60:leaf.approach(inner,1./60.)
				_check(leaf.fraction==1.,id+" locked inside")
		_check(count==[9,3,0,9][mode],"mode "+str(mode)+" open "+str(count))
	print("S1 PANELS ", doors.size(), " shops, ", 218 * doors.size(), " capsule probes, ", failures, " failures")
	quit(1 if failures else 0)

# Checks the baked roof collision, movement and on-demand allocation. No visual actor.
extends SceneTree


func _initialize():
	run.call_deferred()


func run():
	var scene=load("res://town/antler.tscn").instantiate()
	root.add_child(scene)
	scene.preview=true
	var probe=Node3D.new()
	root.add_child(probe)
	probe.add_to_group("player")
	var roofs=scene.turf_meshes.duplicate()
	assert(roofs.size()==135)
	assert(scene.sill_lamps.size()==135)
	for patch in roofs:
		assert(patch.get_child_count()==0)
	var total=0
	for patch in roofs:
		probe.position=patch.global_position
		scene.activate_turf()
		scene.activate_turf()
		assert(patch.get_child_count()==1)
		var body=patch.get_child(0)
		var mask=body.get_child(0).shape as ConcavePolygonShape3D
		var expected=patch.mesh.get_faces().size()
		var pane=patch.get_parent().get_node_or_null("Windows")
		if pane:expected+=pane.mesh.get_faces().size()
		assert(mask and mask.get_faces().size()==expected)
		var before=body.global_position
		var house=patch.get_parent()
		var start=house.transform
		house.position+=Vector3(3.,0.,-1.)
		assert(body.global_position.distance_to(before+Vector3(3.,0.,-1.))<.005)
		house.transform=start
		total+=mask.get_faces().size()/3
	assert(scene.turf_meshes.is_empty())
	print("Walkable roofs ",roofs.size()," with ",total," collision triangles, lamps ",scene.sill_lamps.size())
	quit()

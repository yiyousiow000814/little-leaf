extends SceneTree
## Run from the same home poses as the rendered comparison. This also
## catches drift in the model names or palette slots used for retained faces.
func _initialize():call_deferred("run")

func run():
	var world=load("res://terrain/rooms/main.gd").new()
	var camera=Camera3D.new()
	root.add_child(world)
	root.add_child(camera)
	var poses=JSON.parse_string(FileAccess.get_file_as_string("res://../docs/design/godot3d/homes/station12/rooms.json"))
	var counts={}
	var meshes={}
	for id in poses:
		var row=poses[id]
		camera.global_position=Vector3(row[0],row[1],row[2])
		world.focus(camera.global_position)
		for j in 8:await process_frame
		var home=world.active.leaf.occupants[id]
		var curtains=0
		var items=[]
		for node in home.find_children("*","MeshInstance3D",true,false):
			if node.material_override is ShaderMaterial and node.material_override.get_shader_parameter("sewn")==true:
				curtains+=1
			if not node.name.begins_with("Station_"):continue
			var kind=node.name.trim_prefix("Station_")
			items.append(kind)
			counts[kind]=counts.get(kind,0)+1
			assert(node.get_parent().position.y>=3.)
			if meshes.has(kind):assert(meshes[kind]==node.mesh)
			meshes[kind]=node.mesh
			var base=node.get_parent().mesh
			for s in base.get_surface_count():assert(base.surface_get_array_index_len(s)>0)
			if kind=="stove":assert(node.get_parent().get_surface_override_material(0)!=null)
			assert(node.mesh.surface_get_array_index_len(0)>0)
		print(id,"  ",curtains," curtain panels  ",items)
		assert(curtains>0)
	print(counts)
	assert(counts=={"quilt":12,"basket":2,"plants":1,"shelf":7,"swing":1,"coats":7,"stove":6,"bench":1})
	world.free()
	camera.free()
	quit()

extends SceneTree
var out=OS.get_environment("CAFE_OUT")
func _initialize():call_deferred("run")

func physical_box(piece):
	var bounds=piece.get_aabb()
	for detail in piece.get_children():
		if detail is MeshInstance3D:
			bounds=bounds.merge(detail.transform*detail.get_aabb())
	return bounds

func run():
	var poses=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../docs/design/godot3d/homes/station12/poses.json")))
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.near=.047
	cam.fov=72.
	var rooms=world.get_node("rooms")
	var found=0
	var checked=0
	var pairs=0
	var arcs=0
	var clashes=0
	for key in poses:
		var p=poses[key]
		var door=Vector3(p[3],p[4]-.02,p[5])
		var into=(door-Vector3(p[0],door.y,p[2])).normalized()
		var start=door+into*1.56
		var turn=1.12 if key=="17655" else -1.08
		var view=into*cos(turn)+into.cross(Vector3.UP)*sin(turn)
		view.y=-.17
		cam.look_at_from_position(start,start+view)
		world.update_lod(true)
		for i in (180 if key in ["17655","17451"] else 50):await process_frame
		var house=rooms.active.leaf.occupants[key]
		root.get_texture().get_image().save_png(out.path_join(key+"-original.png"))
		for node in house.get_children():
			if not node.has_meta("station_source") or node.position.y>.01:continue
			var name_tag=node.get_meta("station_source")
			checked+=1
			var extent=physical_box(node)
			for leaf in rooms.active.leaf.hinges[key]:
				var pivot=leaf.get_parent()
				if pivot.position.y>2.:continue
				var w=leaf.get_child(0).scale.x
				var h=leaf.get_child(0).scale.y
				var frame=node.transform.affine_inverse()*pivot.transform
				var hit=false
				# Divide each leaf into strips to avoid filling the corners
				# of a diagonal axis-aligned bounding box during a sweep.
				for step in 46:
					var basis=frame*Transform3D(Basis(Vector3.UP,PI*.486*step/45.),Vector3.ZERO)
					for j in 32:
						var strip=AABB(Vector3(w*j/32.,0,-.028),Vector3(w/32.,h,.056))
						if extent.intersects(basis*strip):
							hit=true
							break
					if hit:break
				if hit:
					arcs+=1
					print("ARC ",key," ",name_tag," ",pivot.position)
			for other in house.get_children():
				if not other.has_meta("station_source") or other.get_index()>=node.get_index() or other.position.y>.01:continue
				var rel=node.transform.affine_inverse()*other.transform*physical_box(other)
				if extent.intersects(rel):
					pairs+=1
					print("PAIR ",key," ",name_tag," ",other.get_meta("station_source")," ",extent.intersection(rel).size)
			var test=node.has_node("Goods_tea") or node.has_node("Goods_jars")
			if test:found+=1
			if test:print(key," ",node.transform," ",node.get_aabb()," ",node.to_local(start))
			for b in house.get_children():
				if b is MultiMeshInstance3D and b.multimesh.mesh is BoxMesh:
					for k in b.multimesh.instance_count:
						var box=node.transform.affine_inverse()*b.transform*b.multimesh.get_instance_transform(k)*b.multimesh.mesh.get_aabb()
						if box.end.y>.04 and box.intersects(extent) and extent.intersection(box).size[extent.intersection(box).size.min_axis_index()]>.002:
							print("CHECK ",key," ",name_tag," ",node.position," ",node.get_aabb()," ",k," ",box)
							clashes+=1
			for product in ["oven","bread","ironTable","rings"]:
				if not node.has_node("Goods_"+product):continue
				var close=Vector3(.22,1.56,1.52)
				var target=Vector3(0,1.175,.49)
				if product=="bread":
					close=Vector3(.25,1.37,1.17)
					target=Vector3(0,.89,.08)
				if product=="rings":
					close=Vector3(-.46,1.41,1.23)
					target=Vector3(0,1.15,0)
				if product=="ironTable":
					close=Vector3(.45,1.29,.79)
					target=Vector3(0,.85,0)
				cam.look_at_from_position(node.to_global(close),node.to_global(target))
				world.update_lod(true)
				for i in 22:await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png(out.path_join(key+"-"+product+".png"))
			if not test:continue
			for yaw in [0.,.54,-.54]:
				for d in [1.4,2.75,4.0]:
					var eye=node.to_global(Vector3(sin(yaw)*d,1.56,cos(yaw)*d))
					cam.look_at_from_position(eye,node.to_global(Vector3(0,1.,0)))
					world.update_lod(true)
					for i in 24:await process_frame
					await RenderingServer.frame_post_draw
					root.get_texture().get_image().save_png(out.path_join(key+"-"+str(yaw)+"-"+str(d)+".png"))
	world.free()
	print("Pairs ",pairs," sweeps ",arcs," Checked ",checked," fixtures, shelves ",found," overlaps ",clashes)
	quit(0 if found==2 and checked==114 and clashes+pairs+arcs==0 else 1)

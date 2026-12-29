extends SceneTree
## Exercise every hinge from both sides and check the open leaf clears a 58 cm passage.
func _initialize():
	call_deferred("run")

func run():
	var layer := preload("res://terrain/entries/main.gd").new()
	root.add_child(layer)
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.current = true
	var count := 0
	for slug in layer.VILLAGES:
		var area: Rect2 = layer.regions[slug][0]
		layer.focus(Vector3(area.get_center().x, 40., area.get_center().y))
		var leaves = layer.active[slug][1]
		if slug == "qiaotou":
			await physics_frame
			var sill: Node3D = layer.get_node("qiaotou/TeaHouseSill")
			var ray := PhysicsRayQueryParameters3D.create(sill.position+Vector3.UP,sill.position,8)
			var result := layer.get_world_3d().direct_space_state.intersect_ray(ray)
			assert(not result.is_empty())
			assert(absf(result.position.y-78.402)<.002)
			assert(78.611-result.position.y < .295 and absf(result.position.y-78.38)<.295)
		for row in leaves.rows:
			var hinge: Node3D = row[0]
			for side in [-1.,1.]:
				leaves.focus(Vector3.ZERO,.4)
				cam.position = hinge.to_global(Vector3(0,1.55,side*1.7))
				layer._process(.15)
				assert(row[4]>0. and row[4]<1.)
				layer._process(.25)
				assert(row[4]==1.)
				for blade in row[1]:
					var box = blade.transform * blade.mesh.get_aabb()
					assert(box.position.x>.29 or box.end.x<-.29)
				cam.position = hinge.to_global(Vector3(0,1.55,0))
				layer._process(.4)
				assert(row[4]==1.)
				cam.position = hinge.to_global(Vector3(0,1.55,-side*5.))
				layer._process(.4)
				assert(row[4]==0.)
			count += 1
		print(slug, " ",leaves.rows.size()," portals")
		layer.focus(Vector3.ZERO)
		assert(layer.active.is_empty())
		await process_frame
	assert(count==567)
	print("Wheat entries tested ",count)
	quit()

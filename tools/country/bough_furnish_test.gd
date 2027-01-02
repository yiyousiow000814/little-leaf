extends SceneTree
const World = preload("res://terrain/elder/furnish.gd")

func _initialize():
	call_deferred("run")

func run():
	var world := World.new()
	root.add_child(world)
	var count := 0
	var mark_faces := 0
	var extras := 0
	var peak := 0
	var faces := 0
	var colliders := 0
	var limit := 0
	for id in world.zones:
		var frame: Transform3D = world.zones[id][0]
		var bounds: AABB = world.zones[id][1]
		world.focus(frame*bounds.get_center())
		assert(world.live.has(id))
		peak = maxi(peak,world.live.size())
		var house: StaticBody3D = world.live[id]
		assert(house.collision_layer==8)
		var rows: Dictionary = world.layout.homes[id]
		var num: int = rows.items.size()
		var triangles := 0
		var kept: bool = id=="1001" or world.marks.spans.has(id)
		assert(house.get_child_count()==2*num+rows.links.size()+rows.rugs.size()+int(kept))
		assert(house.has_node("Keepsakes")==kept)
		if kept:
			extras += 1
			var detail: ArrayMesh = house.get_node("Keepsakes").mesh
			assert(detail.get_surface_count()==1)
			assert(detail.get_aabb().position.is_finite() and detail.get_aabb().size.is_finite())
			if id!="1001":
				var ntriangles: int = world.marks.spans[id][0][4]
				assert(detail.surface_get_array_len(0)==3*ntriangles)
				mark_faces += ntriangles
		for i in num:
			var mesh: MeshInstance3D = house.get_child(i*2)
			var shape: CollisionShape3D = house.get_child(i*2+1)
			assert(mesh.mesh.get_surface_count()>0)
			assert(shape.shape is ConcavePolygonShape3D)
			assert(shape.position==mesh.position)
			var n: int = shape.shape.get_faces().size()/3
			assert(n>0)
			triangles += n
		limit = maxi(limit,triangles)
		faces += triangles
		colliders += num
		count += 1
		if count%10 == 0:
			await process_frame
	world.focus(Vector3.ZERO)
	await process_frame
	assert(world.live.is_empty() and world.get_child_count()==0 and world.shapes.is_empty() and not world.library)
	assert(count==176 and colliders==4440 and world.marks.spans.size()==12 and extras==13)
	print("ELDER_MARKS PASS kept=13 empty=163 baked_triangles=",mark_faces)
	print("ELDER_FURNISH PASS homes=%d colliders=%d triangles=%d peak_home=%d peak_homes=%d unloaded=1"%[count,colliders,faces,limit,peak])
	quit()

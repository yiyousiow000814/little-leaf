extends SceneTree
var world
var walker
var frame: Transform3D
var failures := 0
var steps := 0
var paths := 0

func _initialize():
	run.call_deferred()

func traverse(key: String, points: Array):
	walker.foot=frame*points[0]
	walker.refresh()
	await physics_frame
	await physics_frame
	walker.foot.y=walker.ground(walker.foot)
	var inv:=frame.affine_inverse()
	var max_step:=0.
	for j in range(1,points.size()):
		var start: Vector3=walker.foot
		var end: Vector3=frame*points[j]
		var count:=ceili(start.distance_to(end)/.071)
		for k in count:
			var delta:Vector3=start.lerp(end,(k+1.)/count)-walker.foot
			delta.y=0.
			var before:Vector3=walker.foot
			if not walker.advance(delta):
				print("FAILED ",key," ",inv*before," next ",walker.ground(before+delta)-frame.origin.y)
				for hit in world.get_world_3d().direct_space_state.intersect_shape(walker.probe,2):
					print(hit.collider.get_path())
				failures+=1
				return
			max_step=maxf(max_step,absf(before.y-walker.foot.y))
			steps+=1
	paths+=1
	print("ok ",key," end=",inv*walker.foot," step=",max_step)

func seating(key: String):
	var stream = preload("res://terrain/depots/feet.gd").offsets()
	var wanted := {}
	for table in ["posts","equipment"]:
		var idx:=0 if table=="posts" else 1
		for row in stream[table]:
			if (key=="1966") != (row[idx]>8000.):continue
			wanted[Vector2(row[idx],row[idx+1])] = table
	var found:=0
	var peak:=0.
	var samples: Array[Vector3]=[]
	var meadow=world.get_node("meadows")
	for coord in [Vector2i(85,87),Vector2i(86,87)] if key=="1966" else [Vector2i(52,81)]:
		var spec=meadow.pages[coord]
		var file=FileAccess.open("res://terrain/meadows/land%d.bin"%int(spec[0]),FileAccess.READ)
		file.seek(int(spec[1]))
		var blob=file.get_buffer(int(spec[2])).decompress(int(spec[3]),FileAccess.COMPRESSION_DEFLATE)
		var blocks:=[]
		var cursor:=0
		for i in 8:
			var length:int=blob.decode_u32(cursor)
			blocks.append(blob.slice(cursor+4,cursor+4+length))
			cursor+=4+length
		preload("res://terrain/depots/feet.gd").fence(blocks)
		var transforms:PackedFloat32Array=blocks[7].to_float32_array()
		for i in range(0,transforms.size(),16):
			samples.append(Vector3(transforms[i+3],transforms[i+7],transforms[i+11]))
	var cross=world.get_node("crossings")
	var page:="32_32" if key=="1966" else "19_30"
	var span=cross.index.pages[page]
	cross.pages.seek(int(span[0]))
	var rows=JSON.parse_string(cross.pages.get_buffer(int(span[1])).get_string_from_utf8())
	preload("res://terrain/places/rail_fixtures.gd").rural(page,rows)
	for cat in ["bollard","car","crates","bin","sacks","pottedtree"]:
		for row in rows.get(cat,[]):samples.append(Vector3(row[0],row[1],row[2]))
	for p in samples:
		for point in wanted:
			if Vector2(p.x,p.z).distance_to(point)>.003:continue
			found+=1
			var error:float=abs(p.y-world.height_at(p.x,p.z))
			if error>.006:print("not seated ",p," difference ",error)
			peak=maxf(peak,error)
	print(key," grade anchors ",found,"/",wanted.size()," peak ",peak)
	if peak>.006 or found!=wanted.size():failures+=1


func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	var depots=world.get_node("depots")
	walker=preload("res://terrain/footpath.gd").new(world)
	for key in ["1966","1972","1975","1978"]:
		var entry=depots.anchors[key]
		frame=Transform3D(Basis(Vector3.UP,-entry[5]),Vector3(entry[0],entry[1],entry[2]))
		var routes={
			"1966":[Vector3(-32.9,0,.445),Vector3(-29.2,0,.445),Vector3(-25.15,0,.31),Vector3(-25.15,0,-.84)],
			"1972":[Vector3(-36.51,0,.31),Vector3(-28.8,0,.31),Vector3(-28.8,0,-.84)],
			"1975":[Vector3(-25.8,0,3.3),Vector3(-25.8,0,-.84)],
			"1978":[Vector3(-1.57,-.6,2.15),Vector3(-1.57,0,-.84)]
		}
		world.cam.position=frame*routes[key][-1]+Vector3.UP*1.5
		world.update_lod(true)
		for t in 210:
			world.update_lod()
			await process_frame
		var depot_mesh: Mesh=depots.active[key].mesh
		print(key," triangles ",depot_mesh.surface_get_array_len(depot_mesh.get_surface_count()-1)/3)
		if key=="1966":print("lamp height ",world.height_at(8296.51,8378.73))
		if key=="1972":print("post height ",world.height_at(5026.73,7786.09))
		for gate in depots.doors.gates[key]:
			depots.doors.pose(gate,1.)
		depots.doors.set_process(false)
		await traverse(key,routes[key])
		routes[key].reverse()
		await traverse(key,routes[key])
		if key=="1966" or key=="1972":
			seating(key)
			var c:=33.15 if key=="1966" else 36.8
			var sample:=Vector2(8267,8380) if key=="1966" else Vector2(5043,7790)
			print("camera ground ",key," ",world.height_at(sample.x,sample.y))
			for v in [2.05,7.25]:
				var route=[Vector3(c+(12.0 if key=="1966" else 17.4),0,-v),Vector3(c-.35,0,-v)]
				world.cam.position=frame*route[-1]+Vector3.UP*1.5
				world.update_lod(true)
				for t in 40:
					world.update_lod()
					await process_frame
				await traverse(key+" apron",route)
				route.reverse()
				await traverse(key+" apron",route)
	walker.leave()
	world.queue_free()
	await process_frame
	await process_frame
	print("paths ",paths," steps ",steps," failures ",failures)
	quit(0 if failures==0 and paths==16 else 1)

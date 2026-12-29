extends SceneTree

# Optical axis runs from the door to the centre of the grain store.
const POINTS=[
	[13868,15775.77,96.2,11128.16,.2493,-.9684,3.25],
	[13626,5591.27,93.7,8440.11,-.4216,-.9068,4.11],
	[13195,21450.9,26.4,13590.2,-1.,.0002,4.43]]
func _initialize():call_deferred("run")
func run():
	var folder=OS.get_environment("CAFE_OUT")
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.near=.047
	if OS.get_cmdline_user_args().has("--all-grain"):
		await survey(world,folder)
		world.free()
		quit()
		return
	var movie=OS.get_cmdline_user_args().has("--movie")
	var frame=0
	for row in POINTS:
		var right=Vector3(row[4],0.,row[5]).normalized()
		var into=Vector3(right.z,0.,-right.x)
		var centre=Vector3(row[1],row[2],row[3])+into*row[6]
		var up=Vector3.UP
		cam.look_at_from_position(centre+up*1.68-into*(row[6]-.65),centre+up*.85)
		world.update_lod(true)
		for i in 135:
			world.atmosphere(2.)
			world.update_lod()
			await process_frame
		for i in 240:
			if not movie and not i in [0,93,175,239]:continue
			var t=i/239.
			var s=smoothstep(.0,.73,t)
			var slide=smoothstep(.08,1.,t)
			var a=slide*.86
			var distance=lerpf(row[6]-.65,1.49,s)
			var origin=centre+up*lerpf(1.68,1.27,s)+(right*sin(a)-into*cos(a))*distance
			var target=centre+up*(.82+.14*sin(PI*t)-.16*slide)-into*(.71*slide)+right*(.65*slide)
			cam.fov=lerpf(74.,47.,s)
			cam.look_at_from_position(origin,target)
			for j in (1 if movie else 14):
				world.atmosphere(2.+i/30.)
				world.update_lod()
				await RenderingServer.frame_post_draw
			var image=root.get_texture().get_image()
			if i in [0,93,175,239]:image.save_jpg(folder.path_join("%d-%d.jpg"%[row[0],i]),.98)
			if movie:image.save_jpg(folder.path_join("%04d.jpg"%frame),.97)
			frame+=1
		print("Reviewed ",row[0])
	world.free()
	quit()

func survey(world,folder):
	var homes=world.get_node("outland").rooms.rooms
	var f=homes.furniture
	var count=0
	for plan in homes.index:
		var key=plan[0]
		if not f.homes.has(key):continue
		var props=JSON.parse_string(f._read(f.plans,f.homes[key]).get_string_from_utf8())[0]
		for item in props:
			if not item[0].begins_with("粮食堆_"):continue
			var axis=Vector3(plan[4],0,plan[5]).normalized()
			var pose=Transform3D(Basis(axis,Vector3.UP,axis.cross(Vector3.UP)),Vector3(plan[1],plan[2],plan[3]))
			var c=pose*Vector3(item[1],item[2],item[3])
			var front=pose.basis*Vector3.BACK.rotated(Vector3.UP,item[4])
			world.cam.fov=80.
			world.cam.look_at_from_position(c+front*1.96+Vector3.UP*1.7,c+Vector3.UP*.77)
			world.update_lod(true)
			for j in 94:
				world.update_lod()
				world.atmosphere(2.)
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(folder.path_join(key+".jpg"),.98)
			count+=1
			print(key," ",homes.occupants.has(key))
	print("Grain checks ",count)

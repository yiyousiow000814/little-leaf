extends SceneTree
## Door origins and across vectors from doorway/entrances.csv and outland/entries.csv.
const CASES=[
	[2511,1268.5,2.8,10944.44043,1.,0.],
	[12177,4253.041,7.9,11782.511,-.12741,.99185],
	[13642,5400.526367,105.900002,8600.368164,.615186,.788382]]
func _initialize():call_deferred("run")
func run():
	var output=OS.get_environment("CAFE_OUT")
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.fov=72.
	cam.near=.047
	var frame=0
	for row in CASES:
		var base=Vector3(row[1],row[2]+1.57,row[3])
		var right=Vector3(row[4],0.,row[5]).normalized()
		var into=Vector3(right.z,0.,-right.x)
		var start=base-into*(2.91 if row[0]==13642 else 3.6)
		cam.look_at_from_position(start,base)
		world.update_lod(true)
		for t in 145:
			world.atmosphere(2.)
			world.update_lod()
			await process_frame
		for i in 210:
			var t=i/209.
			var eye=start.lerp(base+into*1.68,smoothstep(.01,.71,t))
			var yaw=-.24*smoothstep(.32,.69,t)
			if row[0]==12177:yaw=-2.5*smoothstep(.53,.99,t)
			if row[0]==13642:yaw=.98*smoothstep(.50,1.,t)
			var aim=into.rotated(Vector3.UP,yaw)-Vector3.UP*(.09+.06*sin(t*PI))
			cam.look_at_from_position(eye,eye+aim)
			world.atmosphere(2.+i/30.)
			world.update_lod()
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(output.path_join("%04d.jpg"%frame),.97)
			frame+=1
		print(row[0]," ",frame)
	world.free()
	quit()

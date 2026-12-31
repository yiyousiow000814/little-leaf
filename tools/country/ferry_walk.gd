extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	var failed=false
	var views={
		"dukouyard":[10092, 59, 8566, 10081, 51, 8561, 69, 14.1],
		"dukoucar":[10090, 52.5, 8562, 10082, 51, 8565, 65, 14.1],
		"dukou":[10091.1287, 52.76, 8554.1298, 10085.503, 52.25, 8557.0198, 67, 14.1],
		"open":[10088.06, 52.5, 8564.5, 10083.8, 51.45, 8564.9, 68, 14.1],
		"entry":[10087, 52.14, 8557, 10083, 51.95, 8557.45, 69, 14.1],
		"tire":[10085.65, 51.23, 8563.405, 10085.02, 51.1, 8563.9, 65, 14.1],
		"side":[10087.74, 53.4, 8569.13, 10084, 51.3, 8564, 65, 14.1],
		"hall":[10079.25, 53.15, 8557.7, 10082.95, 51.56, 8557.44, 74, 14.1]
	}
	root.size=Vector2i(480,300)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	var cam=world.cam
	cam.near=.041
	for key in views:
		root.size=Vector2i(384,240)
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		world.sky.hour=row[7] if row.size()>7 else 12.6
		cam.fov=row[6]
		cam.look_at_from_position(eye,target)
		world.atmosphere(1.)
		world.update_lod(true)
		world.walk.foot=eye-Vector3.UP*1.7
		var places=world.get_node("places")
		for j in 600:
			if j%6==0:world.update_lod()
			for tick in 3:places._process(0.)
			if j>55 and places.active.size()>=places.wanted.size():break
			await process_frame
		root.size=Vector2i(1120,700)
		for j in 7:await process_frame
		if key in ["open","entry"]:
			var gate=world.find_child("Ferry11202",true,false)
			print("YARD ",gate)
			if not gate:failed=true
			if gate:
				for j in 50:gate._process(.05)
				var car=gate.get_parent().get_node("car_sen")
				print("CAR ",car.get_aabb()," ",car.global_position," ",car.scale)
				for x in [-.75,.75]:
					for z in [-1.38,1.3]:
						var pt=car.to_global(Vector3(x,0.,z))
						print("TIRE ",pt," floor ",world.walk.ground(pt))
						if absf(pt.y-world.walk.ground(pt))>.015:failed=true
				print("SLIDE ",gate.slide)
				if key=="open" and gate.slide<.99:failed=true
				if key=="entry" and gate.slide>.01:failed=true
				await physics_frame
		if key=="entry":
			var yard=preload("res://terrain/places/ferry_yard.gd")
			var o=yard.O
			world.walk.foot=o
			world.walk.refresh()
			for frame in 5:await physics_frame
			for sign_dir in [1.,-1.]:
				var path=[o+yard.OUT*5.,o-yard.OUT*3.]
				if sign_dir<0:path.reverse()
				world.walk.foot=path[0]
				if sign_dir<0:world.walk.foot.y+=1.02
				world.walk.foot.y=world.walk.ground(world.walk.foot)
				var highest=0.
				for i in range(1,161):
					var dv=path[0].lerp(path[1],i/160.)-world.walk.foot
					dv.y=0.
					var before=world.walk.foot.y
					if not world.walk.advance(dv):
						failed=true
						print("BLOCK ",sign_dir," ",i," ",world.walk.foot," ",world.walk.ground(world.walk.foot+dv))
						break
					highest=maxf(highest,absf(world.walk.foot.y-before))
				print("END ",sign_dir," ",world.walk.foot," ",highest)
		if dir.is_empty() or DisplayServer.get_name()=="headless":continue
		await RenderingServer.frame_post_draw
		print(key," ",cam.position," to ",target," distance ",cam.position.distance_to(target))
		root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.97)
	world.queue_free()
	for i in 4:await process_frame
	quit(1 if failed else 0)

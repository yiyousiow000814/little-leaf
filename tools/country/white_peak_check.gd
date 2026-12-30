extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	var cam:Camera3D=world.cam
	cam.near=.046
	cam.fov=69.
	world.sky.hour=14.
	world.sky.rate=0.
	cam.position=Vector3(14616,924,2331)
	world.update_lod(true)
	for i in 125:
		world.update_lod()
		await process_frame
	var peak=world.get_node("paving/SummitChain")
	var walk=preload("res://terrain/footpath.gd").new(world)
	var pts:PackedVector3Array=peak.path
	var out=OS.get_environment("CAFE_OUT")
	var errors:=0
	for lane in [0.,-.84,.84]:
		for backwards in [false,true]:
			var steps:=0
			var max_h:=0.
			var track:PackedVector3Array=[]
			var run:Vector3=pts[1]-pts[0]
			for j in range(-20,0):
				var start:Vector3=pts[0]+lane*peak.sides[0]+run*((j+.5)/5.)
				if j< -8:start.y=world.height_at(start.x,start.z)
				else:start.y+=.148*(j+.5)/8.+(.085*(1.-(j+4.9)/4.4) if j>=-4 else 0.)
				track.append(start)
			for i in range(1,pts.size()):
				var a=pts[i-1]+lane*peak.sides[i-1]
				var b=pts[i]+lane*peak.sides[i]
				for j in 5:
					var p=a.lerp(b,(j+.5)/5.)
					p.y=b.y
					track.append(p)
			for j in range(1,11):
				var finish:Vector3=pts[-1]+lane*peak.sides[-1]+(pts[-1]-pts[-2])*(j/5.)
				finish.y=world.height_at(finish.x,finish.z)
				track.append(finish)
			if backwards:track.reverse()
			walk.foot=track[0]
			walk.refresh()
			await physics_frame
			await physics_frame
			for p in track:
				if steps%40==0:
					walk.refresh()
					await physics_frame
					await physics_frame
				var before:Vector3=walk.foot
				var ok:bool=walk.advance((p-before)*Vector3(1.,0.,1.))
				if not ok or abs(walk.foot.y-p.y)>.021:
					print("mismatch ",steps," ",before," ",p," ",walk.foot," ",ok)
					errors+=1
					break
				if absf(before.y-walk.foot.y)>.2:errors+=1
				max_h=maxf(max_h,absf(before.y-walk.foot.y))
				steps+=1
			print([lane,backwards,steps,max_h])
	if DisplayServer.get_name()!="headless":
		for pair in [[98,140],[354,314],[536,487],[270,267]]:
			var i:int=pair[0]
			var eye:Vector3=pts[i]+Vector3.UP*1.69
			var focus:Vector3=pts[pair[1]]+Vector3.UP*1.
			if i==270:
				eye+=peak.sides[i]*10.+Vector3.UP*4.
				focus+=Vector3.UP*.75
			cam.look_at_from_position(eye,focus)
			world.update_lod(true)
			for j in 32:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(out.path_join(str(i)+".jpg"),.97)
	world.queue_free()
	for i in 5:await process_frame
	quit(1 if errors else 0)

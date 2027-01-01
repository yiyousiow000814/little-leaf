extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=preload("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.hour=14.
	w.sky.rate=0.
	w.cam.look_at_from_position(Vector3(14475.,552.6,3178.),Vector3(14477.,552.,3178.))
	w.walk.foot=w.cam.position-Vector3.UP*1.7
	w.update_lod(true)
	for i in 120:
		if i%5==0:w.update_lod()
		await process_frame

	var area=w.get_node("places")
	area.set_process(false)
	w.walk.refresh()
	var failures=0
	var door=Vector3(14476.661,551.,3178.335)
	var bot=Vector3(14471.4,547.5,3183.2)
	var axis=(door-bot).slide(Vector3.UP).normalized()
	var inwards=Vector3(.9525,0,.3047)
	var base=Vector3(14479.42,547.5,3182.84)
	var away=Vector3(.3047,0,-.9525)
	var pts=[base-inwards*8.5-away*4.52,base-inwards*8.5-away*2.67,bot,door-axis*.57,door,door+inwards*1.35]

	for pass_id in 6:
		if pass_id==2:pts=[door+inwards*1.3,door,door-inwards*.94,door-inwards*.94+away*5.]
		if pass_id==4:pts=[base-inwards*6.38-away*4.53,base-inwards*8.53-away*4.53]
		w.walk.foot=pts[0]
		w.walk.foot.y=w.walk.ground(pts[0])
		print("start ",w.walk.foot)
		var last=w.walk.foot.y
		for i in range(1,pts.size()):
			var a=pts[i-1]
			var b=pts[i]
			var n=ceili(a.distance_to(b)/.04)
			for j in range(1,n+1):
				var dst=a.lerp(b,float(j)/n)
				var delta=(dst-w.walk.foot).slide(Vector3.UP)
				area.entries.tick(w.walk.foot+Vector3.UP*1.7,.05)
				var h=w.walk.foot.y
				if not w.walk.advance(delta):
					dst.y=w.walk.ground(dst)
					w.walk.barrier(dst)
					var hits=w.get_world_3d().direct_space_state.intersect_shape(w.walk.probe,2)
					print("FAIL ",dst," from ",w.walk.foot," ",hits.map(func(hit):return hit.collider.get_path()))
					failures+=1
					break
				if absf(w.walk.foot.y-last)>.08:
					last=w.walk.foot.y
					print(w.walk.foot)
				if absf(w.walk.foot.y-h)>.185:failures+=1
		print("END ",w.walk.foot)
		pts.reverse()
	print("failures ",failures)
	w.queue_free()
	await process_frame
	quit(failures)

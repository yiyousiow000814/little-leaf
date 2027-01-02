extends SceneTree
func _initialize():run.call_deferred()
func run():
	var p=OS.get_cmdline_user_args()[0]
	if FileAccess.file_exists(p+".zip"):
		if not ProjectSettings.load_resource_pack(p+".zip",true):quit(2);return
	var w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.rate=0.
	w.sky.hour=15.
	root.get_node("Quality").use_preset("high",false)
	w.cam.fov=62.
	w.cam.near=.047
	var cases=[
		["73",Vector3(8506.3,83.55,6797.9),Vector3(7.83,0,-5.25),5.85],
		["78",Vector3(8493.58,46.21,7405.69),Vector3(3.33,0,-10.79),6.85],
		["14",Vector3(25299.06,14.83,10350.03),Vector3(0,0,1),7.3]]
	for row in cases:
		var at=row[1]
		var axis=row[2].normalized()
		var flank=axis.cross(Vector3.UP)
		var span=row[3]
		var walk=w.walk
		walk.enter(at+Vector3.UP*1.7)
		w.cam.near=.047
		w.cam.fov=62.
		for i in 80:await process_frame
		var back=span+3. if row[0]!="14" else 6.35
		var views=[Vector3.UP*17.+flank*.8,-axis*back+Vector3.UP*3.+flank*.5,axis*back+Vector3.UP*3.-flank*.5]
		for i in 5:
			var off=views[i if i<3 else i-2]
			w.sky.hour=14. if i<3 else 20.
			w.cam.look_at_from_position(at+off,at+Vector3.UP*(0. if i==0 else 1.))
			w.update_lod(true)
			w.atmosphere(1.)
			for j in 28:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(p+row[0]+"_"+str(i)+".jpg",.97)
		for lateral in [-.85,0.,.85]:
			for s in [-1,1]:
				var start=at+flank*lateral+axis*s*span
				walk.foot=start
				walk.foot.y=walk.ground(start)
				var count=roundi(2.*span/.05)
				var peak=0.
				for j in count:
					var t=walk.foot.y
					var target=start-axis*s*(j+1)*.05
					target.y=t
					if not walk.advance(target-walk.foot):
						print("BLOCK ",row[0]," ",lateral," ",s," ",j," ",walk.foot)
						break
					peak=maxf(peak,absf(walk.foot.y-t))
					if j==count-1:print("PASS ",row[0]," ",lateral," ",s," ",count," ",peak)
		if row[0]=="78":
			for s in [-1,1]:
				var origin=Vector3(8493.24,46.3,7398.33)+axis*.55-flank*s*1.2
				walk.foot=origin
				walk.foot.y=walk.ground(origin)
				for j in 48:
					if not walk.advance(flank*s*.05):
						print("BLOCK lamp536 ",s," ",j," ",walk.foot)
						break
					if j==47:print("PASS lamp536 ",s," ",48)
		walk.leave()
	w.queue_free()
	await process_frame
	quit()

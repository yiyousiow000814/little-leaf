extends "quality_next.gd"
## Paired street-camera passes. No frame capture, file access or logging in timed intervals.
## The route goes across a 48 m page refresh. The speed is in simulated metres per second.
const TANGENT := Vector3(.9922,0.,-.1247)
const NORTH := Vector3(-.1247,0.,-.9922)

func measure_route(key:String,row:Dictionary):
	var driving := key=="drive"
	var start := Vector3(8912.4,0.,7099.1) if not driving else Vector3(8913.3,0.,7104.3)
	var speed := 13.89 if driving else 1.7
	var distance := 60.
	var look := TANGENT+NORTH*(.065 if driving else .61)+Vector3.UP*.07
	var length := ceili(distance*60./speed)
	var poses := PackedVector3Array()
	world.sky.hour=14.
	world.cam.position=start+Vector3.UP*(world.height_at(start.x,start.z)+1.7)
	world.cam.basis=Basis.looking_at(look,Vector3.UP)
	world.update_lod(true)
	var places=world.get_node("places")
	var ready_view := false
	for i in 720:
		world.atmosphere(4.)
		world.update_lod()
		await process_frame
		if i%15==14:
			places.focus(world.cam.position)
			if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():
				ready_view=true
				break
	if not ready_view:failures+=1
	for i in length:
		var p:=start+TANGENT*(distance*i/(length-1))
		p.y=world.height_at(p.x,p.z)+(1.38 if driving else 1.7)
		poses.append(p)
	world.cam.position=poses[0]
	for i in 25:await RenderingServer.frame_post_draw
	var frame_us:=PackedInt64Array()
	frame_us.resize(length)
	var last:=Time.get_ticks_usec()
	for i in length:
		world.cam.position=poses[i]
		world.atmosphere(4.+i/60.)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var now:=Time.get_ticks_usec()
		frame_us[i]=now-last
		last=now
	var sorted:=frame_us.duplicate()
	sorted.sort()
	row.scenes[key]={"frames":length,"settled":ready_view,"us":Array(frame_us),
		"fps":length*1e6/Array(frame_us).reduce(func(a,b):return a+b,0),
		"p95_ms":sorted[ceili(length*.95)-1]*.001,"max_ms":sorted[-1]*.001,
		"worst_frame":frame_us.find(sorted[-1]),"speed":speed}
	print(key," fps ",row.scenes[key].fps," max ",row.scenes[key].max_ms)

func sample(key:String,row:Dictionary):
	if key=="forest":
		await measure_route("walk",row)
		await measure_route("drive",row)

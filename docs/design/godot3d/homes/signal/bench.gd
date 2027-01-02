extends SceneTree

var world
var rig
var snow
var output=OS.get_environment("CAFE_OUT")
var bad:=0
var clock:=0.
var rows: Array
var day:=14.
var heading:Basis
var focus:Vector3
var mount:Vector3
var arm:bool
var walk:bool

func _initialize():run.call_deferred()

func frame(dt:float):
	clock+=dt
	world.atmosphere(clock)
	world.update_lod()
	await RenderingServer.frame_post_draw

func camera(distance:float):
	var across:=2.05 if arm else .0
	var offset:=minf(.64*distance,4.35) if not arm else minf(1.92,.45*distance)
	var p:=mount+heading*Vector3(across+offset,1.67,distance)
	if walk:p=mount+heading*Vector3(distance,1.67,minf(.25*distance,2.5))
	var ground:float=world.height_at(p.x,p.z)
	p.y=ground+1.67
	world.cam.transform=Transform3D(Basis.IDENTITY,p).looking_at(focus,Vector3.UP)

func settle():
	var places=world.get_node("places")
	world.update_lod(true)
	for i in 900:
		world.atmosphere(clock)
		world.update_lod()
		await process_frame
		if i%15!=14:continue
		places.focus(world.cam.position)
		if i>=59 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():return true
	return false

func measure(id:int,weather:String):
	var data=rows[id-1]
	heading=Basis(Vector3.UP,data[3])
	mount=Vector3(data[0],data[1],data[2])
	arm=data[4].ends_with("横臂")
	walk=false
	focus=mount+heading*Vector3(2.05 if arm else .0,3.6 if arm else 2.45,0.)
	world.sky.hour=21.
	world.sky.target_rain=1. if weather=="rain" else 0.
	world.sky.rain=world.sky.target_rain
	snow.visible=weather=="snow"
	var path=[]
	for i in 201:
		camera(51.-i*.105)
		path.append(world.cam.transform)
	world.cam.transform=path[0]
	if not await settle():bad+=1
	for i in 32:await frame(.016)
	var events=[]
	var last=Time.get_ticks_usec()
	for i in 201:
		world.cam.transform=path[i]
		rig.override_time=13.+i/30.
		await frame(.016)
		var now=Time.get_ticks_usec()
		var entry=rig.visible_posts[id-1]
		var distance:float=world.cam.position.distance_to(mount)
		events.append([id,weather,i,now-last,int(DisplayServer.window_is_focused()),distance,int(entry.far),rig.visible_posts.size(),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		last=now
	for e in events:record.store_csv_line(PackedStringArray(e.map(func(v):return str(v))))
	record.flush()
	print("Checked ",id," ",weather," ",events.size())

var record:FileAccess
func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=58.
	world.sky.rate=0.
	rig=world.get_node("places").signals
	snow=load(OS.get_environment("FLURRY")).new()
	world.add_child(snow)
	snow.setup(world.cam)
	rows=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/signal_moves.json")).sites
	record=FileAccess.open(output+"/walk.csv",FileAccess.WRITE)
	record.store_line("id,weather,i,us,focus,distance,far,live,primitives")
	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	for id in [48,54,58,44,60]:
		for weather in ["dry","rain","snow"]:await measure(id,weather)
	record.close()
	world.queue_free()
	for i in 5:await process_frame
	print("FAILED ",bad)
	quit(1 if bad else 0)

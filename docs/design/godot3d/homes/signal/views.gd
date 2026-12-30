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
var current_id:int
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
	if walk and distance>40.:
		p=mount+heading*Vector3(4.3,1.67,(-distance if current_id==21 else distance))
	elif walk:p=mount+heading*Vector3(distance,1.67,minf(.25*distance,2.5))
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

func snap(id:int,label:String):
	for i in 20:await frame(.016)
	var p:Vector3=world.cam.position
	print(id," ",label," ",p," horizontal ",Vector2(p.x-mount.x,p.z-mount.z).length()," settled pages ",world.get_node("places").active.size())
	if root.get_texture().get_image().save_jpg(output+"/"+str(id)+"-"+label+".jpg",.97)!=OK:bad+=1

func test(id:int):
	current_id=id
	var data=rows[id-1]
	heading=Basis(Vector3.UP,data[3])
	mount=Vector3(data[0],data[1],data[2])
	arm=data[4].ends_with("横臂")
	walk=data[4].ends_with("行人")
	focus=mount+heading*Vector3(2.05 if arm else .0,3.6 if arm else (1.92 if walk else 2.45),0.)
	world.sky.hour=day
	world.sky.target_rain=0.
	world.sky.rain=0.
	snow.visible=false
	rig.override_time=7.
	world.cam.fov=26.
	camera(48.)
	if not await settle():bad+=1
	await snap(id,"far")
	world.cam.fov=58.
	camera(9. if arm else (4. if walk else 6.2))
	if not await settle():bad+=1
	await snap(id,"day")
	focus=mount+heading*Vector3(4.25 if arm else .0,5.95 if arm else (2.33 if walk else 3.42),0.)
	camera(4.3 if arm else (1.65 if walk else 2.98))
	await snap(id,"face")
	rig.override_time=14.88 if absf(sin(data[3]))>.707 else 32.88
	if not walk:await snap(id,"amber")
	world.sky.hour=21.
	rig.override_time=25.
	await snap(id,"night")
	world.sky.target_rain=1.
	world.sky.rain=1.
	await snap(id,"rain")
	world.sky.target_rain=0.
	world.sky.rain=0.
	snow.visible=true
	await snap(id,"snow")
	snow.visible=false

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
	var chosen=OS.get_environment("TARGETS")
	for n in (chosen if chosen else "1,21,48,54,56,58,42,44,45,60").split(","):await test(int(n))
	world.queue_free()
	for i in 5:await process_frame
	print("FAILED ",bad)
	quit(1 if bad else 0)

extends SceneTree
var world
var snow
var output=OS.get_environment("CAFE_OUT")
var clock:=0.
var meter:FileAccess
var bad:=0
var eyes={
	"start":[Vector3(23580.6,8.26,13161.5),Vector3(23582.2,6.1,13158.7),62.],
	"steps":[Vector3(23582.6,8.3,13163.0),Vector3(23587.,4.9,13156.2),58.],
	"bank":[Vector3(23587.2,8.45,13134.6),Vector3(23587.,3.6,13157.),50.],
	"rail":[Vector3(23594.9,8.15,13158.3),Vector3(23619.,7.45,13150.2),59.],
	"west":[Vector3(25012.6,13.12,10580.15),Vector3(25053.,15.05,10580.05),47.],
	"east":[Vector3(25054.8,13.50,10579.85),Vector3(25086.,15.25,10581.4),52.]}

func _initialize():run.call_deferred()
func frame():
	clock+=.016
	world.atmosphere(clock)
	world.update_lod()
	await RenderingServer.frame_post_draw

func shot(id:String,measure:bool):
	var view=eyes[id]
	var cam=world.cam
	cam.fov=view[2]
	cam.position=view[0]
	cam.look_at(view[1])
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 900:
		await frame()
		if i%15!=14:continue
		places.focus(cam.position)
		if i>=59 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		if i==899:bad+=1
	for state in ["night","snow","rain"] if measure else ["day","dusk","night","snow","rain"]:
		world.sky.hour={"day":14.,"dusk":18.6}.get(state,21.)
		world.sky.target_rain=1. if state=="rain" else 0.
		world.sky.rain=world.sky.target_rain
		snow.visible=state=="snow"
		for node in world.get_node("night").get_children():node.wet=world.sky.rain
		for i in 24:await frame()
		print("Shot ",id," ",state)
		var img=root.get_texture().get_image()
		var err=img.save_jpg(output+"/"+id+"-"+state+".jpg",.94)
		if err!=OK:bad+=1
		if measure:
			for i in 15:await frame()
			var t=Time.get_ticks_usec()
			var rows=[]
			for i in 121:
				await frame()
				var now=Time.get_ticks_usec()
				rows.append("%s,%s,%s,%s,%s"%[id,state,i,now-t,int(DisplayServer.window_is_focused())])
				t=now
			for row in rows:meter.store_line(row)
			meter.flush()
	world.sky.target_rain=0.
	world.sky.rain=0.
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
	world.sky.rate=0.
	snow=load(OS.get_environment("FLURRY")).new()
	world.add_child(snow)
	snow.setup(world.cam)
	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	var measure=OS.get_environment("BENCH")=="yes"
	if measure:
		meter=FileAccess.open(output+"/walk.csv",FileAccess.WRITE)
		meter.store_line("id,weather,i,us,focus")
	for id in ["rail","east"] if measure else eyes.keys():await shot(id,measure)
	if meter:meter.close()
	world.queue_free()
	for i in 6:await process_frame
	print("FAILED ",bad)
	quit(1 if bad else 0)

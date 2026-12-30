extends SceneTree
var world
var output=OS.get_environment("CAFE_OUT")
var clock:=0.
var meter:FileAccess
var bad:=0
var eyes={"leaf1":[Vector3(9304,111,7098),Vector3(9335,65,7118),62.],
"leaf2":[Vector3(9321.75,66.71,7080),Vector3(9323,65.3,7091),66.],
"leaf3":[Vector3(9338.6,66.95,7110),Vector3(9338.4,66,7100),64.],
"leaf4":[Vector3(9355,67,7117),Vector3(9353.9,65.45,7130),60.],
"bridge1":[Vector3(25762,33,10153),Vector3(25778.6,21.7,10170.1),51.],
"bridge2":[Vector3(25768,30,10529),Vector3(25776,21,10542),57.],
"bridge3":[Vector3(25778,24,10187),Vector3(25779,22.7,10165),55.],
"bridge4":[Vector3(25787,25.4,10165),Vector3(25777,18.82,10179),52.],
"bridge5":[Vector3(25792,25.2,10552),Vector3(25777,18,10537),53.],
"leaf5":[Vector3(9292,115,7187),Vector3(9330,65,7122),56.],
"leaf6":[Vector3(9323,67,7162),Vector3(9325,65,7125),58.],
"leaf7":[Vector3(9336,67,7094),Vector3(9339,66,7106),60.],
"leaf8":[Vector3(9351,68,7143),Vector3(9354,65.5,7122),61.],
"tram1":[Vector3(24438,6,13395),Vector3(24439,1.8,13412),59.],
"tram2":[Vector3(25383,5,9731),Vector3(25364,1.7,9734),61.],
"tram3":[Vector3(25438,28,11002),Vector3(25420,0,11013),52.],
"tram4":[Vector3(25560,1.6,11007.1),Vector3(25576,0.5,11010),59.],
"tram5":[Vector3(23880,15,13232),Vector3(23881,0,13251),55.],
"tram6":[Vector3(23945,29,13474),Vector3(23937,0,13462),70.],
"tram7":[Vector3(24197,17,13313),Vector3(24219,0,13301),64.],
"tram8":[Vector3(24092,32,13192),Vector3(24078,0,13183),61.],
"tram9":[Vector3(24928,26,10344),Vector3(24924,0,10362),59.],
"tram10":[Vector3(24446,22,13380),Vector3(24439,0,13403),50.]}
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
	var shift:=0.
	if id.begins_with("tram") or id.begins_with("lot"):
		shift=world.height_at(view[1].x,view[1].z)
		print("Floor ",id," ",shift)
	cam.position=view[0]+Vector3.UP*shift
	cam.look_at(view[1]+Vector3.UP*shift)
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 900:
		await frame()
		if i%15!=14:continue
		places.focus(cam.position)
		if i>=29 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		if i==899:bad+=1
	for state in ["night","day"] if measure else ["day"]:
		world.sky.hour={"day":14.,"morning":8.}.get(state,21.)
		world.sky.target_rain=1. if state=="rain" else 0.
		world.sky.rain=world.sky.target_rain

		for i in 8:await frame()
		print("Shot ",id," ",state)
		var img=root.get_texture().get_image()
		var err=img.save_jpg(output+"/"+id+"-"+state+".jpg",.94)
		if err!=OK:bad+=1
		if measure:
			for i in 15:await frame()
			var t=Time.get_ticks_usec()
			var rows=[]
			for i in 101:
				await frame()
				var now=Time.get_ticks_usec()
				rows.append("%s,%s,%s,%s,%s"%[id,state,i,now-t,int(DisplayServer.window_is_focused())])
				t=now
			for row in rows:meter.store_line(row)
			meter.flush()
	world.sky.target_rain=0.
	world.sky.rain=0.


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

	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	var measure=OS.get_environment("BENCH")=="yes"
	if measure:
		meter=FileAccess.open(output+"/walk.csv",FileAccess.WRITE)
		meter.store_line("id,weather,i,us,focus")
	var subset=OS.get_environment("TARGETS")
	for id in (eyes.keys()):
		if subset=="" or id in subset.split(","):await shot(id,measure)
	if meter:meter.close()
	world.queue_free()
	for i in 6:await process_frame
	print("FAILED ",bad)
	quit(1 if bad else 0)

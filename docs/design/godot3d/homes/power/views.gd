extends SceneTree
var world
var output=OS.get_environment("CAFE_OUT")
var clock:=0.
var meter:FileAccess
var bad:=0
var eyes={
	"dam1":[Vector3(9109,64.665,4420),Vector3(9088,65.45,4391),65.],
	"dam2":[Vector3(9073.53,69.90,4387.54),Vector3(9094.6,69.65,4387.8),67.],
	"dam3":[Vector3(9125,151,4518),Vector3(9088,62,4402),60.],
	"mast1":[Vector3(9051,56.9333,4573),Vector3(9035,67.2,4589),60.],
	"mast2":[Vector3(9030,56.08,4592),Vector3(9035,56.3,4589),64.],
	"mast3":[Vector3(9073,89,4620),Vector3(9035,69.2,4589),53.],
	"sun1":[Vector3(12954.45,76.233,6823.49),Vector3(12946.07,76.35,6821.55),64.],
	"sun2":[Vector3(12900.30,73.658,6844.84),Vector3(12895.07,73.75,6842.67),64.],
	"sun3":[Vector3(12928,233,7120),Vector3(12830,70,6880),61.],
	"palm1":[Vector3(6673.5,22.251,14835.5),Vector3(6669,22.70,14840.30),63.],
	"palm2":[Vector3(6696.9,21.299,14816.50),Vector3(6691.6,21.79,14822.7),64.],
	"palm3":[Vector3(6727,56,14839),Vector3(6676.8,20.68,14822.4),60.],
	"sea1":[Vector3(27400,1.7,12738),Vector3(27430,53,12762),71.],
	"sea2":[Vector3(27437,1.7,12773),Vector3(27430,4.1,12762),65.],
	"sea3":[Vector3(27898,352,13859),Vector3(27430,30,13320),66.],
	"waste1":[Vector3(13664,70.07,6584.53),Vector3(13672,69.5,6559),60.],
	"waste2":[Vector3(13604.12,68.77,6614.29),Vector3(13639.31,66,6632.50),60.],
	"waste3":[Vector3(13592,344,6850),Vector3(13699,74,6582),55.],
	"split":[Vector3(14214.,263.,5527.),Vector3(14224.,258.,5519.),61.],
	"steep":[Vector3(3469,18.6,11027),Vector3(3461.63,15.7,11031.59),59.],
	"star":[Vector3(25903.,35.,10315.),Vector3(25931.,19.,10288.),58.],
	"roof":[Vector3(25589.,22.,10931.),Vector3(25581.,17.,10922.),55.],
	"fogport":[Vector3(24514.,28.,13227.),Vector3(24501.,21.,13215.),58.],
	"slope":[Vector3(11093,15,10573),Vector3(11087,9.7,10565.6),54.]}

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
	for state in ["night","day"] if measure else ["morning","day","night"]:
		world.sky.hour={"day":14.,"morning":8.}.get(state,21.)
		world.sky.target_rain=1. if state=="rain" else 0.
		world.sky.rain=world.sky.target_rain

		for i in 24:await frame()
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
	for id in (["dam2","mast1","sun1","sun3","palm1","sea2","waste1","waste3"] if measure else eyes.keys()):
		if subset=="" or id in subset.split(","):await shot(id,measure)
	if meter:meter.close()
	world.queue_free()
	for i in 6:await process_frame
	print("FAILED ",bad)
	quit(1 if bad else 0)

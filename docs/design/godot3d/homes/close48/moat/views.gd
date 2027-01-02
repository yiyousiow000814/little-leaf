extends SceneTree
const EYES = {
	"downstream":[Vector3(25436.8,17.6,12030.55),Vector3(25446.31,15.88,12032.83),52.,14.],
	"upstream":[Vector3(25452.1,20.6,12032.6),Vector3(25446.31,16.9,12032.83),56.,14.],
	"spill":[Vector3(25442.1,16.85,12027.32),Vector3(25446.31,15.7,12032.83),48.,14.],
	"gate":[Vector3(25674.8,37.8,12066.2),Vector3(25684.4,20.2,12036.1),53.,14.],
	"walk":[Vector3(25682.22,21.74,12048.4),Vector3(25685.07,22.1,12020.38),59.,10.1],
	"tower":[Vector3(26284.4,46.7,9264.2),Vector3(26320.,49.9,9236.),50.,14.4],
	"ramp":[Vector3(26320.05,35.5,9246.4),Vector3(26314.2,35.66,9244.6),68.,18.5],
	"deck":[Vector3(26320.46,61.07,9240.71),Vector3(26319.55,60.37,9235.81),64.,16.25],
	"lamps":[Vector3(26673.95,34.76,9424.84),Vector3(26673.,34.04,9414.65),60.,18.5],
}
var world
var clock=0.
func _initialize():
	run.call_deferred()

func frame():
	clock+=1./30.
	world.atmosphere(clock)
	world.update_lod()
	await RenderingServer.frame_post_draw

func run():
	var output=OS.get_environment("CAFE_OUT")
	var subset=OS.get_environment("TARGETS")
	var burst=OS.get_environment("MOAT_BURST")
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.06
	world.sky.rate=0.
	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	var places=world.get_node("places")
	for id in EYES:
		if subset!="" and not id in subset.split(","):continue
		var view=EYES[id]
		world.cam.look_at_from_position(view[0],view[1])
		world.cam.fov=view[2]
		world.sky.hour=view[3]
		world.update_lod(true)
		for i in range(540):
			await frame()
			if i%10!=9:continue
			places.focus(view[0])
			if i>=29 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
			assert(i<539)
		for i in 8:await frame()
		var shot=root.get_texture().get_image()
		print("Shot ",id," ",places.active.size()," / ",places.wanted.size())
		var err=shot.save_jpg(output+"/"+id+".jpg",.95)
		assert(err==OK)
		if id in burst.split(","):
			for j in 8:
				await frame()
				root.get_texture().get_image().save_png(output+"/"+id+str(j)+".png")
	world.queue_free()
	for i in 5:await process_frame
	quit()

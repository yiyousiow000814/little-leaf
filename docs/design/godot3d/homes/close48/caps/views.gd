extends SceneTree
const EYES = {
	"winter":[Vector3(21851.1,244.8,6138.65),Vector3(21793.,209.,6124.),52.,14.],
	"seat":[Vector3(21823.71,210.36,6099.35),Vector3(21821.29,209.31,6098.),41.,14.],
	"wood":[Vector3(21797.96,209.43,6411.43),Vector3(21793.65,207.21,6416.4),50.,14.],
	"fence":[Vector3(21697.36,210.06,6129.22),Vector3(21696.7,209.12,6127.41),53.,14.],
	"lamp":[Vector3(21819.1,213.81,6125.19),Vector3(21822.5,212.57,6127.5),41.,14.],
	"lantern":[Vector3(21686.9,210.66,6112.78),Vector3(21685.4,210.13,6110.8),51.,14.],
	"pine":[Vector3(21691.9,210.05,6129.43),Vector3(21682.6,210.67,6128.9),52.,14.],
	"limbs":[Vector3(21784.45,210.29,6136.85),Vector3(21788.7,213.61,6129.9),55.,14.],
	"walk":[Vector3(21779.98,207.15,6441.6),Vector3(21778.6,207.31,6436.81),58.,14.],
	"fade":[Vector3(21698.,290.,5926.),Vector3(21569.,228.,5962.),55.,14.],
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
	var burst=OS.get_environment("CAPS_BURST")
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
		for i in range(1100):
			await frame()
			if i%10!=9:continue
			places.focus(view[0])
			if i>=29 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
			assert(i<1099)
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

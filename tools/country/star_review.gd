extends SceneTree
## Fixed poses shared by the old and new world captures.
const SHOTS = {
	"Street":[Vector3(25208,13.31,9814),Vector3(25210,17.35,9836),14.],
	"Gallery":[Vector3(25204.25,19.3,9839),Vector3(25215,20.1,9852),15.],
	"Sunrise":[Vector3(25211,18.7,9821),Vector3(25202,20.,9815),8.7],
	"Avenue":[Vector3(25409,16.,10260),Vector3(25419,23.,10279),13.],
	"Blue":[Vector3(25208,13.31,9814),Vector3(25210,17.35,9836),19.7],
	"Station":[Vector3(25701,15.75,10351),Vector3(25732,20.66,10350),15.],
	"Cloud":[Vector3(25404,15.4,10351),Vector3(25394,22,10337),21.],
	"Inside":[Vector3(25217.05,16.45,9812.78),Vector3(25212,16.35,9812.78),13.],
	"Threshold":[Vector3(25214.18,16.45,9812.78),Vector3(25217,16.2,9812.78),13.],
	"Hospital":[Vector3(25412,15.99,11060),Vector3(25451,20.26,11060),10.],
	"Upper":[Vector3(25208,18.6,9811.7),Vector3(25213,17.7,9814),12.]
}
var output=OS.get_environment("CAFE_OUT")
var world
func _initialize():call_deferred("run")
func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.near=.047
	cam.fov=66.
	var count=0
	var film=OS.get_cmdline_user_args().has("--star-film")
	var route = ["Street","Gallery","Sunrise","Avenue","Upper","Inside","Threshold","Blue","Cloud"] if film else SHOTS.keys()
	for key in route:
		if OS.get_cmdline_user_args().has("--rooms-only") and not key in ["Inside","Threshold","Avenue","Upper","Hospital"]:continue
		var view=SHOTS[key]
		world.sky.hour=view[2]
		cam.look_at_from_position(view[0],view[1])
		world.update_lod(true)
		var places=world.get_node("places")
		for i in 900:
			world.atmosphere(2.)
			world.update_lod()
			await process_frame
			if i%15==14:
				places.focus(cam.position)
				if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		for i in 20:await RenderingServer.frame_post_draw
		print(key," ",places.active.size(),"/",places.wanted.size()," ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		if not film:
			root.get_texture().get_image().save_png(output.path_join(key+".png"))
			continue
		for i in 120:
			var t=float(i)/119.
			var delta=Vector3(0,0,4.8*t)
			if key in ["Station","Avenue","Cloud"]:delta=Vector3(4.5*t,0,0)
			if key=="Inside":
				delta=Vector3(-2.99*smoothstep(.05,.94,t),0,0)
			if key=="Threshold":
				delta=Vector3(1.95*smoothstep(.05,.94,t),0,0)
			if key=="Upper":delta=Vector3(1.4*t,.26*t,1.8*t)
			cam.look_at_from_position(view[0]+delta,view[1]+delta*.76)
			world.atmosphere(2.+i/30.)
			world.update_lod()
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(output.path_join("%04d.jpg"%count),.96)
			count+=1
	world.free()
	quit()

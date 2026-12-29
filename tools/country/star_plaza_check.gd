extends SceneTree
## Street-level verification of the shared plaza in the streamed world.
const POSES={
	"StageDay":[14.,Vector3(25403.,15.55,10344.),Vector3(25397.3,16.15,10338.1),37.],
	"StageNight":[20.,Vector3(25403.,15.55,10344.),Vector3(25397.3,16.15,10338.1),37.],
	"Gate":[14.,Vector3(25390.,15.6,10340.55),Vector3(25396.,15.1,10337.4),59.],
	"Plan":[14.,Vector3(25397.7,25.,10339.),Vector3(25397.7,13.8,10338.9),52.],
	"Street":[20.,Vector3(25405.,15.6,10348.),Vector3(25397.3,19.6,10338.1),64.],
	"Posters":[14.,Vector3(25379.,15.7,10343.6),Vector3(25378.,15.8,10340.),56.],
	"PosterB":[14.,Vector3(25387.,15.7,10344.7),Vector3(25387.,15.8,10340.),47.],
	"Side":[14.,Vector3(25406.5,15.5,10325.),Vector3(25399.5,15.75,10323.),55.],
	"Flags":[14.,Vector3(25408.,15.55,10327.),Vector3(25410.,18.9,10309.),57.],
	"Flag":[14.,Vector3(25404.,15.55,10333.),Vector3(25402.6,18.,10326.),42.],
	"Approach":[20.,Vector3(25457.,15.71,10352.),Vector3(25397.3,20.5,10338.1),39.]
}
var folder=OS.get_environment("CAFE_OUT")

func _initialize():call_deferred("run")

func run():
	if folder.is_empty() or DirAccess.make_dir_recursive_absolute(folder)!=OK:
		quit(1)
		return
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.sky.rate=0.
	world.cam.near=.047
	var places=world.get_node("places")
	for key in POSES:
		var p=POSES[key]
		world.cam.look_at_from_position(p[1],p[2])
		world.cam.fov=p[3]
		world.sky.hour=p[0]
		world.sky.advance(0.)
		world.update_lod(true)
		for i in 700:
			world.update_lod()
			world.atmosphere(2.)
			await process_frame
			if i%15==14:
				places.focus(p[1])
				if i>=59 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		for i in 12:await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image()
		if img.save_jpg(folder.path_join(key+".jpg"),.96)!=OK:
			quit(1)
			return
		var plaza=places.city_marks.get_node("StarPlaza")
		var count=0
		for sheet in plaza.get_children():
			if sheet is MeshInstance3D and sheet.mesh is QuadMesh:count+=1
		var lit=0
		for lamp in plaza.lights:
			if lamp.visible:lit+=1
		if not plaza.complete or count!=14 or plaza.lights.size()!=2 or (key=="StageDay" and lit!=0) or (key=="StageNight" and lit!=2):
			push_error("Missing art or incorrect light state at "+key)
			quit(1)
			return
		print(key," panels ",count," spotlights ",lit)
		print(key," ",places.active.size(),"/",places.wanted.size()," grade ",world.height_at(25397.3,10338.1,true))
	# Travel beyond the city boundary and back. The stage and its lights
	# must be freed and reconstructed once, even on a very fast return.
	var old=weakref(places.city_marks.get_node("StarPlaza"))
	world.cam.position=Vector3(24500.,16.,8700.)
	for i in 6:await process_frame
	if old.get_ref()!=null:
		push_error("Stage still resident beyond town boundary")
		quit(1)
		return
	world.cam.position=POSES.StageNight[1]
	for i in 40:await process_frame
	var again=places.city_marks.get_node("StarPlaza")
	if not again.complete or again.lights.size()!=2:
		push_error("Stage not rebuilt")
		quit(1)
		return
	print("Reload passed")
	world.queue_free()
	for i in 6:await process_frame
	quit()

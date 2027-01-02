extends SceneTree
## Street-level verification of the shared plaza in the streamed world.
const POSES={
	"Close":[14.,Vector3(25403.,15.74,10344.),Vector3(25397.3,16.02,10338.1),23.],
	"Profile":[14.,Vector3(25401.12,15.95,10335.42),Vector3(25397.38,15.98,10338.1),40.],
	"Reverse":[14.,Vector3(25398.4,16.3,10335.18),Vector3(25397.38,15.98,10338.1),40.],
	"Window":[14.,Vector3(25378.92,15.7,10343.96),Vector3(25378.8,15.85,10340.47),42.],
	"Pennant":[14.,Vector3(25403.8,15.77,10321.8),Vector3(25402.05,18.7,10326.5),33.],
	"Blueberry":[14.,Vector3(25373.85,15.7,10342.98),Vector3(25375.9,15.89,10340.),42.],
	"Mint":[14.,Vector3(25403.,15.7,10327.32),Vector3(25399.6,15.90,10327.16),42.],
	"Peach":[14.,Vector3(25403.1,15.7,10318.72),Vector3(25399.7,15.89,10318.3),42.],
	"MintFlag":[14.,Vector3(25416.2,15.77,10328.2),Vector3(25417.98,18.7,10323.5),33.],
	"BlueberryFlag":[14.,Vector3(25405.2,15.8,10308.75),Vector3(25402.05,18.7,10304.),34.],
	"EncoreFlag":[14.,Vector3(25416.2,15.77,10305.7),Vector3(25417.98,18.7,10301.),33.],
	"FruitFlag":[14.,Vector3(25403.8,15.77,10277.3),Vector3(25402.05,18.7,10282.),33.],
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

func check_sill() -> bool:
	var fp=FileAccess.open("res://town/star/yards00.bin",FileAccess.READ)
	fp.seek(6083447)
	var vertices=preload("res://terrain/places/main.gd").block(fp).to_vector3_array()
	if vertices.size()!=2550:return false
	var before=vertices.duplicate()
	preload("res://town/star_plaza.gd").lower_sill(vertices)
	var count=0
	for i in vertices.size():
		if before[i]==vertices[i]:continue
		if i<754*3 or i>=832*3:return false
		if not (before[i]-vertices[i]).is_equal_approx(Vector3.UP*.85):return false
		count+=1
	for first in [754,828]:
		var rise=vertices[(first+3)*3+1].y-vertices[first*3].y
		if not is_equal_approx(rise,.36):return false
	print("Sill 4109: ",count," cap vertices, height 0.360 m at both ends")
	return count==186


func run():
	if not check_sill():
		push_error("Changed sill dimensions or topology")
		quit(1)
		return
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
		var reliefs=0
		for sheet in plaza.get_children():
			if sheet is MeshInstance3D and (sheet.mesh is QuadMesh or sheet.has_node("Backing")):count+=1
			if sheet.has_node("Backing"):
				var relief=sheet.get_node("Backing")
				if is_equal_approx(relief.mesh.get_aabb().size.z,.02) and relief.material_override.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and sheet.material_override.cull_mode==BaseMaterial3D.CULL_BACK:
					if sheet.material_override.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and sheet.mesh is ArrayMesh:reliefs+=1
		var lit=0
		for lamp in plaza.lights:
			if lamp.visible:lit+=1
		if not plaza.complete or reliefs!=4 or count!=14 or plaza.lights.size()!=2 or (key=="StageDay" and lit!=0) or (key=="StageNight" and lit!=2):
			push_error("Missing art or incorrect light state at "+key)
			quit(1)
			return
		print(key," panels ",count," reliefs ",reliefs," spotlights ",lit)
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

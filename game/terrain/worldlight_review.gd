extends SceneTree
## Run with --headless for the checks. Set LIGHT_QA to a directory containing
## shots.json and run with a display to also take matched in-world photos.
var errors := 0

func _initialize():
	call_deferred("check")

func verify(ok: bool, context: String):
	if not ok:
		errors += 1
		if errors <= 8:
			push_error(context)

func sample(world):
	var rig = world.sky
	var palette = rig.palette
	var reference = preload("res://look/style.gd").new()
	var peak := 0.
	var samples := 0
	verify(palette.zones.size() == reference.PLACES.size(), "Missing district")
	rig.hour = 14.
	rig.rate = 0.
	rig.target_rain = 0.
	rig.rain = 0.
	for key in palette.zones:
		var area: Rect2 = palette.zones[key]
		for normal in [Vector2.RIGHT,Vector2.LEFT,Vector2.UP,Vector2.DOWN]:
			var start: Vector2 = area.get_center()+normal*area.size*.5
			var previous := 0.
			for metre in range(160,-121,-1):
				var point: Vector2 = start+normal*metre
				world.cam.position = Vector3(point.x,world.height_at(point.x,point.y,true)+2.,point.y)
				rig.advance(0.)
				var difference: float = absf(palette.strength-previous)
				verify(difference < .01,key+" blend discontinuity")
				peak = maxf(peak,difference)
				previous = palette.strength
				if metre==160 or (metre==-120 and palette.neighbours[key].all(func(neighbour):return palette.signed_gap(point,neighbour)>=85.)):
					reference.place = "" if metre==160 else key
					var wanted = reference.at(rig.hour)
					for i in wanted.size():
						verify(is_equal_approx(wanted[i],palette.row[i]) if wanted[i] is float else wanted[i].is_equal_approx(palette.row[i]),key+" row "+str(i))
				samples += 1
	var defaults := 0
	var places = world.get_node("places")
	for key in places.regions:
		if palette.zones.has(key):continue
		var point: Vector2 = places.regions[key].get_center()
		world.cam.position = Vector3(point.x,world.height_at(point.x,point.y,true)+2.,point.y)
		rig.advance(0.)
		verify(palette.local.is_empty() and palette.strength==0.,key+" should use base palette")
		defaults += 1
	for moment in [7.,17.,20.,24.]:
		rig.hour = moment
		rig.advance(0.)
		verify(rig.sun.visible if moment<18. else rig.moon.visible, "Light at "+str(moment))
		if moment<18.:
			verify((rig.sun.global_basis.z.x>0.)==(moment<12.),"Sun direction")
		if moment==20.:
			verify(places.materials[1].get_shader_parameter("evening")>.95,"Night glazing")
	rig.hour = 14.
	rig.advance(0.)
	var dry: float = rig.env.fog_density
	rig.target_rain = 1.
	rig.advance(2.)
	verify(rig.rain>0. and rig.env.fog_density>dry,"Rain")
	rig.target_rain = 0.
	rig.advance(3.)
	verify(rig.rain==0. and is_equal_approx(dry,rig.env.fog_density),"Returning to clear weather")
	print("WORLDLIGHT zones=",palette.zones.size()," base=",defaults," samples=",samples," max_step=",peak," errors=",errors)

func vec(p):
	return Vector3(p[0],p[1],p[2])

func check():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	if not world.has_node("places") or (not world.sky and not OS.get_cmdline_user_args().has("--legacy-look")):
		push_error("Incomplete world loading")
		quit(1)
		return
	if world.sky:
		sample(world)
	var out=OS.get_environment("LIGHT_QA")
	if not out.is_empty() and DisplayServer.get_name()!="headless":
		await photos(world,out)
	world.queue_free()
	for i in 4:await process_frame
	quit(0 if errors==0 else 1)

func photos(world,out):
	var shots=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("shots.json")))
	world.cam.near=.075
	for shot in shots:
		var cam=world.cam
		cam.fov=shot.fov
		cam.look_at_from_position(vec(shot.eye),vec(shot.at))
		if world.sky:
			world.sky.hour=shot.hour
			world.sky.target_rain=shot.get("rain",0)
			world.sky.rain=world.sky.target_rain
		world.update_lod(true)
		world.atmosphere(100.)
		var shelf=world.get_node("places")
		var pending=0
		for i in 420:
			await RenderingServer.frame_post_draw
			shelf.lock.lock()
			pending=shelf.work.size()+shelf.results.size()+shelf.uploading.size()+int(shelf.busy!=-2147483648)
			shelf.lock.unlock()
			if i>14 and pending==0:break
		for i in 6:await RenderingServer.frame_post_draw
		var image=root.get_texture().get_image()
		verify(pending==0,shot.name+" loading")
		verify(image.save_jpg(out.path_join(shot.name+".jpg"),.95)==OK,shot.name+" write")
		print(shot.name," active=",shelf.active.size()," pending=",pending," eye=",shot.eye," bed=",world.height_at(cam.position.x,cam.position.z)," fog=",cam.environment.fog_density," light=",cam.environment.ambient_light_color)

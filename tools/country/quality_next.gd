extends SceneTree
## Independent samples using quality_review.gd's five original camera poses.
## Launch once per preset so texture changes take effect at load time.
const SHOTS := {
	"forest": [Vector3(3168, 3.5, 3800), Vector3(.16, .02, -1), 14.0],
	"maple": [Vector3(24769, 64, 6530), Vector3(.26, -.46, 1), 14.0],
	"sakura": [Vector3(21379.2, 1.76, 12793.2), Vector3(-.12, .08, -1), 14.0],
	"coast": [Vector3(6442.1, 1.82, 11426.3), Vector3(1, .06, -.22), 14.0],
	"star": [Vector3(25405, 2.12, 10359), Vector3(.44, .18, -1), 21.5]
}
const FRAMES := 120
var world
var q
var failures := 0
var folder := OS.get_environment("CAFE_OUT")

func _initialize():
	call_deferred("run")

func textures() -> Dictionary:
	var result := {}
	for name in ["earth_tint","ocean_tint","ground","runoff","inland","dryland"]:
		var tex: Texture2D = world.mats[0].get_shader_parameter(name)
		result[name] = [tex.get_width(), tex.get_height()]
		for i in range(1,4):
			if world.mats[i].get_shader_parameter(name) != tex:
				push_error("Different terrain texture copies: " + name)
				failures += 1
	return result

func sample(key: String, row: Dictionary):
	var shot: Array = SHOTS[key]
	var pos: Vector3 = shot[0]
	var places = world.get_node("places")
	world.sky.hour = shot[2]
	world.cam.position = pos + Vector3.UP * world.height_at(pos.x, pos.z, true)
	world.cam.basis = Basis.looking_at(shot[1], Vector3.UP)
	world.update_lod(true)
	world.cam.position.y = pos.y + world.height_at(pos.x, pos.z, true)
	var settled := false
	for i in 720:
		world.atmosphere(4.)
		world.update_lod()
		await process_frame
		if i % 15 == 14:
			places.focus(world.cam.position)
			if i >= 89 and places.active.size() >= places.wanted.size() and world.cover.tufts.settled():
				settled = true
				break
	if not settled: failures += 1
	for i in 18: await RenderingServer.frame_post_draw
	var deltas := PackedInt64Array()
	var focused := true
	var previous := Time.get_ticks_usec()
	for frame in FRAMES:
		world.atmosphere(4.+frame/60.)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		deltas.append(now-previous)
		previous = now
		focused = focused and DisplayServer.window_is_focused()
	var ordered := deltas.duplicate()
	ordered.sort()
	var count := 0
	var total := 0
	for node in get_nodes_in_group("quality_scatter"):
		if node.get_meta("quality_scatter") != "plants": continue
		var mm: MultiMesh = node.multimesh
		total += mm.instance_count
		count += mm.instance_count if mm.visible_instance_count < 0 else mm.visible_instance_count
	var heights := []
	for x in [-2.,0.,2.]:
		for z in [-2.,0.,2.]:
			heights.append(world.height_at(pos.x+x,pos.z+z,true))
	var result := {
		"eye":str(world.cam.position),"surface_m":heights,"hour":world.sky.hour,
		"settled":settled,"focused":focused,"plants":[count,total],
		"shadow_m":world.sky.sun.directional_shadow_max_distance,
		"ground_detail":world.cover.shared.cover_detail,
		"primitives":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		"draws":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		"vram_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),
		"fps":FRAMES*1000000./Array(deltas).reduce(func(a,b):return a+b,0),
		"p95_ms":ordered[ceili(FRAMES*.95)-1]*.001,"max_ms":ordered[-1]*.001,"us":Array(deltas)
	}
	row.scenes[key] = result
	world.atmosphere(4.)
	for i in 12: await RenderingServer.frame_post_draw
	var image: Image = root.get_texture().get_image()
	if image.save_png(folder.path_join(key+".png")) != OK: failures += 1
	print(key," ",result.eye," ",settled," ",result.primitives," ",result.draws)

func check_layers():
	var stream := FileAccess.open("res://terrain/atlas/full.bin", FileAccess.READ)
	for i in 5:
		var raw := stream.get_32()
		var packed := stream.get_32()
		stream.seek(stream.get_position()+packed)
	for size in [Vector2i(4668,2934),Vector2i(2334,1467)]:
		var n := stream.get_32()
		var length := stream.get_32()
		var data := stream.get_buffer(length).decompress(n,FileAccess.COMPRESSION_DEFLATE)
		var source := Image.create_from_data(size.x,size.y,false,Image.FORMAT_RGB8,data)
		for key in ["low","medium","high","best"]:
			q.use_preset(key,false)
			var texture:Image = q.fit_texture(source)
			var same := is_same(texture,source)
			var limit := mini(size.x,int(q.number("textures","longest")))
			if texture.get_width()!=limit or same!=(limit==size.x) or source.get_data()!=data:
				failures += 1
			print(key," ",size," -> ",texture.get_size()," same object=",same)
	quit(0 if failures==0 else 1)

func run():
	q = root.get_node("Quality")
	if "--check-colour" in OS.get_cmdline_user_args():
		check_layers()
		return
	if folder.is_empty() or DisplayServer.get_name()=="headless":
		quit(1)
		return
	folder = folder.path_join(q.preset())
	DirAccess.make_dir_recursive_absolute(folder)
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	seed(765)
	world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual = true
	world.cam.near = .047
	world.cam.fov = 67.
	world.sky.rate = 0.
	var row := {
		"gpu":RenderingServer.get_video_adapter_name(),"engine":Engine.get_version_info().string,
		"renderer":RenderingServer.get_current_rendering_method(),"preset":q.preset(),
		"viewport":str(root.size),"scale":root.scaling_3d_scale,"msaa":root.msaa_3d,"taa":root.use_taa,
		"textures":textures(),"scenes":{}
	}
	print("TEXTURES ",row.textures)
	for key in SHOTS:
		await sample(key,row)
	var output := FileAccess.open(folder.path_join("samples.json"),FileAccess.WRITE)
	output.store_line(JSON.stringify(row))
	output.close()
	world.queue_free()
	for i in 5: await process_frame
	quit(0 if failures==0 else 1)

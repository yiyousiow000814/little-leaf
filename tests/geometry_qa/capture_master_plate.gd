extends SceneTree
## Editor-free calibration proof. Only production painters draw subjects.
const SIZE = Vector2i(1560, 1320)

class Plate extends "res://scripts/rendering/illustrated_cafe.gd":
	const S = 3.0
	var turn = 0
	var rows = []

	func _ready():
		set_process(false)
		use_retained_head_nodes = false
		use_native_object_nodes = false
		use_cached_heads = false
		use_cached_moving_art = false
		furniture_art.cache_enabled = false

	func project(v):
		return Vector2(39*(v.x-v.y), 19.5*(v.x+v.y))

	func xy(v):
		return [v.x, v.y]

	func object_at(kind, p, r):
		art_transform(p, 0, Vector2.ONE*S)
		item(kind, Vector2.ZERO, r, 0)
		rows.append({"kind":kind,"anchor":xy(p),"turn":r})

	func actor_at(index, p, heading, action, target=Vector2.ZERO):
		var sign_x = -1.0 if heading.x-heading.y < -0.01 else 1.0
		var rear = heading.x+heading.y < 0
		var flip = Vector2(sign_x,1)
		var cooking = action=="cooking"
		var settings = {"mirror":sign_x,"view_back":rear,"seat_mix":1.0 if action=="sit" else 0.0,
			"action":"cooking" if cooking else "idle","role":"chef" if cooking else "customer",
			"shirt":["9cbbbd","c98e83","d6b16b"][index] if not cooking else "739c7f",
			"cooking_elapsed":1.0,"cooking_remaining":8.0,"cooking_strength":1.0,
			"chef_hat":cooking,"cooking_grip":cooking,"reach":(target-p)*flip/S}
		art_transform(p,0,flip*S)
		var pose = directional_character.draw(self,Vector2.ZERO,index,rear,false,0,cooking,false,settings)
		var anchors = {}
		for key in pose:
			if pose[key] is Vector2:
				anchors[key] = xy(p+pose[key]*S*flip)
		if cooking:
			for key in ["elbow","hand","shoulder","grip_target"]:
				anchors[key] = xy(p+(pose.body+pose.cooking_pose[key])*S*flip)
		rows.append({"species":["bunny","fox","bear"][index],"pose":action,"anchor":xy(p),
			"anchors":anchors,"heading":xy(heading),"mirror":sign_x,"back":rear})

	func _draw():
		rows.clear()
		art_transform(Vector2.ZERO)
		draw_rect(Rect2(0,0,1560,1320),Color("f8f5ec"))
		var front = [Vector2.DOWN,Vector2.LEFT,Vector2.UP,Vector2.RIGHT][turn]
		var step = project(front)*S
		var behind = step.y<0
		for i in 3:
			var x = 260+i*520
			actor_at(i,Vector2(x,240),-front,"stand")
			var table = Vector2(x,525)-step*0.315
			var seat = table+step*(1.0-DiningPlacement.CHAIR_PULL)
			if not behind:
				object_at("table",table,turn)
			art_transform(seat,0,Vector2.ONE*S)
			if behind:
				_chair(Vector2.ZERO,turn,true)
			_chair(Vector2.ZERO,turn,false)
			rows.append({"kind":"chair","anchor":xy(seat),"turn":turn})
			actor_at(i,seat,-front,"sit")
			art_transform(seat,0,Vector2.ONE*S)
			if not behind:
				_chair(Vector2.ZERO,turn,true)
			else:
				object_at("table",table,turn)
			var stove = Vector2(x,870)-step*0.34
			var work = stove+step*(1.0-FurnitureArt.CookingFood.WORK_INSET)
			var grip = stove+FurnitureArt.stove_handle_points(turn)[1]*S
			if not behind:
				object_at("stove",stove,turn)
			actor_at(i,work,-front,"cooking",grip)
			if behind:
				object_at("stove",stove,turn)
		var along = project(Vector2.RIGHT.rotated(turn*PI/2))*S
		var modules = ["counter","sink","stove","beverage"]
		for index in 4:
			var k = index if along.y>0 else 3-index
			object_at(modules[k],Vector2(345,1160)+along*(k-1.5),turn)
		for i in 4:
			object_at(["register","plant","lamp","bookshelf"][i],Vector2(805+i*203,1190),turn)
		art_transform(Vector2.ZERO)

func _initialize():
	run.call_deferred()

func run():
	var output = OS.get_environment("GEOMETRY_CALIBRATION_OUTPUT")
	var revision = OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length()!=40 or not revision.is_valid_hex_number(false) or FileAccess.get_file_as_string("res://geometry_qa_disposable.txt").strip_edges()!=revision or "saveguard" not in OS.get_user_data_dir() or not DirAccess.dir_exists_absolute(output) or DisplayServer.get_name()=="headless":
		quit(2)
		return
	var viewport = SubViewport.new()
	viewport.size = SIZE
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var plate = Plate.new()
	viewport.add_child(plate)
	var frames = []
	for turn in 4:
		plate.turn=turn
		plate.queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path = output.path_join("turn-%s.png"%turn)
		if viewport.get_texture().get_image().save_png(path)!=OK:
			quit(3)
			return
		frames.append({"turn":turn,"rows":plate.rows.duplicate(true),"sha256":FileAccess.get_sha256(path)})
	var file = FileAccess.open(output.path_join("plates.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"source_revision":revision,"scale":Plate.S,"frames":frames,
		"engine":Engine.get_version_info().string,"adapter":RenderingServer.get_video_adapter_name()}, " ", true, true))
	file.close()
	viewport.queue_free()
	await process_frame
	quit()

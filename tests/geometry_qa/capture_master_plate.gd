extends SceneTree
## Editor-free calibration proof. Only production painters draw subjects.
const SIZE = Vector2i(1360, 880)

class Plate extends "res://scripts/rendering/illustrated_cafe.gd":
	# Match the 1360×880 native fit camera at zoom 2.2.
	const S = 36.0 / 17.0
	const Meal = preload("res://scripts/rendering/dining_pose.gd")
	var progress = 0.235 / 4.0
	var layer = ""
	var facing = Vector2.DOWN

	func _table_guest_direction(_id: int) -> Vector2:
		return facing

	func enabled(part):
		return layer.is_empty() or layer=="composite" or layer==part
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

	func actor_at(index, p, heading, action, target=Vector2.ZERO, overlay=false):
		var sign_x = -1.0 if heading.x-heading.y < -0.01 else 1.0
		var rear = heading.x+heading.y < 0
		var flip = Vector2(sign_x,1)
		var cooking = action=="cooking"
		var eating = action=="sit"
		var split = (cooking or eating) and not rear
		var settings = {"mirror":sign_x,"view_back":rear,"seat_mix":1.0 if action=="sit" else 0.0,
			"action":"cooking" if cooking else ("eating" if eating else "idle"),
			"hide_reach":split and not overlay,"reach_overlay":overlay,"progress":progress,"role":"chef" if cooking else "customer",
			"shirt":["9cbbbd","c98e83","d6b16b"][index] if not cooking else "739c7f",
			"cooking_elapsed":1.0,"cooking_remaining":8.0,"cooking_strength":1.0,
			"chef_hat":cooking,"cooking_grip":cooking,"reach":(target-p)*flip/S}
		art_transform(p,0,flip*S)
		var pose = directional_character.draw(self,Vector2.ZERO,index,rear,false,0,cooking,false,settings)
		if overlay:return
		var anchors = {}
		for key in pose:
			if pose[key] is Vector2:
				anchors[key] = xy(p+pose[key]*S*flip)
		if eating:
			for key in ["shoulder","hand","tip","plate_contact","mouth"]:
				anchors[key] = xy(p+(pose.body+pose.dining_pose[key])*S*flip)
		if cooking:
			for key in ["elbow","hand","wrist","shoulder","grip_target"]:
				anchors[key] = xy(p+(pose.body+pose.cooking_pose[key])*S*flip)
		rows.append({"species":["bunny","fox","bear"][index],"pose":action,"anchor":xy(p),
			"shirt":settings.shirt,"chef_hat":cooking,"foot_slots":[pose.near_slot,pose.far_slot],
			"anchors":anchors,"split":split,"heading":xy(heading),"mirror":sign_x,"back":rear})

	func _draw():
		rows.clear()
		art_transform(Vector2.ZERO)
		if layer.is_empty():draw_rect(Rect2(0,0,1360,880),Color("f8f5ec"))
		var front = [Vector2.DOWN,Vector2.LEFT,Vector2.UP,Vector2.RIGHT][turn]
		facing=front
		var step = project(front)*S
		var behind = step.y<0
		for i in 3:
			var x = 220+i*460
			if enabled("idle"):actor_at(i,Vector2(x,166),-front,"stand")
			var table = Vector2(x,366)-step*0.315
			var seat = table+step*(1.0-DiningPlacement.CHAIR_PULL)
			var diner = seat-step*0.12
			var dish = table+DiningPlacement.layout(front).plate*S
			if not behind:setting(table)
			art_transform(seat,0,Vector2.ONE*S)
			if behind and enabled("rail"):_chair(Vector2.ZERO,turn,true,"cottage")
			if enabled("seat"):_chair(Vector2.ZERO,turn,false,"cottage")
			rows.append({"kind":"chair","anchor":xy(seat),"turn":turn,"saved":xy(table+step)})
			if enabled("diner"):actor_at(i,diner,-front,"sit",dish)
			art_transform(seat,0,Vector2.ONE*S)
			if not behind:
				if enabled("rail"):_chair(Vector2.ZERO,turn,true,"cottage")
			else:
				setting(table)
				if enabled("spoon"):actor_at(i,diner,-front,"sit",dish,true)
			var stove = Vector2(x,594)-step*0.34
			var work = stove+step*(1.0-FurnitureArt.CookingFood.WORK_INSET)
			var grip = stove+FurnitureArt.stove_handle_points(turn)[1]*S
			if not behind and enabled("stove"):object_at("stove",stove,turn)
			if enabled("chef"):actor_at(i,work,-front,"cooking",grip)
			if behind:
				if enabled("stove"):object_at("stove",stove,turn)
				if enabled("grip"):actor_at(i,work,-front,"cooking",grip,true)
		if not enabled("fixtures"):
			art_transform(Vector2.ZERO)
			return
		var along = project(Vector2.RIGHT.rotated(turn*PI/2))*S
		var modules = ["counter","sink","stove","beverage"]
		for index in 4:
			var k = index if along.y>0 else 3-index
			object_at(modules[k],Vector2(255,766)+along*(k-1.5),turn)
		for i in 4:
			object_at(["register","plant","lamp","bookshelf"][i],Vector2(580+i*180,808),turn)
		art_transform(Vector2.ZERO)

	func setting(table):
		var layout = DiningPlacement.layout(facing)
		art_transform(table,0,Vector2.ONE*S)
		if enabled("table"):item("table",Vector2.ZERO,turn,0,"cottage_single")
		if enabled("dish"):_plate(layout.plate,Meal.remaining(progress))
		if enabled("cup"):_cup(layout.cup)
		rows.append({"kind":"table","anchor":xy(table),"turn":turn,
			"plate":xy(table+layout.plate*S),"cup":xy(table+layout.cup*S),"vase":xy(table+layout.vase*S)})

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
	viewport.transparent_bg = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var plate = Plate.new()
	viewport.add_child(plate)
	var frames = []
	for turn in 4:
		plate.turn=turn
		plate.layer=""
		plate.progress=0.235/4.0
		plate.queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path = output.path_join("turn-%s.png"%turn)
		if viewport.get_texture().get_image().save_png(path)!=OK:
			quit(3)
			return
		frames.append({"turn":turn,"rows":plate.rows.duplicate(true),"sha256":FileAccess.get_sha256(path)})
		# Optional source plates for offline sampling. Never loaded by the game.
		if OS.get_environment("GEOMETRY_LAYERS")=="1":
			var layers = []
			for part in ["composite","idle","table","dish","cup","seat","rail","diner","spoon","stove","chef","grip","fixtures"]:
				if part in ["spoon","grip"] and turn in [0,3]:continue
				plate.layer=part
				plate.queue_redraw()
				await process_frame
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var source = viewport.get_texture().get_image()
				var name = "turn-%s-%s.png"%[turn,part]
				var target = output.path_join(name)
				if source.save_png(target)!=OK:
					quit(4)
					return
				layers.append({"name":part,"file":name,"sha256":FileAccess.get_sha256(target)})
			frames.back()["layers"]=layers
			var samples = []
			plate.layer=""
			for phase in [0.0,0.20,0.26,0.40,0.54,0.78,0.99]:
				plate.progress=phase/4.0
				plate.queue_redraw()
				await process_frame
				await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var name = "meal-%s-%02d.png"%[turn,roundi(phase*100)]
				var target = output.path_join(name)
				if viewport.get_texture().get_image().save_png(target)!=OK:
					quit(5)
					return
				samples.append({"progress":plate.progress,"rows":plate.rows.duplicate(true),
					"file":name,"sha256":FileAccess.get_sha256(target)})
			frames.back()["samples"]=samples
	var file = FileAccess.open(output.path_join("plates.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"source_revision":revision,"scale":Plate.S,"viewport":[SIZE.x,SIZE.y],"progress":0.235/4.0,"fixture_sha256":FileAccess.get_sha256("res://tests/geometry_qa/capture_master_plate.gd"),"frames":frames,
		"engine":Engine.get_version_info().string,"adapter":RenderingServer.get_video_adapter_name()}, " ", true, true))
	file.close()
	viewport.queue_free()
	await process_frame
	quit()

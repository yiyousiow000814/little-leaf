extends SceneTree
## Evidence-only observer. It never writes a normal save or edits the initialized gameplay source.
const MainScene=preload("res://main.tscn")
const ScreenSize:=Vector2i(1360,880)
var records:={}
var output:=OS.get_environment("LL_PROVIDER_OUTPUT")
var fixture_only:="--fixture-only" in OS.get_cmdline_user_args()
var failed:=false

func _initialize():
	root.size=ScreenSize
	run.call_deferred()

func reject(reason:String)->bool:
	failed=true
	printerr("LL_PROVIDER_REFUSED ",reason)
	quit(2)
	return false

func scene():
	seed(123456)
	var game=MainScene.instantiate()
	root.add_child(game)
	current_scene=game
	if not is_instance_valid(game.illustration) or not game.fresh_start or game.save_recovery_blocked or not game.save_writes_suppressed:
		reject("expected isolated generated real Main scene")
		return null
	return game

func frame(game,id:String,detail:Dictionary)->bool:
	if records.has(id):return reject("duplicate case "+id)
	if not fixture_only:
		if not is_instance_valid(game.illustration) or not game.illustration.is_visible_in_tree():return reject("hidden scene "+id)
		game.illustration.queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		var image:=root.get_texture().get_image()
		if image==null or image.is_empty() or image.get_size()!=ScreenSize:return reject("no framebuffer "+id)
		if image.save_png(output.path_join(id+".png"))!=OK:return reject("PNG save "+id)
	if id in ["boot-loading","boot-welcome"]:
		if not game.cafe_intro.active or game.cafe_intro.preparing!=(id=="boot-loading"):
			return reject("unexpected intro state when sampling "+id)
		detail["world_seconds"]=game.animation_time
		detail["service_remainder"]=game._service_remainder
		detail["customers"]=game.model.customers.size()
	if id=="boot-playable":
		if game.cafe_intro.active or game.save_recovery_blocked or not game.save_writes_suppressed:
			return reject("not playable with intentionally isolated save policy")
		var saves:=0
		for name in DirAccess.get_files_at("user://"):
			if name.begins_with("little_leaf_illustrated") and name.ends_with(".json"):saves+=1
		detail["saved_games"]=saves
	records[id]=detail
	return true

func boot(game)->bool:
	if fixture_only:return true
	var readiness=game.startup_readiness
	if not is_instance_valid(readiness) or not game.cafe_intro.active or not readiness.cover.visible:return reject("native Loading gate absent")
	# Observe actual Loading without preventing the renderer from advancing state.
	if not await frame(game,"boot-loading",{"state":"loading"}):return false
	var ready=false
	for i in 540:
		await process_frame
		if game.startup_preparation_report.get("terminal_draws",0)>=4 and not game.cafe_intro.preparing:
			ready=true
			break
	if not ready or not game.cafe_intro.active or game.startup_preparation_report.ready!=2 or game.startup_preparation_report.fallback!=0:return reject("real atlases not ready")
	# Compare an explicit welcome clock, not a race against first process scheduling.
	game.cafe_intro.set_process(false)
	game.cafe_intro.discard_preparation_delta=false
	game.cafe_intro._process(.35)
	if not await frame(game,"boot-welcome",{"state":"welcome","ready_atlases":game.startup_preparation_report.ready,"terminal_frames":game.startup_preparation_report.terminal_draws}):return false
	var skip:=InputEventKey.new()
	skip.keycode=KEY_ESCAPE;skip.pressed=true
	root.push_input(skip)
	await process_frame
	var release:=InputEventKey.new()
	release.keycode=KEY_ESCAPE;release.pressed=false
	root.push_input(release)
	if game.cafe_intro.active or game.cafe_intro.held.has("key_%s"%KEY_ESCAPE):return reject("real welcome Skip not released")
	return await frame(game,"boot-playable",{"state":"cafe","fresh":game.fresh_start})

func actors(game,turn:int)->bool:
	game.set_process(false)
	game.illustration.set_process(false)
	game.cafe_intro.active=false
	game.paused=false
	game.model.operating_open=true
	var kind:="beverage"
	var station:={}
	for item in game.model.items:
		if item.kind==kind:station=item;break
	if station.is_empty():return reject("missing "+kind)
	# A deliberately generated, serviceable four-facing fixture. No existing profile is used.
	station.x=9;station.z=4;station.rot=turn
		
	game.model._notify()
	game._rebuild_furniture();game._sync_staff_duty()
	if not game.model.workface_accessible(station):return reject("blocked synthetic "+kind+" facing "+str(turn))
	if game.illustration.plain_water==null or not game.illustration.plain_water.can_paint(turn):return reject("signed Water provider not installed")
	var art=game.illustration
	art.zoom=1.4
	art.update_projection()
	art.pan_offset+=Vector2(780,500)-art.iso(station.x+.5,station.z+.5)
	art.update_projection();game._update_ui()
	game.model._spawn_customer()
	if game.model.customers.size()!=1:return reject("first customer not admitted")
	var guest_id:int=game.model.customers[0].id
	var expected:=["station","staff","table"]
	var captured:=0
	for step in 2500:
		game.model._arrival_elapsed=0.0
		game._tick_live_service(.1);game._animate_staff(.1);game.animation_time+=.1
		art.update_motion(.1)
		var order:Dictionary=game.service_guests.get(guest_id,{})
		if order.is_empty():continue
		var state=str(order.get("drink_owner",""))
		if state!=expected[captured]:continue
		if not art.plain_water.serves(art,order):return reject("wrong signed cup custody")
		var phase:={"turn":turn,"step":step,"station":int(station.id),"actor_guest":guest_id,"token":int(order.token),"custody":state,"art_ready":true}
		if not await frame(game,"turn%d-%s"%[turn,state],phase):return false
		captured+=1
		if captured==expected.size():break
	if captured!=expected.size():return reject("unreached actual service cases for "+str(turn)+": "+str(captured))
	return true

func run():
	if not "saveguard-provider" in OS.get_user_data_dir():
		reject("not a disposable Water profile");return
	if not fixture_only:
		if output.is_empty() or DisplayServer.get_name().to_lower()!="x11" or not RenderingServer.get_video_adapter_name().to_lower().begins_with("llvmpipe"):
			reject("real X11 llvmpipe display required");return
		if not DirAccess.dir_exists_absolute(output) or not DirAccess.get_files_at(output).is_empty():
			reject("fresh evidence directory required");return
	for turn in range(4):
		var game=scene()
		if game==null:return
		if turn==0 and not await boot(game):return
		if not await actors(game,turn):return
		current_scene=null
		game.queue_free();await process_frame
	if failed:return
	if fixture_only:
		print("LL_PROVIDER_FIXTURE_ONLY ",JSON.stringify(records));quit(0);return
	var result:=FileAccess.open(output.path_join("frames.json"),FileAccess.WRITE)
	if result==null:
		reject("could not write finished manifest");return
	result.store_string(JSON.stringify({"scope":"water","engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),"renderer":RenderingServer.get_video_adapter_name(),"frames":records,"fixture_only":false}));result.close()
	print("LL_PROVIDER_RENDERED ",records.size());quit(0)

extends SceneTree
## Run with a disposable user data directory.
## godot --headless --path game --script res://quality/test_menu.gd -- --empty-profile
var bad:=0
func check(test,what):
	if not test:bad+=1
	print("ok " if test else "FAILED ",what)
func _initialize():
	call_deferred("run")
func key(k):
	var event=InputEventKey.new()
	event.keycode=k
	event.pressed=true
	root.push_input(event)
	event=event.duplicate()
	event.pressed=false
	root.push_input(event)
func run():
	print(OS.get_user_data_dir())
	if "--empty-profile" not in OS.get_cmdline_user_args() or FileAccess.file_exists("user://little_leaf_settings.cfg") or FileAccess.file_exists("user://thunder.cfg"):
		push_error("Use an empty test profile to protect saved preferences.")
		quit(2)
		return
	var cfg=ConfigFile.new()
	cfg.set_value("audio","music_track","automatic")
	cfg.set_value("audio","bgm_volume",45.)
	cfg.set_value("misc","untouched","yes")
	cfg.set_value("display","frame_rate",120)
	cfg.set_value("updates","last_seen_version","19")
	cfg.set_value("graphics","preset","high")
	cfg.save("user://little_leaf_settings.cfg")
	var old=ConfigFile.new()
	old.set_value("weather","reduce",true)
	old.set_value("weather","volume",.24)
	old.save("user://thunder.cfg")
	var quality=root.get_node("Quality")
	var menu=root.get_node("QualityMenu")
	var world=Node3D.new()
	root.add_child(world)
	current_scene=world
	menu._scene_changed()
	var prefs=menu.preferences()
	check(prefs.bgm_volume==45 and prefs.frame_rate==120 and prefs.last_seen_update_version=="19","audio updates 120")
	check(prefs.reduce_flashes and is_equal_approx(prefs.thunder_volume,.24),"thunder migrate")
	check(quality.preset()=="high","quality restored")
	var driver=preload("res://kit/thunder/calendar.gd").new()
	var storm_opts=preload("res://kit/thunder/options.gd").new()
	storm_opts.setup(driver)
	world.add_child(storm_opts)
	check(driver.reduced and is_equal_approx(driver.volume,.24),"calendar restored")
	await process_frame
	TranslationServer.set_locale("zh_CN")
	key(KEY_F8)
	await process_frame
	await process_frame
	check(menu.is_open() and paused,"F8 opens")
	if not menu.page:
		quit(3)
		return
	var page=menu.page
	check(page.preset_buttons.low.text=="低","Chinese")
	page.preset_buttons.low.pressed.emit()
	check(quality.preset()=="low" and prefs.reduce_flashes,"preset keeps accessibility")
	page.rows.resolution[4].pressed.emit()
	check(quality.preset()=="custom" and page.custom.visible,"custom")
	page.choices.frame_rate[0].pressed.emit()
	page.choices.vsync[false].pressed.emit()
	page.choices.fullscreen[true].pressed.emit()
	check(prefs.frame_rate==0 and Engine.max_fps==0 and not prefs.vsync and prefs.fullscreen,"independent display")
	page.choices.reduce_flashes[false].pressed.emit()
	page.slider.value=42
	check(not driver.reduced and is_equal_approx(driver.volume,.42),"live storm")
	key(KEY_ESCAPE)
	await process_frame
	check(not menu.is_open() and not paused,"Esc returns")
	TranslationServer.set_locale("en")
	key(KEY_ESCAPE)
	await process_frame
	await process_frame
	page=menu.page
	check(page.preset_buttons.low.text=="Low" and page.choices.frame_rate[0].button_pressed,"English and display UI")
	for w in [704,580,400,350,320]:
		page.size=Vector2(w,480)
		await process_frame
		await process_frame
		check(page.scroll.get_child(0).get_combined_minimum_size().x<=page.scroll.size.x,"layout at width %d"%w)
	page.close_button.pressed.emit()
	await process_frame
	check(not menu.is_open(),"Done returns")
	cfg=ConfigFile.new();cfg.load("user://little_leaf_settings.cfg")
	check(cfg.get_value("misc","untouched")=="yes" and cfg.get_value("graphics","preset")=="custom" and cfg.get_value("display","frame_rate")==0,"settings in one file")
	old.set_value("weather","volume",.68);old.save("user://thunder.cfg")
	var cafe=load("res://scripts/ui/cafe_settings.gd").new()
	check(not cafe.reduce_flashes and is_equal_approx(cafe.thunder_volume,.42),"old cfg ignored after import")
	cafe.set_audio_volume("SFX",37.)
	cfg.load("user://little_leaf_settings.cfg")
	check(cfg.get_value("graphics","resolution")==4 and cfg.get_value("audio","sfx_volume")==37 and cfg.get_value("updates","last_seen_version")=="19","audio save keeps graphics")
	for cap in [30,60,120,0]:
		cafe.set_frame_rate(cap)
		cafe.load_preferences()
		check(cafe.frame_rate==cap and Engine.max_fps==cap,"frame limit round trip %d"%cap)
	cafe.set_frame_rate(144)
	check(cafe.frame_rate==60,"invalid cap falls back to 60")
	cafe.persist_enabled=false
	cafe.set_frame_rate(30)
	cfg.load("user://little_leaf_settings.cfg")
	check(cfg.get_value("display","frame_rate")==60,"suppressed profile cannot write")
	cafe.persist_enabled=true
	check(menu._slow(PackedInt64Array([29000,23000,24000]),60) and not menu._slow(PackedInt64Array([29000,23000,24000]),30),"p95 thresholds")
	menu.settings=cafe
	quality.use_preset("high")
	for i in 1199:menu._record_interval(50000)
	check(not is_instance_valid(menu.prompt),"no prompt before 60 seconds")
	menu._record_interval(50000)
	await process_frame
	check(quality.preset()=="high" and is_instance_valid(menu.prompt),"ask first")
	menu.prompt.hide()
	await process_frame
	menu._offer_lower()
	check(not is_instance_valid(menu.prompt) and quality.preset()=="high" and not paused,"decline once")
	cafe.performance_prompted=false
	menu._offer_lower()
	await process_frame
	menu.prompt.get_ok_button().pressed.emit()
	await process_frame
	check(quality.preset()=="medium" and not paused,"accept drops one")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://thunder.cfg"))
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://little_leaf_settings.cfg"))
	print("failures ",bad)
	quit(1 if bad else 0)

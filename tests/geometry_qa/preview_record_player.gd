extends SceneTree

func _initialize():
	run.call_deferred()

var failed=[]
func check(ok,what):
	if not ok:
		failed.append(what)
		printerr("FAIL ",what)

func snap(name):
	await RenderingServer.frame_post_draw
	var out=OS.get_environment("WALL_OUT")
	if out!="":root.get_texture().get_image().save_png(out.path_join(name+".png"))

func run():
	if not "saveguard" in OS.get_user_data_dir() or "--visual-qa" not in OS.get_cmdline_user_args():
		quit(2)
		return
	seed(542)
	change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
	for i in 180:
		await process_frame
		if current_scene and not current_scene.cafe_intro.active:break
	var g=current_scene
	var m=g.model
	var art=g.illustration
	for i in 12:await process_frame
	check(g.save_writes_suppressed,"disposable preview")
	art.update_projection()
	art.pan_offset+=Vector2(620,590)-art.get_global_transform_with_canvas()*art.iso(5.5,5.5)
	art.update_projection()
	art.queue_redraw()
	var panel=g.compact_ui.music_panel
	check(g.find_child("OpenMusic",true,false)==null,"no toolbar shortcut")
	panel.show(m._next_item_id)
	check(not panel.panel.visible,"no player before purchase")
	await snap("Before")
	g._toggle_edit()
	g._set_catalog_category("Decor")
	for i in 12:await process_frame
	g.catalog_scroll.scroll_horizontal=10000
	for i in 3:await process_frame
	check("record_player" in g.catalog_products,"listed under Decor")
	await snap("Shop")
	g._cancel_edit()
	# The shop crossfade retires its old player on elapsed time, not frame count.
	var settled=Time.get_ticks_msec()+4000
	while g.audio_players.size()>1 and Time.get_ticks_msec()<settled:await process_frame
	check(g.audio_players.size()==1,"one active player after leaving the shop")
	var wallet=m.coins
	var music=g.music_state
	var generation=g.music_fade_generation
	var players=g.audio_players.duplicate()
	var id=m._next_item_id
	check(m.place("record_player",5,5) and m.coins==wallet-65,"purchase "+m.last_error)
	if not failed.is_empty():
		quit(1)
		return
	check(m.placement_cells(m.get_item(id)).size()==1,"one tile")
	g._rebuild_furniture()
	g._update_ui()
	for i in 3:await process_frame
	await snap("After")
	var old_zoom=art.zoom
	art.zoom=2.25
	art.update_projection()
	art.pan_offset+=Vector2(680,545)-art.iso(5.5,5.5)
	art.update_projection()
	art.queue_redraw()
	for i in 4:await process_frame
	await snap("Closer")
	art.zoom=old_zoom
	art.update_projection()
	art.pan_offset+=Vector2(620,590)-art.iso(5.5,5.5)
	art.update_projection()
	art.queue_redraw()
	for i in 4:await process_frame
	var pos=art.iso(5.5,5.5)-Vector2(0,20)*art.ui_scale*art.zoom
	check(g.interaction._music_target(pos-Vector2(20,34)*art.ui_scale*art.zoom)==-1,"transparent corner")
	check(g.interaction._music_target(pos)==id,"visible ink")
	g.interaction._begin_left(pos)
	g.interaction._move_left(pos+Vector2(35,0))
	g.interaction._release_left(pos+Vector2(35,0))
	check(not panel.panel.visible,"drag never opens")
	pos=art.iso(5.5,5.5)-Vector2(0,20)*art.ui_scale*art.zoom
	g.interaction._begin_left(pos)
	g.interaction._release_left(pos)
	for i in 9:await process_frame
	check(panel.panel.visible,"tap opens")
	await snap("Music")
	panel.dismiss()
	m.begin_decoration_session()
	check(m.move(id,6,5),"move "+m.last_error)
	check(m.store_item(id) and m.stored_ids("record_player").has(id),"store "+m.last_error)
	g._rebuild_furniture()
	check(g.record_label.frames.is_empty(),"storage releases the animated label")
	panel.show(id)
	check(not panel.panel.visible,"stored record_player cannot open the player")
	check(m.place_stored(id,5,5) and m.coins==wallet-65,"restore without charge "+m.last_error)
	m.finish_decoration_session()
	g._rebuild_furniture()
	check(g.record_label.installed and g.record_label.frames.size()==36,"one shared set of record frames")
	panel.show(id)
	check(panel.panel.visible,"reinstalled record_player works")
	panel.dismiss()
	var path="user://record_player.json"
	var copy=g.Model.new()
	check(m.save(path) and copy.load_save(path) and copy.get_item(id).get("kind")=="record_player","reload "+copy.last_error)
	print("Music ",[music,g.music_state,players.size(),g.audio_players.size(),generation,g.music_fade_generation])
	check(g.music_state==music and g.audio_players==players and g.music_fade_generation==generation,"transport ownership")
	for i in 30:await process_frame
	print("RECORD_PLAYER ",failed)
	var streams=[]
	for player in players.values():
		if is_instance_valid(player):streams.append(weakref(player.stream))
	current_scene.queue_free()
	await process_frame
	await process_frame
	var deadline=Time.get_ticks_msec()+1000
	while streams.any(func(ref):return ref.get_ref()!=null) and Time.get_ticks_msec()<deadline:
		await create_timer(.05).timeout
	check(streams.all(func(ref):return ref.get_ref()==null),"Audio retired after scene close")
	quit(0 if failed.is_empty() else 1)

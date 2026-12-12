extends SceneTree
## Native #528 sequence. Use a staged project with a unique saveguard-ext09-
## project name, -- --fresh-review --skip-intro --skip-tutorial [--uncapped].
## --headless with --fixed-fps 60 and user flag --smoke checks the sequence only.
const Main=preload("res://scripts/main.gd")
const N=300
func _initialize():run.call_deferred()

func run():
	var args=OS.get_cmdline_user_args()
	var smoke="--smoke" in args
	var boundary=process_frame if smoke else RenderingServer.frame_post_draw
	if (DisplayServer.get_name()=="headless")!=smoke or not OS.get_user_data_dir().get_file().begins_with("saveguard-ext09-"):
		printerr("Expected isolated saveguard-ext09- project and --smoke only for headless")
		quit(1)
		return
	for flag in ["--fresh-review","--skip-tutorial","--skip-intro"]:
		if flag not in args:
			printerr("Missing ",flag)
			quit(1)
			return
	root.size=Vector2i(1360,880)
	var game=Main.new()
	root.add_child(game)
	var model=game.model
	if not game.save_writes_suppressed or not game.fresh_start or model.dining_sets.size()!=1 or not model.place("table_set",6,5,0):
		printerr("Expected fresh cafe and real second set purchase: ",model.last_error)
		quit(1)
		return
	game.settings_controls.set_show_stats(true)
	if "--uncapped" in args:
		Engine.max_fps=0
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var deadline=Time.get_ticks_msec()+45000
	while model.customers.is_empty() and Time.get_ticks_msec()<deadline:
		await boundary
	if model.customers.is_empty() or not model.operating_open or model.dining_sets.size()!=2 or game.paused:
		printerr("Two-table service did not start")
		quit(1)
		return
	var report={"engine":Engine.get_version_info().string,"adapter":RenderingServer.get_video_adapter_name(),
		"renderer":RenderingServer.get_current_rendering_method(),"size":str(root.size),
		"cap":Engine.max_fps,"vsync":DisplayServer.window_get_vsync_mode(),"phases":[]}
	var camera=[game.illustration.pan_offset,game.illustration.zoom]
	for phase in ["service","paused","resumed"]:
		if phase!="service":game.pause_button.pressed.emit()
		for frame in 10:await boundary
		var samples=PackedInt64Array()
		samples.resize(N)
		var focused=0
		var clock=game.animation_time
		var guests_start=model.customers.size()
		var memory=OS.get_static_memory_usage()
		var last=Time.get_ticks_usec()
		for frame in N:
			await boundary
			var now=Time.get_ticks_usec()
			samples[frame]=now-last
			last=now
			if root.has_focus():focused+=1
		var ordered=samples.duplicate()
		ordered.sort()
		var elapsed=game.animation_time-clock
		if game.paused!=(phase=="paused") or is_zero_approx(elapsed)!=game.paused or camera!=[game.illustration.pan_offset,game.illustration.zoom] or model.dining_sets.size()!=2:
			printerr("Invalid pause, service or camera state: ",phase)
			quit(1)
			return
		report.phases.append({"phase":phase,"focused":focused,"clock_delta":elapsed,
			"guests_start":guests_start,"guests_end":model.customers.size(),"static_bytes":memory,
			"median_us":(ordered[149]+ordered[150])/2.0,"p95_us":ordered[284],"p99_us":ordered[296],
			"post_draw_intervals_us":Array(samples)})
	if smoke:
		print("TWO_TABLE_SEQUENCE_OK")
	else:
		print("TWO_TABLE_RESULT ",JSON.stringify(report))
	quit()

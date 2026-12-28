extends SceneTree
## Integration probes. Run with --path game --script res://kit/thunder/verify_scene.gd
## in a rendering build. Four argument sets after -- respectively:
## --month=7 --weather-seed=290
## --weather=storm --wheat --reduced-flashes --thunder-volume=0
## --weather=clear
## --survey
## The storm driver is sought directly for the wet and dry samples.
func _initialize():
	call_deferred("simulate")
func simulate():
	var args=OS.get_cmdline_user_args()
	if args.is_empty():
		push_error("Pass a weather test argument set. See verify_scene.gd.")
		quit(1)
		return
	var scene="res://town/coast.tscn" if not args.has("--wheat") else "res://wheat/village.tscn"
	var host=load(scene).instantiate()
	root.add_child(host)
	current_scene=host
	for i in 4:await process_frame
	var calendar=host.sky.weather_calendar
	if args.has("--weather=clear") or args.has("--survey"):
		assert(calendar==null)
		print("Weather excluded as requested.")
	else:
		assert(calendar!=null)
		print("Calendar ",calendar.region," mode ",calendar.mode)
		if calendar.mode=="auto":
			assert(calendar.storm==null)
			for i in 366:
				if calendar.start_hour>=0:break
				host.sky.hour=23.9
				host.sky.rate=.25
				host.sky.advance(1.)
			print("Forecast for day ",calendar.calendar_day," at ",calendar.start_hour)
			assert(calendar.start_hour>=0)
			host.sky.hour=calendar.start_hour-.01
			host.sky.rate=.25
			host.sky.advance(.1)
		assert(calendar.storm._raining)
		calendar.storm.manual=true
		calendar.storm.elapsed=250.
		for i in 8:await process_frame
		assert(host.sky.rain>.75)
		calendar.storm.elapsed=900.
		for i in 4:await process_frame
		assert(!calendar.storm._raining)
		print("Triggered, heavy rain, dried, stopped.")
	quit()

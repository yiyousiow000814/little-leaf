extends SceneTree
## Integration probes. Run with --path game --script res://kit/thunder/verify_scene.gd
## in a rendering build. Five argument sets after -- respectively:
## --month=7 --weather-seed=290
## --weather=storm --wheat --reduced-flashes --thunder-volume=0
## --weather=storm --star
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
	if args.has("--star"):scene="res://town/star.tscn"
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
		var storm=calendar.storm
		storm.manual=true
		calendar.controls._build()
		assert(not calendar.controls.window.visible)
		var reduced=storm.reduced_flashes
		storm.reduced_flashes=false
		storm.seek(130.06)
		assert(storm._light.visible)
		assert(is_equal_approx(host.sky.sky_mat.get_shader_parameter("bolt"),1.))
		storm.reduced_flashes=true
		storm.seek(131.)
		assert(not storm._light.visible)
		assert(is_equal_approx(host.sky.sky_mat.get_shader_parameter("flash"),.4))
		assert(host.sky.sky_mat.get_shader_parameter("bolt")==0.)
		storm.reduced_flashes=reduced
		var events=[]
		storm.thunder_due.connect(func(near,metres,duration,db,cutoff):events.append([near,metres,duration,db,cutoff]))
		var strikes=storm.forecast.strikes
		storm.indoors=true
		storm.thunder_volume=1.
		storm.seek(strikes[0].sound-.001)
		assert(events.is_empty())
		storm.seek(strikes[0].sound)
		assert(events.size()==1 and events[0][4]==500.)
		assert(events[0][3]==(-14. if strikes[0].near else -22.))
		storm.indoors=false
		storm.thunder_volume=0.
		storm.seek(strikes[1].sound+1.)
		assert(events.size()==1)
		storm.elapsed=250.
		for i in 8:await process_frame
		assert(host.sky.rain>.75)
		assert(host.sky.drops._field.visible)
		assert(absf(host.sky.drops._field.global_position.y-host.cam.position.y+host.clearance())<.01)
		assert(host.get_meta("screen_storm_mix")==1.)
		if args.has("--star"):
			assert(host.signs.size()==5)
			assert(host.signs[0].emission_energy_multiplier>0.)
			for index in range(1,5):assert(host.signs[index].emission_energy_multiplier==0.)
			assert(not storm._roads.is_empty())
			print("Star storm, only the junction screen remains on.")
		storm.seek(460.)
		assert(host.get_meta("screen_storm_mix")==0.)
		assert(host.sky.drops.storm_drips>0. and not host.sky.drops._field.visible)
		storm.seek(540.)
		assert(host.sky.drops.storm_drips==0.)
		storm.elapsed=900.
		for i in 4:await process_frame
		assert(!calendar.storm._raining)
		assert(storm._windows.is_empty() and storm.rigging.cloth.is_empty() and storm._roads.is_empty())
		if args.has("--star"):
			for screen in host.signs:assert(screen.emission_energy_multiplier>0.)
		assert(storm.start(host,calendar.region,741))
		storm.seek(130.06)
		storm.stop()
		assert(not storm._light.visible and host.sky.sky_mat.get_shader_parameter("flash")==0.)
		assert(host.sky.drops.storm_drift==Vector2.ZERO)
		print("Weather switches, thunder delay, roof drips, altitude, drying and replay OK.")
	quit()

extends SceneTree
## godot --headless --path game --script res://terrain/weather/verify.gd
const SkyCalendar=preload("res://terrain/weather/calendar.gd")

func _initialize():
	var calendar=SkyCalendar.new()
	var places={"regions":{}}
	for region in calendar.CENTRES:
		places.regions[region]=Rect2(calendar.CENTRES[region]-Vector2.ONE*50.,Vector2.ONE*100.)
	places.regions.snow=Rect2(11000,3100,500,300)
	assert(calendar.install(places,["--month=7","--weather-seed=290"]))
	assert(calendar.starts.size()==16)
	for region in calendar.CENTRES:
		assert(calendar.locate(calendar.CENTRES[region])==region)
	assert(calendar.locate(Vector2(11352,3249))=="")
	assert(calendar.locate(Vector2.ZERO)=="")
	var due=calendar.starts["海边小镇"]
	assert(due>=13. and due<17.)
	calendar.cross(due-.1,due,0)
	assert(not calendar.active_since.has("海边小镇"))
	calendar.cross(due,due+.1,100)
	calendar.cross(due+.1,24.,200)
	assert(calendar.active_since["海边小镇"][0]==100)
	assert(not SkyCalendar.new().install(places,["--weather=clear"]))
	print("Connected weather OK: 16 regional clocks, boundaries, exclusions and day schedule.")
	quit()

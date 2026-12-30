extends "res://kit/thunder/calendar.gd"
## The atlas shares one camera, so keep each region's roll even when its
## geometry is unloaded. Never advance rainfall on the accelerated sun clock.
const EXCLUDED = ["sylvan","kasa","oasis","cloud","snow","onsen"]
var areas={}
var starts={}
var active_since={}
var previous=""
var resetting=false

func install(places,args):
	if not configure({"place":"麦丘村"},args,false):return false
	for slug in places.regions:
		var bounds:Rect2=places.regions[slug]
		var area=""
		if slug not in EXCLUDED:
			area=resolve({"place":slug,"origin":[bounds.position.x,bounds.position.y],
				"size":[bounds.size.x,bounds.size.y]})
		areas[slug]=[bounds,area]
	starts["麦丘村"]=start_hour
	roll_regions()
	return true

func roll_regions():
	for area in CENTRES:
		if not starts.has(area):
			starts[area]=forecast.midnight(area,calendar_day,season(calendar_month),"",world_seed)

func locate(point:Vector2)->String:
	var best=INF
	var chosen=""
	for key in areas:
		var bounds:Rect2=areas[key][0]
		if not bounds.has_point(point):continue
		var d=bounds.get_center().distance_squared_to(point)
		if d<best:
			best=d
			chosen=areas[key][1]
	return chosen

func cross(first,last,now):
	for area in starts:
		var h=starts[area]
		if h>=first and h<last:
			active_since[area]=[now,hash([world_seed,area,calendar_day])]

func advance(world,hour:float,increment:float):
	if resetting:return
	if not is_instance_valid(controls):
		controls=preload("res://kit/thunder/options.gd").new()
		controls.setup(self)
		world.sky.add_child(controls)
	var p=world.cam.global_position
	var here=locate(Vector2(p.x,p.z))
	var now=Time.get_ticks_msec()
	if mode=="auto" and increment>0.:
		var end=hour+increment
		while end>=24.:
			cross(hour,24.,now)
			hour=0.
			end-=24.
			calendar_day+=1
			starts.clear()
			roll_regions()
		cross(hour,end,now)
	if here!=previous:
		if is_instance_valid(storm) and storm._raining:
			resetting=true
			storm.stop()
			resetting=false
		previous=here
	if here.is_empty():return
	if mode=="storm" and not active_since.has(here):
		active_since[here]=[now,world_seed]
	if not active_since.has(here):return
	var record=active_since[here]
	if now-record[0]>=900000:return
	if is_instance_valid(storm) and storm._raining:return
	if not is_instance_valid(storm):
		storm=preload("res://terrain/weather/front.gd").new()
		world.sky.add_child(storm)
	storm.reduced_flashes=reduced
	storm.thunder_volume=volume
	if storm.start(world,here,record[1]):
		storm.start_ms=record[0]
		# Do not replay thunder from events before the player arrived.
		storm._clock=(now-record[0])*.001

extends RefCounted
## District calendar for the normal village and town rigs. Forecast time
## uses game hours. Storm animation uses the existing real-time controller.
const Forecast = preload("res://kit/thunder/forecast.gd")
const Storm = preload("res://kit/thunder/storm.gd")

# Midpoints of the #740 district bounds in map metres. Use only regions
# whose seasonal probabilities have been specified. A named city such as
# 星川 always uses its own schedule, even before its scene is published.
const CENTRES = {
	"鹿鸣原":Vector2(26499,9306), "热带岛屿":Vector2(6849,14973),
	"森林小镇":Vector2(3411,7773), "樱花小镇":Vector2(21303,12822),
	"海边小镇":Vector2(6450,11220), "白鹤城":Vector2(25788,11940),
	"灯河港":Vector2(23907,13197), "红岩村":Vector2(15126,6912),
	"小叶镇":Vector2(8757,7131), "枫林城":Vector2(24960,6819),
	"旧城区":Vector2(10353,10317), "千层湾":Vector2(23070,14616),
	"长桥镇":Vector2(21225,7650), "麦丘村":Vector2(7386,8598),
	"贝壳岛":Vector2(5825,16010), "星川":Vector2(25623,10425),
}
var forecast=Forecast.new()
var region: String
var calendar_day := 0
var calendar_month := 4
var world_seed := 741
var start_hour := -1.
var mode := "auto"
var reduced := false
var volume := 1.
var storm
var fired := false
var controls


static func season(month:int) -> String:
	if month in [12,1,2]:return "冬"
	if month<=5:return "春"
	return "夏" if month<=8 else "秋"


func resolve(info:Dictionary) -> String:
	var place:String=info.get("place","")
	if not forecast.supported(place) or place.is_empty():return ""
	if place=="麦丘":return "麦丘村"
	if forecast.spec["夏天每天打雷的机会"].has(place):return place
	if not info.has("origin") or not info.has("size"):return ""
	var xy=Vector2(info.origin[0],info.origin[1])+Vector2(info.size[0],info.size[1])*.5
	var best=INF
	var closest=""
	for area in CENTRES:
		var distance=xy.distance_squared_to(CENTRES[area])
		if distance<best:
			best=distance
			closest=area
	return closest


func configure(info:Dictionary, args:PackedStringArray, preview:bool) -> bool:
	region=resolve(info)
	if region.is_empty():return false
	var explicit=false
	for option in args:
		var value=option.get_slice("=",1)
		match option.get_slice("=",0):
			"--weather":
				if value not in ["auto","clear","storm"]:return false
				mode=value
				explicit=true
			"--weather-day":calendar_day=maxi(0,int(value))
			"--weather-seed":world_seed=int(value)
			"--month":calendar_month=clampi(int(value),1,12)
			"--dim","--reduced-flashes":reduced=true
			"--thunder-volume":volume=clampf(float(value),0.,1.)
	if mode=="clear" or (preview and not explicit):return false
	_roll()
	return true


func _roll():
	fired=false
	start_hour=forecast.midnight(region,calendar_day,season(calendar_month),"",world_seed)


func due(hour:float, increment:float) -> bool:
	# Changing a review camera, jumping to night or freezing the clock
	# should never count as a calendar rollover.
	if mode=="storm":
		if fired:return false
		fired=true
		return true
	if mode!="auto" or increment<=0.:return false
	var end=hour+increment
	while end>=24.:
		end-=24.
		hour=0.
		calendar_day+=1
		_roll()
	if fired or start_hour<0. or hour>start_hour or end<start_hour:return false
	fired=true
	return true


func advance(world,hour:float,increment:float):
	if not is_instance_valid(controls):
		controls=preload("res://kit/thunder/options.gd").new()
		controls.setup(self)
		world.sky.add_child(controls)
	if not due(hour,increment):return
	if not is_instance_valid(storm):
		storm=Storm.new()
		world.sky.add_child(storm)
	storm.reduced_flashes=reduced
	storm.thunder_volume=volume
	var sequence=world_seed if mode=="storm" else hash([world_seed,region,calendar_day])
	storm.start(world,region,sequence)

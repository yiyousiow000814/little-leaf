extends RefCounted
## The clocks deliberately differ: a forecast is rolled once per *game*
## day, but the selected front plays for 540 wall-clock seconds.
var spec:Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://kit/thunder/schedule.json"))
var strikes:Array = []
var last_day := {}


func supported(place:String) -> bool:
	return not (place in spec["不打雷"] or place in spec["先不要做_等设计"])


func midnight(place:String, calendar_day:int, season:String, nearest_area:String="", world_seed:int=0) -> float:
	if not supported(place) or calendar_day <= last_day.get(place,-1):
		return -1.
	last_day[place]=calendar_day
	var chances=spec["夏天每天打雷的机会"]
	var region=place if chances.has(place) else nearest_area
	var chance:float=chances.get(region,0.)*{"夏":1.,"春":.5,"秋":.5}.get(season,0.)
	var rng=RandomNumberGenerator.new()
	rng.seed=hash([world_seed,calendar_day,region])
	if chance<=0. or rng.randf()>=chance:return -1.
	var hours=spec["开始的钟点"]["星川" if region=="星川" else "其他地方"]
	return rng.randf_range(hours[0],hours[1])


func plan(storm_seed:int) -> Array:
	var rng=RandomNumberGenerator.new()
	rng.seed=storm_seed
	strikes=[]
	var spec_l=spec["闪电"]
	var time:float=spec_l["第一道秒"]
	var ranges=spec_l["远近米"]
	var near_count=0
	while time<=spec_l["最后一道不晚于秒"] and strikes.size()<spec_l["最多次数"]:
		var near=near_count<ranges["近的最多次数"] and rng.randf()>ranges["远的占"]
		if near:near_count+=1
		var span=ranges["近" if near else "远"]
		var distance=rng.randf_range(span[0],span[1])
		strikes.append({"start":time,"near":near,"metres":distance,"sound":time+distance/340.,
			"seed":rng.randi(),"bearing":rng.randf_range(-.42,.42),"duration":3. if near else rng.randf_range(4.,7.)})
		var gap=spec_l["间隔秒"]
		time+=maxf(spec_l["最短间隔秒"],rng.randf_range(gap[0],gap[1]))
	return strikes


func at(t:float,daylight:float) -> Dictionary:
	var rows=spec["时间表"]
	var i=1
	while i<rows.size()-1 and t>rows[i]["秒"]:i+=1
	var a=rows[i-1]
	var b=rows[i]
	var f=smoothstep(a["秒"],b["秒"],t)
	var values={}
	for k in ["雨","雨斜","湿","水洼","风","太阳亮度","该开的灯"]:
		values[k]=lerpf(a[k],b[k],f)
	var dry=1.-smoothstep(540.,900.,t)
	values["湿"]*=dry
	values["水洼"]*=dry
	values["天气"]=smoothstep(0.,60.,t)*(1.-smoothstep(450.,540.,t))
	values["灯"]=smoothstep(120.,180.,t)*(1.-smoothstep(340.,450.,t))
	values["阴影亮度"]=lerpf(a["阴影亮度"] if a["阴影亮度"]!=null else 1.,
		b["阴影亮度"] if b["阴影亮度"]!=null else 1.,f)
	for key in ["阴影颜色","雾色","晚上雾色","白天天空","晚上天空","云"]:
		var lo=a[key] if a[key]!=null else b[key]
		var hi=b[key] if b[key]!=null else lo
		if lo==null:continue
		if lo is Array:
			values[key]=PackedColorArray()
			for k in lo.size():values[key].append(Color(lo[k]).lerp(Color(hi[k]),f))
		else:values[key]=Color(lo).lerp(Color(hi),f)
	var blend=values["天气"]
	var night=1.-smoothstep(390.,450.,t)
	values["天气"]=blend*lerpf(night,1.,daylight)
	return values


func flash(t:float,reduced:bool=false) -> Dictionary:
	for strike in strikes:
		var u=t-strike.start
		var rise=1. if reduced else float(spec["闪电"]["亮起秒"])
		var fall=1.5 if reduced else float(spec["闪电"]["熄灭秒"])
		if u>=0. and u<rise+fall:
			return {"strike":strike,"power":smoothstep(0.,rise,u)*(1.-smoothstep(rise,rise+fall,u))*(.4 if reduced else 1.)}
	return {}


static func brightness(kind:String,id:int,index:int) -> float:
	match kind:
		"home":return .9 if id%6==0 and index<2 else 0.
		"shop":return .8 if id%3==0 else (.25 if index==0 else 0.)
		"sign":return .7 if id%3==0 and index==0 else 0.
		"screen":return .7 if index==0 else 0.
		"street":return .5
		"clock":return .45
		"headlight":return 1.
	return 0.

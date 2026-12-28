extends SceneTree
## godot --headless --path game --script res://kit/thunder/verify_calendar.gd
const Calendar=preload("res://kit/thunder/calendar.gd")

func _initialize():
	var calendar=Calendar.new()
	for place in ["沙漠绿洲","云端城市","雪山村庄","雾泉乡","精灵森林","雪笠村","忘归谷"]:
		assert(not calendar.configure({"place":place,"origin":[0,0],"size":[10,10]},["--weather=storm"],false))
	assert(not calendar.configure({"place":"海边小镇"},[],true))
	assert(not calendar.configure({"place":"海边小镇"},["--weather=clear"],false))
	assert(calendar.resolve({"place":"麦丘"})=="麦丘村")
	assert(calendar.resolve({"place":"小村","origin":[7000,8200],"size":[10,10]})=="麦丘村")
	var forced=Calendar.new()
	assert(forced.configure({"place":"海边小镇"},["--weather=storm","--weather-seed=941","--dim","--thunder-volume=.42"],false))
	assert(forced.due(12.,0.) and not forced.due(13.,0.))
	assert(forced.reduced and forced.world_seed==941 and absf(forced.volume-.42)<.001)
	var months=[1,4,7,10]
	var matches=[]
	for month in months:
		var a=Calendar.new()
		var b=Calendar.new()
		var args=["--month="+str(month),"--weather-seed=370","--weather-day=21"]
		assert(a.configure({"place":"麦丘"},args,false))
		assert(b.configure({"place":"小村","origin":[7050,8286],"size":[672,624]},args,false))
		var days=0
		for i in 366:
			assert(a.start_hour==b.start_hour and a.calendar_day==21+i)
			assert(not a.due(13.,0.))
			if a.start_hour>=0:
				days+=1
				assert(a.start_hour>=13. and a.start_hour<=17.)
				assert(a.due(a.start_hour-.01,.02))
				assert(not a.due(a.start_hour-.01,.02))
			else:assert(not a.due(0.,23.99))
			assert(not a.due(23.5,1.))
			assert(not b.due(23.5,1.))
		matches.append(days)
	assert(matches[0]==0 and matches[1]==matches[3] and matches[2]>matches[1])
	print("Calendar checks OK. Days over 366, winter/spring/summer/autumn ",matches)
	quit()

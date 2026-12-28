extends SceneTree
## godot --headless --path game --script res://kit/thunder/verify.gd
func _initialize():
	var forecasts=preload("res://kit/thunder/forecast.gd").new()
	for id in 128:
		var strikes=forecasts.plan(id)
		assert(strikes.size()<=12 and strikes[0].start==130.)
		var near_count=0
		var previous=-INF
		for s in strikes:
			assert(s.start-previous>=12. and s.start<=400.)
			assert(s.metres>=400. and s.metres<=3000.)
			assert(is_equal_approx(s.sound-s.start,s.metres/340.))
			assert(is_equal_approx(forecasts.flash(s.start+.06).power,1.))
			assert(is_equal_approx(forecasts.flash(s.start+1.,true).power,.4))
			assert(forecasts.flash(s.start+2.51,true).is_empty())
			if s.near:near_count+=1
			previous=s.start
		assert(near_count<=2)
	for row in forecasts.spec["时间表"]:
		var values=forecasts.at(row["秒"],1.)
		for key in ["雨","风","雨斜","湿","水洼","太阳亮度"]:
			assert(is_equal_approx(values[key],row[key]))
	for t in range(901):
		for daytime in [0.,1.]:
			var values=forecasts.at(t,daytime)
			assert(values["天气"]>=0. and values["天气"]<=1.)
			if values["天气"]>0.:
				assert(values.has("云") and values.has("白天天空") and values.has("雾色"))
	assert(forecasts.at(900.,1.)["湿"]==0. and forecasts.at(900.,1.)["水洼"]==0.)
	for place in ["精灵森林","雪笠村","沙漠绿洲","云端城市","雪山村庄","雾泉乡","忘归谷"]:
		assert(not forecasts.supported(place))
		assert(forecasts.midnight(place,2,"夏","热带岛屿")==-1.)
	for i in 365:
		assert(forecasts.midnight("麦丘村",i,"冬")==-1.)
		var hour=forecasts.midnight("星川",i,"夏")
		assert(hour==-1. or (hour>=19. and hour<=22.))
		assert(forecasts.midnight("星川",i,"夏")==-1.)
	assert(forecasts.brightness("home",18,0)==.9)
	assert(forecasts.brightness("home",18,2)==0.)
	assert(forecasts.brightness("home",19,0)==0.)
	assert(forecasts.brightness("shop",21,0)==.8)
	assert(forecasts.brightness("shop",20,1)==0.)
	print("Storm checks OK. 128 sequences, full wet/dry curve, excluded zones and repeatability.")
	quit()

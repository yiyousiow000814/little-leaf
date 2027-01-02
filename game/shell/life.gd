extends "res://shell/traffic_test.gd"
# This is an independent island traffic scene. The tour only selects initial
# conditions, weather and vantage point. Decisions are evaluated at 30 Hz.
var traffic=preload("res://shell/road_users.gd").new()
var climate=preload("res://shell/island_climate.gd").new()
var tour=[
	["bend",9,7.1,9.2,0.],
	["crosswalk",7,9.2,10.,0.],
	["tiles",5,10.,11.,0.],
	["bay0",21,11.,11.5,0.],
	["back0",17,11.5,12.,0.],
	["bay1",21,12.,12.5,0.],
	["back1",17,12.5,13.,0.],
	["bay2",21,13.,13.5,0.],
	["back2",18,13.5,14.,0.],
	["north",9,14.,14.5,0.],
	["bay3",20,14.5,15.,0.],
	["back3",14,15.,15.5,0.],
	["bay4",20,15.5,16.,0.],
	["back4",14,16.,16.5,0.],
	["bay5",21,16.5,17.,0.],
	["back5",19,17.,17.2,0.],
	["harbour",8,17.2,17.3,1.],
	["wettiles",5,17.3,17.4,1.],
	["gutter",7,17.4,17.55,1.],
	["clearing",10,17.55,18.3,0.]]
var weather_tour=[
	["sunrise",6,5.62,7.1,0.],
	["bend",10,7.1,9.2,0.],
	["east",12,9.2,10.5,0.],
	["crosswalk",8,10.5,12.,0.],
	["bay0",21,12.,13.,0.],
	["bay1",20,13.,13.6,0.],
	["bay2",20,13.6,14.,0.],
	["north",9,14.,14.5,0.],
	["bay3",22,14.5,15.5,0.],
	["west",12,15.5,16.2,0.],
	["bay4",22,16.2,17.,0.],
	["sunset",7,17.,18.46,0.],
	["grocer",12,18.46,20.,0.],
	["harbour",9,20.,23.,1.],
	["bay5",21,23.,29.51,1.],
	["gutter",7,29.51,30.39,1.],
	["clearing",14,30.39,31.78,0.]]
var center:Vector3
var offset:Vector3
var subject=""
var shots=0
var fixtures={"grate":[],"tactile":[]}
var fixture=[]
var audit=[]
var override_rain=-1.
var next_shot=false
var empty_road=false
var parking_review=false

func capture(scout):
	await run_island(true,scout)

func drive_live():
	await run_island(false,false)

func _unhandled_key_input(event):
	if event.pressed and not event.echo:
		if event.keycode==KEY_R:override_rain=1. if climate.rain<.5 else 0.
		if event.keycode==KEY_T:override_rain=-1.
		if event.keycode==KEY_SPACE:next_shot=true

func elevation(pos):
	return site.get_pixel(roundi(pos.x-survey.origin[0]),roundi(pos.y-survey.origin[1])).r

func view_from(point,delta):
	center=Vector3(point.x,elevation(point)+.6,point.y)
	offset=delta

func begin(name):
	traffic.reset()
	subject=""
	cam.near=.085
	cam.fov=50.
	match name:
		"sunrise","sunset":
			var east=name=="sunrise"
			center=Vector3(5987,9,15864) if east else Vector3(5708,9,15906)
			offset=Vector3(-17.,2.,-7.5) if east else Vector3(17.,2.,-7.5)
		"bend":
			var pt=Vector2(5711,15903)
			traffic.approach_road("Honey","9",pt,17.,4.)
			traffic.approach_road("Cherry","-9",pt,16.,3.93)
			view_from(pt,Vector3(5.,16.,9.))
			subject="Honey"
		"east","north","grocer","west":
			traffic.turn("Basil",name,15.)
			var pt=traffic.junction.center
			traffic.approach_road("Cherry","9",pt,26. if name=="north" else 19.,4.3)
			traffic.approach_road("Honey","-9",pt,13.,3.9)
			view_from(pt,Vector3(3.,21.,6.))
			subject="Basil"
		"crosswalk","harbour","clearing":
			var bars=JSON.parse_string(FileAccess.get_file_as_string("res://shell/crossings.json"))
			var pt=traffic.xy(bars[4 if name=="harbour" else 6])
			traffic.approach_road("Comet","9",pt,17. if name!="clearing" else 26.,4.3)
			traffic.approach_road("Honey","-9",pt,14.,3.8)
			view_from(pt,Vector3(1.,10.,11.) if name=="crosswalk" else Vector3(-5.,7.,11.))
		"gutter","tiles","wettiles","inspect":
			var item=fixture if name=="inspect" else fixtures["grate"][2] if name=="gutter" else fixtures["tactile"][0 if name=="wettiles" else 12]
			center=Vector3(item[1],item[3],item[2])
			offset=Vector3(.79,1.13,1.27) if name=="gutter" else Vector3(1.,3.9,2.3)
		_:
			var i=int(name.right(1))
			var alternate=name.begins_with("back")
			var link=traffic.routes.bays[i].link
			var other=str(-int(link))
			traffic.park(i,other if alternate else link,alternate)
			var b=traffic.parking.bay
			subject=b.key
			var pt=traffic.xy(b.space)
			var direct=(traffic.parking.center-pt).normalized()
			var side=direct.orthogonal()
			var v=direct*9.8+side*[-2.,3.,-3.,4.,-4.,-3.][i]
			if alternate:v=direct*10.+side*(5. if i%2==0 else -5.)
			if parking_review and alternate and i in [1,3]:
				# Keep the camera over the lane, clear of the opposite eaves.
				v=direct*5.2-side*3.
			view_from(pt.lerp(traffic.parking.center,.67),Vector3(v.x,8.6 if alternate else 12.,v.y))
			if not empty_road:
				if alternate:
					traffic.approach_road("Honey",link,traffic.parking.center,10.+i*.57,3.55)
					traffic.approach_road("Basil" if i==0 else "Cherry",other,traffic.parking.center,14.-i*.3,3.35)
				else:
					traffic.approach_road("Honey",link,traffic.parking.center,[29.,32.,27.,25.7,24.8,30.][i],3.55)

func lens(name,u):
	var focus=center
	var eye=center+offset
	if subject!="":
		var target=garage[subject].car.position+Vector3.UP*.58
		var mix=.54 if (name.begins_with("bay") or name.begins_with("back")) else .57
		focus=center.lerp(target,mix)
		eye=focus+offset*(1.-.11*sin(PI*u) if (name.begins_with("bay") or name.begins_with("back")) else 1.)
	elif name in ["sunrise","sunset"]:
		eye+=Vector3(0,4.,-2.)*(1.-u)
	elif name=="gutter":
		eye+=Vector3(.54,1.21,1.67)*(1.-u)
	elif name=="clearing":
		eye+=Vector3(-3.,10.,4.)*u
	else:
		eye-=offset*.36*sin(PI*u)
	if parking_review and subject!="":
		# Ease in on the tyres and dropped kerb during the manoeuvre.
		var approach=smoothstep(.04,.38,u)*(1.-smoothstep(.66,.96,u))
		var car=garage[subject].car
		focus=focus.lerp(car.position+Vector3.UP*.47,.48+.34*approach)
		eye=focus+offset*Vector3(1.-.36*approach,1.-.68*approach,1.-.36*approach)
	cam.position=eye
	cam.look_at(focus)

func run_island(record,scout):
	add_tyre_ground()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var fleet=JSON.parse_string(FileAccess.get_file_as_string("res://traffic/fleet.json"))
	for k in fleet:equip(k,fleet[k])
	traffic.setup(self)
	climate.setup(self)
	for item in survey.positions:
		if fixtures.has(item[0]):fixtures[item[0]].append(item)
	empty_road=OS.get_cmdline_user_args().has("--solo")
	if OS.get_cmdline_user_args().has("--weather"):tour=weather_tour
	parking_review=OS.get_cmdline_user_args().has("--parking")
	if parking_review:
		tour=tour.filter(func(shot):return shot[0].begins_with("bay") or shot[0].begins_with("back"))
	if empty_road:
		tour=[]
		for j in 6:
			tour.append(["bay"+str(j),18,8.,10.,0.])
			var b=traffic.routes.bays[j]
			tour.append(["back"+str(j),ceili((b.leave-b.stop+b.opposite.size())/30.)+1,8.,10.,0.])
	elif scout and not parking_review:
		for kind in fixtures:
			for item in fixtures[kind]:tour.append(["inspect",1,11.,11.,0.,item])
	var folder=OS.get_environment("CAFE_OUT")+"/"
	while is_inside_tree():
		for shot in tour:
			var label=shot[0]
			if label=="inspect":fixture=shot[5]
			begin(label)
			var log_row={name=label,trace={},states={}}
			for k in traffic.active:
				log_row.trace[k]=garage[k].trace
				log_row.states[k]=garage[k].states
			var frames=int(shot[1])*30
			for i in frames:
				if not record:
					await get_tree().physics_frame
					await get_tree().physics_frame
					if next_shot:
						next_shot=false
						break
				var phase=float(i)/(frames-1)
				climate.advance(1./30.,override_rain if override_rain>=0. else shot[4])
				traffic.tick(climate.elapsed,climate.lamps)
				if empty_road and scout:continue
				if not scout or i%30==0 or i==frames-1:
					lens(label,phase)
					if i==0:update_lod(true)
					climate.draw(self,lerpf(shot[2],shot[3],phase))
					if record:
						if not i:await RenderingServer.frame_post_draw
						await RenderingServer.frame_post_draw
						var jpg=get_viewport().get_texture().get_image()
						if jpg.save_jpg(folder+("s%05d.jpg" if scout else "f%05d.jpg")%shots,.954)!=OK:
							get_tree().quit(1)
							return
						shots+=1
			log_row.delay=traffic.parking.get("delay",0)
			if record:
				audit.append(log_row)
				print(label," ",shots," frames / delay ",log_row.delay," missed ",misses)
		if record:
			var f=FileAccess.open(folder+("solo.json" if empty_road else ("scout.json" if scout else "film.json")),FileAccess.WRITE)
			f.store_string(JSON.stringify({misses=misses,scenes=audit},"",true,true))
			f.close()
			get_tree().quit()
			return

extends SceneTree
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Street=preload("res://scripts/world/street_pedestrians.gd")
const Visibility=preload("res://scripts/rendering/cafe_render_visibility.gd")
class Recorder extends RefCounted:
	var origin=Vector2(800,345)
	var ui_scale=1.0
	var zoom=1.0
	var detail=1.0
	var viewport=Rect2(0,0,1654,951)
	var culling=false
	var commands=[]
	func iso(x,z,h=0.0):return origin+Vector2((x-z)*39,(x+z)*19.5)*ui_scale*zoom-Vector2(0,h*ui_scale*zoom*detail)
	func get_viewport_rect():return viewport
	func render_bounds_visible(bounds):return not culling or Visibility.visible(bounds,viewport,6)
	func record(kind,bounds,data,color):commands.append({"bounds":bounds,"key":str([kind,data,color]),"color":color})
	func col(value):return value
	func draw_polygon(points,colors,uvs,texture):
		record("surface",Visibility.points_bounds(points),[points,uvs],texture)
	func poly(points,color):record("poly",Visibility.points_bounds(points),points,color)
	func rounded_poly(points,r,color):record("rounded",Visibility.points_bounds(points),[points,r],color)
	func ellipse(p,size,color):record("ellipse",Rect2(p-size,size*2),[p,size],color)
	func line(a,b,color,width=1.0):record("line",Rect2(a,Vector2.ZERO).expand(b).grow(width*.5),[a,b,width],color)
	func draw_rect(rect,color,filled=true,width=-1.0,antialiased=false):
		record("rect",rect,[rect,filled,width,antialiased],color)
class ParkingModel extends RefCounted:
	var parking_owned=false
	var parking_visits:Array=[]
	var people:Array=[]
	func visual_customers()->Array:return people
class HistoricalModel extends RefCounted:
	func visual_customers()->Array:return []
class TestGame extends Node:
	var model
	var wall_detail=false
class StreetArt extends "res://scripts/rendering/illustrated_cafe.gd":
	var recorded=[]
	var characters=[]
	func _ready():set_process(false)
	func _draw():pass
	func _draw_depth_tree(entry:Dictionary):recorded.append(entry.tree_id)
	func art_transform(_offset:Vector2,_rotation:float=0.0,_scale:Vector2=Vector2.ONE):pass
	func art_draw_polygon(_points:PackedVector2Array,_colors:PackedColorArray,_uvs:PackedVector2Array=PackedVector2Array(),texture:Texture2D=null):
		if texture!=null and texture.resource_path in Neighborhood.Cars.FLEET.values():recorded.append("car")
	func ellipse(_point:Vector2,_size:Vector2,_color):pass
	class WalkRecorder:
		func walker(art,row,_position,_heading):
			art.characters.append(row.index)
			art.recorded.append("guest_%s"%row.index)
	func _init():cast_3d=WalkRecorder.new()
var checks=0
var failures=[]
func check(ok:bool,label:String):
	checks+=1
	if not ok and failures.size()<30:failures.append(label);printerr("FAIL ",label)
func visible_keys(commands,viewport)->Array:
	var result=[]
	for command in commands:
		if Visibility.visible(command.bounds,viewport,2):result.append(command.key)
	return result
func _initialize():run.call_deferred()
const Clearance=preload("res://tests/world/car_clearance.gd")
func driveway_clearance():
	const Traffic=preload("res://scripts/world/ambient_road_traffic.gd")
	const Parking=Neighborhood.Parking
	# Sweep the ambient phase, including a car already crossing the exit.
	for scenario in 3:
		var leaving=scenario>0
		for phase in 96:
			var traffic=Traffic.new()
			var bay=phase%4
			var route=Parking.car_route(bay,leaving,scenario==2)
			var visit={"id":7,"bay":bay,"phase":"car_departing" if leaving else "car_arriving",
				"car_route":route,"car_index":0,"car_heading":Vector2.UP if leaving else Vector2.DOWN,
				"car_position":Parking.bay_point(bay) if leaving else Parking.CAR_START}
			for car in traffic.cars:
				car.position.y=-84.+fposmod(car.position.y+84.+phase*.5,168.)
			var closest=INF
			var heading=visit.car_heading
			var turn=0.
			var reverse=0.
			var displayed=heading
			var worst_yaw=0.
			var peak=0.
			var cruise=0.
			var crawl=0.
			var previous=visit.car_position
			var slip=0.
			var shift=0.
			var backed=false
			var side_clear=true
			var step=1./60. if phase%2==0 else 1./30.
			var seconds=0.
			var priority=true
			var travel=Neighborhood._wheel_travel(visit)
			var rolling=true
			while visit.car_index<route.size() and seconds<90.:
				seconds+=step
				Parking._drive(visit,step,traffic.exit_wait)
				var old=traffic.cars[2].position.y
				var back=traffic.cars[1].position.y
				traffic.advance(step,Vector2(800,345),Vector2(39,19.5),Rect2(0,0,1654,951),[visit])
				var entry=Neighborhood.parking_cars([visit])[0]
				if leaving:
					var progress=entry.travel-travel
					if visit.car_index==0:rolling=rolling and progress<=.00001
					elif visit.car_index==1:rolling=rolling and progress>=-.00001
					travel=entry.travel
					var near_step=wrapf(traffic.cars[2].position.y-old,-84.,84.)
					var far_step=wrapf(back-traffic.cars[1].position.y,-84.,84.)
					if absf(near_step-Traffic.CRUISE*step)>.0001 or absf(far_step-Traffic.CRUISE*step)>.0001:priority=false
				var speed=entry.position.distance_to(previous)/step
				peak=maxf(peak,speed)
				if absf(previous.y-Parking.AISLE_Z)>10.:cruise=maxf(cruise,speed)
				if previous.distance_to(Parking.bay_point(bay))<.25:crawl=maxf(crawl,speed)
				if leaving and visit.car_index==0:
					var axle=(entry.position-previous-(entry.heading-heading)*Parking.REAR_AXLE)/step
					slip=maxf(slip,absf(axle.cross(entry.heading)))
					if entry.heading.x<-.9 and speed<.001:shift+=step
					if entry.position.x>Parking.BAY_X[bay]+.6:backed=true
					# Furthest lateral extent including bumper and mirror.
					var reach=2.71*absf(entry.heading.x)+1.40*absf(entry.heading.y)
					if entry.position.x+reach>Neighborhood.LOT.end.x:side_clear=false
					for neighbor in [bay-1,bay+1]:
						if neighbor>=0 and neighbor<Parking.CAPACITY:
							var parked={"position":Parking.bay_point(neighbor)}
							if Clearance.body_gap(entry,parked)<=0:side_clear=false
				previous=entry.position
				turn=maxf(turn,absf(heading.angle_to(entry.heading)))
				heading=entry.heading
				var angle=wrapf(atan2(heading.x,heading.y)-PI*.25,-PI,PI)
				var frame=Neighborhood.Cars.Frames.nearest(angle)
				var exposure=frame*2 if frame<180 else (45+(frame-180)*90)
				var direction=Vector2.DOWN.rotated(-PI*.25+deg_to_rad(exposure))
				worst_yaw=maxf(worst_yaw,absf(displayed.angle_to(direction)))
				displayed=direction
				if old<75.:reverse=maxf(reverse,old-traffic.cars[2].position.y)
				if back> -75.:reverse=maxf(reverse,traffic.cars[1].position.y-back)
				for car in traffic.cars:
					if entry.position.distance_squared_to(car.position)<36.:closest=minf(closest,Clearance.body_gap(entry,car))
			check(visit.car_index==route.size() and priority,"visitors finish without slowing either through lane on departure")
			check(rolling,"wheels follow the gear change")
			check(absf(cruise-2.8)<.001 and peak<=Traffic.CRUISE+.001,"match street speed without surges")
			if leaving:
				check(backed and side_clear and slip<.03,"reverse along rear axle without sliding into next bay")
				check(shift>=.20 and shift<.36,"brake before pulling forward")
			check(crawl>0. and crawl<.8,"ease into and reverse out of the bay")
			check(closest>.05,"swept car clearance %s phase %s: %s"%[scenario,phase,closest])
			check(turn<deg_to_rad(60.)*step,"continuous steering through a turn")
			check(worst_yaw<=deg_to_rad(2.01),"no skipped 2-degree views")
			check(reverse<.001,"no reverse motion in the shared lane")
func departure_timing():
	const Parking=Neighborhood.Parking
	for hz in [30,60]:
		for bay in Parking.CAPACITY:
			for far in [false,true]:
				var route=Parking.car_route(bay,true,far)
				var v={"bay":bay,"phase":"car_departing","car_route":route,"car_index":1,
					"car_heading":Vector2.LEFT,"car_position":Vector2(Parking.YIELD_X,Parking.AISLE_Z)}
				var dt=1./hz
				var previous=Neighborhood._wheel_travel(v)
				var last_speed=0.
				var gradual=true
				var bend=0.
				var finish=0.
				for frame in range(8*hz):
					Parking._drive(v,dt)
					if frame<hz:
						var travel=Neighborhood._wheel_travel(v)
						var speed=(travel-previous)/dt
						if frame==0:gradual=speed>0. and speed<.05
						gradual=gradual and speed>last_speed and speed-last_speed<3.5*dt
						previous=travel
						last_speed=speed
					var progress=Parking.exit_progress(v.car_position,route[2])
					if progress>0. and bend==0.:bend=(frame+1)*dt
					if progress>=1.:
						finish=(frame+1)*dt
						break
				check(gradual and last_speed>(1.65 if far else 1.05),"start from rest and build speed smoothly through the first second")
				var run=Parking.YIELD_X-Parking.STEER_X+(Parking.FORWARD_OFFSET if bay==0 else 0.)
				var arc=(Parking.STEER_X-route[2].x)*PI*.5
				check(bend>0. and bend<run/2.52+1.15,"accelerate once clear to leave")
				check(finish>bend and finish-bend<arc/2.4+.05,"maintain pace around the exit arc")

func waiting_clearance():
	const Parking=Neighborhood.Parking
	# Check the actual steered pose, including the nose swinging towards
	# the footpath on reverse. The saved route itself is axis-aligned.
	for route in 3:
		var leaving=route>0
		var visit={"id":7,"bay":0,"phase":"car_departing" if leaving else "car_arriving",
			"car_route":Parking.car_route(0,leaving,route==2),"car_index":0,
			"car_heading":Vector2.UP if leaving else Vector2.DOWN,
			"car_position":Parking.bay_point(0) if leaving else Parking.CAR_START}
		var nearest=INF
		while visit.car_index<3:
			Parking._drive(visit,1./60.)
			var car=Neighborhood.parking_cars([visit])[0]
			if absf(car.position.y-Parking.AISLE_Z)>8.:continue
			for x in Street.LANES+[Parking.HANDOFF.x,Parking.CROSS_X]:
				for side in [-1,1]:
					var p=Vector2(x,Parking.AISLE_Z+side*Parking.CURB)
					var local=(p-car.position).rotated(-car.heading.angle())
					nearest=minf(nearest,(local.abs()-Vector2(2.71,1.40)).max(Vector2.ZERO).length())
		check(nearest>.48,"waiting pedestrian clears full vehicle sweep: %s"%nearest)

func pedestrian_clearance():
	waiting_clearance()
	const Parking=Neighborhood.Parking
	for bay in Parking.CAPACITY:
		var path=Parking.inward_route(bay)
		var back=Parking.return_route(bay,Parking.HANDOFF)
		check(Neighborhood.PEDESTRIAN_LINK.has_point(path[0]) and path[1].x<0 and path[1].y==path[0].y,"paved access behind bay %d"%bay)
		check(path[2].x==path[1].x and path[2].y>Parking.AISLE_Z and back[4]==path[0] and back[-1]==Parking.door_point(bay),"same zebra crossing on return %d"%bay)
		for other in Parking.CAPACITY:
			check(absf(Parking.door_point(bay).x-Parking.bay_point(other).x)>1.1,"door clears parked car")
		for hz in [30,60]:
			for direction in [-1.,1.]:
				var speed=Street.SPEEDS.min()
				var dt=1./hz
				var heading=Vector2(0,direction)
				var p=Vector2(Parking.CROSS_X,Parking.AISLE_Z-direction*(Parking.CURB+.1))
				var visit={"phase":"car_arriving","bay":bay,"car_position":Vector2(Parking.CAR_START.x,Parking.AISLE_Z-13.)}
				check(not Parking.crossing_busy([visit],p.x,speed),"distant street car leaves time to cross")
				visit.car_position.y=Parking.AISLE_Z-6.
				check(Parking.crossing_busy([visit],-2.1,speed) and not Parking.crossing_busy([visit],p.x,1.5),"yield depends on lane and walking speed")
				visit.car_position=Vector2(-1.,Parking.AISLE_Z)
				for frame in hz:
					p+=heading*Parking.curb_step(p,heading,speed*dt,[visit],speed)
				check(is_equal_approx(absf(p.y-Parking.AISLE_Z),Parking.CURB),"stops at curb")
				p+=heading*Parking.curb_step(p,heading,speed*dt,[],speed)
				for frame in ceili(hz*2.*Parking.CURB/speed):
					p+=heading*Parking.curb_step(p,heading,speed*dt,[visit],speed)
				check((p.y-Parking.AISLE_Z)*direction>Parking.CURB,"already crossing clears in time")
				visit={"phase":"walking_return","bay":bay,"walk_position":Parking.door_point(bay),"walk_index":5,"car_position":Parking.bay_point(bay)}
				check(not Parking.crossing_busy([visit],p.x,speed),"walking to the car cannot reserve the crossing")
				visit.phase="car_departing"
				visit.car_index=0
				check(not Parking.crossing_busy([visit],-2.1,speed),"clear before reversing vehicle arrives")
				visit.car_position=Vector2(-1.,Parking.AISLE_Z)
				visit.car_index=1
				check(Parking.crossing_busy([visit],p.x,speed),"wait for exiting vehicle")
				visit.car_position.x=p.x-Parking.CLEARANCE-.1
				check(not Parking.crossing_busy([visit],p.x,speed),"resume after rear bumper clears this lane")
func fleet_views():
	var cars=Neighborhood.Cars
	var layout=cars.Frames
	check(layout.TURN_COUNT==180,"complete two degree orbit")
	for i in 180:
		check(layout.nearest(deg_to_rad(-i*2.))==i,"one distinct exposure for each heading")
	for d in [45.,135.,225.,315.]:
		check(layout.page(layout.nearest(deg_to_rad(d)))==layout.Page.ROAD,"exact road headings keep high resolution")
	# Recover each requested angle from the actual two exposures,
	# including the wrap and all cardinal page boundaries.
	for i in 3600:
		var degree=i*.1
		var pair=layout.bracket(deg_to_rad(-degree))
		var left=pair.x*2. if pair.x<180 else 45.+90.*(pair.x-180.)
		var right=pair.y*2. if pair.y<180 else 45.+90.*(pair.y-180.)
		var shown=left+wrapf(right-left,-180.,180.)*pair.z
		check(absf(wrapf(shown-degree,-180.,180.))<.001,"continuous exposure angle")
		var forbidden=layout.Page.ARRIVAL if degree>45. and degree<225. else layout.Page.DEPARTURE
		check(layout.page(int(pair.x))!=forbidden and layout.page(int(pair.y))!=forbidden,"one turn page plus straight")
	var cells=[[],[],[]]
	for index in layout.COUNT:
		var cell=layout.region(index)
		var page=layout.page(index)
		check(Rect2i(Vector2i.ZERO,layout.TURN_SIZE if page else layout.SIZE).encloses(cell),"turn fits sheet")
		for previous in cells[page]:check(not previous.intersects(cell),"independent turn cells")
		cells[page].append(cell)
	for paint in cars.FLEET:
		check(Vector2i(cars.road_sheet(paint).get_size())==layout.SIZE,"consistent baked dimensions")
		for leaving in [false,true]:
			check(Vector2i(cars.turn_sheet(paint,leaving).get_size())==layout.TURN_SIZE,"all parking turns available")
	var pool=preload("res://scripts/world/ambient_road_traffic.gd").new()
	check(pool.visit_sheets.is_empty(),"no turn pages resident on an empty lot")
	pool.parking_cars([{"id":2,"phase":"car_arriving","car_position":Vector2.ZERO}])
	check(pool.visit_sheets.size()==1 and pool.visit_sheets.has(cars.paint(2)),"one road sheet per visitor model")
	var bays=[]
	for i in 4:bays.append({"id":i+1,"phase":"dining","car_position":Neighborhood.Parking.bay_point(i)})
	pool.parking_cars(bays)
	check(pool.turn_key=="" and pool.turn_page==null,"full parked lot releases all turn pages")
	bays[0].phase="car_departing"
	bays[0].car_position.y=Neighborhood.Parking.AISLE_Z-2.
	pool.parking_cars(bays)
	check(pool.turn_key==cars.paint(1) and pool.turn_departing,"only the maneuvering vehicle requests its turn sheet")
	bays[-1].phase="car_departing"
	bays[0].car_position=Vector2(Neighborhood.Parking.FAR_END.x,Neighborhood.Parking.AISLE_Z-7.)
	pool.parking_cars(bays)
	check(pool.turn_key==cars.paint(1) and pool.turn_departing,"a queued car cannot evict the active wide turn")
	check(pool.on_far_lane(Neighborhood.parking_cars(bays)[0]),"far exit is drawn before near traffic")
	pool.parking_cars([])
	check(pool.visit_sheets.is_empty() and pool.turn_key=="" and pool.turn_page==null and pool.turn_loader==null,"released after departure")
	var observed=[{},{}]
	var stable=true
	# Simulate enough laps for each lane to cycle through the whole fleet.
	var recorder=Recorder.new()
	pool.draw(recorder)
	check(pool.road_sheets.size()==pool.COUNT,"only active road models resident")
	var laps=ceili(float(cars.FLEET.size())*2/pool.COUNT)
	var span=pool.Extent.STREET_Z_MAX-pool.Extent.STREET_Z_MIN
	for frame in ceili(laps*span/(pool.CRUISE*.1))+1:
		var previous=pool.cars.duplicate(true)
		pool.advance(.1,Vector2(800,345),Vector2(33.54,16.77),Rect2(0,0,1654,951))
		for i in pool.cars.size():
			var car=pool.cars[i]
			observed[i%2][car.color]=true
			if car.color!=previous[i].color and absf(previous[i].position.y-car.position.y)<160:stable=false
	recorder.commands.clear()
	pool.draw(recorder)
	var active={}
	for car in pool.cars:active[car.color]=true
	check(pool.road_sheets.size()==active.size(),"wrap keeps one sheet per distinct active paint")
	for car in pool.cars:check(pool.road_sheets.has(car.color),"active paint retained")
	check(stable,"no livery changes while a car is on the street")
	check(observed[0].size()==cars.FLEET.size() and observed[1].size()==cars.FLEET.size(),"all models actually circulate in both lanes")
	for lane in 2:
		var seen={}
		for id in range(lane,cars.FLEET.size()*2,2):seen[cars.paint(id)]=true
		check(seen.size()==cars.FLEET.size(),"each lane uses every livery")
	var artist=Recorder.new()
	artist.culling=false
	for direction in [-1,1]:
		for paint in cars.FLEET:
			artist.commands.clear()
			Neighborhood.draw_car(artist,Vector2.ZERO,direction,paint)
			var road=artist.commands.duplicate()
			artist.commands.clear()
			Neighborhood.draw_oriented_car(artist,Vector2.ZERO,Vector2(0,direction),paint)
			check(road==artist.commands and road.size()==3 and road[0].color.resource_path==cars.FLEET[paint],"parking continues the same road image and both rolling hubs")

			artist.commands.clear()
			Neighborhood.draw_car(artist,Vector2.ZERO,direction,paint,Vector2.ZERO,.13)
			check(road[0]==artist.commands[0] and road[1]!=artist.commands[1] and road[2]!=artist.commands[2],"only wheel faces rotate")

func run():
	fleet_views()
	departure_timing()
	pedestrian_clearance()
	driveway_clearance()
	var visits:Array=[]
	var phases=["car_arriving","walking_in","queued","dining","walking_return","car_departing"]
	for index in phases.size():visits.append({"id":index+1,"bay":index%4,"phase":phases[index],"car_position":Vector2(1.3,-7.15),"car_heading":Vector2.DOWN})
	var snapshot=visits.duplicate(true)
	var entries=Neighborhood.parking_cars(visits)
	check(entries.size()==phases.size(),"one authoritative car for every live lifecycle phase")
	for index in entries.size():
		check(entries[index].id==visits[index].id and entries[index].position==visits[index].car_position and entries[index].heading==visits[index].car_heading,"car retains authoritative identity position and heading")
	check(visits==snapshot,"render entry preparation never changes parking authority")
	check(Neighborhood.parking_cars([]).is_empty(),"empty parking ledger has no decorative vehicles")
	check(Neighborhood.parking_cars([{"id":20,"phase":"retired","car_position":Vector2.ZERO}]).is_empty(),"retired visit is never drawn")
	check(Neighborhood.parking_cars([{"id":20,"phase":"dining","car_position":Vector2.INF}]).is_empty(),"nonfinite positions are not submitted to the renderer")
	var recorder=Recorder.new()
	# The complete lot is an owned upgrade, not ambient landscape.
	var model_for_ground=preload("res://scripts/core/cafe_model.gd").new()
	check(not model_for_ground.parking_owned,"fresh profile does not own parking")
	Neighborhood.draw_ground(recorder,model_for_ground.parking_owned);Neighborhood.draw_crossing(recorder,model_for_ground.parking_owned)
	var unbought=recorder.commands.duplicate(true)
	check(not unbought.any(func(command):return command.color in ["919f92","dce0ca","e8e7cf"]),"unbought lawn has no asphalt, bay markings or driveway crossing")
	var starting_coins=model_for_ground.parking_price()+8000
	model_for_ground.coins=starting_coins;model_for_ground.begin_decoration_session()
	check(model_for_ground.buy_parking(),"buy parking in Decorate")
	recorder.commands=[];Neighborhood.draw_ground(recorder,model_for_ground.parking_owned);Neighborhood.draw_crossing(recorder,model_for_ground.parking_owned)
	var bought=recorder.commands.duplicate(true)
	for color in ["919f92","dce0ca","e8e7cf"]:
		check(bought.any(func(command):return command.color==color),"purchased parking reveals "+color)
	check(bought.filter(func(command):return command.color=="e8e7cf").size()==10 and Neighborhood.MOUTH.size.y>=4.,"wide striped crossing")
	var path="user://parking-render-owned.json"
	check(model_for_ground.save(path),"save parking baseline during un-applied Decorate session")
	var reloaded=preload("res://scripts/core/cafe_model.gd").new()
	check(reloaded.load_save(path) and not reloaded.parking_owned and reloaded.coins==starting_coins,"interrupted parking purchase reloads baseline lawn and wallet")
	recorder.commands=[];Neighborhood.draw_ground(recorder,reloaded.parking_owned);Neighborhood.draw_crossing(recorder,reloaded.parking_owned)
	check(recorder.commands==unbought,"interrupted session renders identical baseline lawn")
	check(model_for_ground.sell_parking() and model_for_ground.coins==starting_coins,"same-session sale restores full refund")
	recorder.commands=[];Neighborhood.draw_ground(recorder,model_for_ground.parking_owned);Neighborhood.draw_crossing(recorder,model_for_ground.parking_owned)
	check(recorder.commands==unbought,"sale restores original unbought lawn commands")
	check(model_for_ground.save(path),"save baseline after same-session parking sale")
	check(reloaded.load_save(path) and not reloaded.parking_owned,"same-session sale reload retains baseline lawn")
	check(model_for_ground.buy_parking(),"repurchase parking before Apply")
	model_for_ground.finish_decoration_session()
	check(model_for_ground.save(path),"Apply saves purchased parking in disposable profile")
	check(reloaded.load_save(path) and reloaded.parking_owned and reloaded.coins==starting_coins-model_for_ground.parking_price(),"reload retains purchased parking and exact wallet after Apply")
	recorder.commands=[];Neighborhood.draw_ground(recorder,reloaded.parking_owned);Neighborhood.draw_crossing(recorder,reloaded.parking_owned)
	check(recorder.commands==bought,"reload renders identical purchased lot after Apply")
	model_for_ground.begin_decoration_session()
	check(model_for_ground.sell_parking() and model_for_ground.coins==starting_coins-int(model_for_ground.parking_price()/2),"new-session sale keeps existing half refund")
	check(model_for_ground.save(path),"save owned baseline during un-applied sale")
	check(reloaded.load_save(path) and reloaded.parking_owned and reloaded.coins==starting_coins-model_for_ground.parking_price(),"un-applied sale reloads bought lot and pre-sale wallet")
	recorder.commands=[];Neighborhood.draw_ground(recorder,reloaded.parking_owned);Neighborhood.draw_crossing(recorder,reloaded.parking_owned)
	check(recorder.commands==bought,"un-applied sale renders identical bought baseline")
	model_for_ground.finish_decoration_session()
	check(model_for_ground.save(path),"Apply saves sold parking")
	check(reloaded.load_save(path) and not reloaded.parking_owned and reloaded.coins==starting_coins-int(model_for_ground.parking_price()/2),"applied sale reloads exact half-refund wallet and unowned parking")
	recorder.commands=[];Neighborhood.draw_ground(recorder,reloaded.parking_owned);Neighborhood.draw_crossing(recorder,reloaded.parking_owned)
	check(recorder.commands==unbought,"applied sale renders identical original lawn")
	recorder.commands=[]
	Neighborhood.draw_props(recorder)
	check(not recorder.commands.any(func(command):return command.color is Texture2D and command.color.resource_path in Neighborhood.Cars.FLEET.values()),"static neighbourhood has no parked-car stand-ins")
	check(not recorder.commands.any(func(command):return command.color is Texture2D and command.color==Neighborhood.COACHES[0]),"no fixed bus in static scenery")
	preload("res://scripts/world/bus_stop_pedestrians.gd").new().draw(recorder)
	check(recorder.commands.filter(func(command):return command.color is Texture2D and command.color==Neighborhood.COACHES[0]).size()==1,"one intact bus exposure, never separate stretched faces")
	var hidden_stop=preload("res://scripts/world/bus_stop_pedestrians.gd").new()
	var hidden_view=Recorder.new()
	hidden_view.culling=true
	hidden_view.origin=Vector2(-3000,0)
	hidden_stop.turn_distance=1.
	hidden_stop.position.y=hidden_stop.BERTH.y-1.
	hidden_stop.draw(hidden_view)
	check(hidden_view.commands.is_empty() and hidden_stop.turn.pages.is_empty() and hidden_stop.turn.pending=="","offscreen departure avoids turn uploads")
	var at=Vector2(4.2,-7.15)
	for heading in [Vector2.DOWN,Vector2.UP,Vector2.RIGHT,Vector2.LEFT]:
		var projection=Neighborhood.CarProjection.new(recorder,at,heading)
		var front=at+heading*1.1*Neighborhood.COACH_SCALE
		check(projection.iso(0,1.1*projection.direction,14).distance_to(recorder.iso(front.x,front.y,14*Neighborhood.COACH_SCALE))<.001,"headlights face actual car travel direction")
		check(projection.iso(0,0,34).distance_to(recorder.iso(at.x,at.y,34*Neighborhood.COACH_SCALE))<.001,"world-axis turn keeps car roof vertically above ground")
		check(is_equal_approx(absf(projection.transverse.dot(projection.longitudinal)),0.0),"car body maintains orthogonal fixed-size footprint")
	var removed=0
	for viewport in [Rect2(0,0,390,844),Rect2(0,0,1360,880),Rect2(0,0,844,390)]:
		recorder.viewport=viewport
		for scale in [.25,1.0,4.0]:
			recorder.zoom=scale
			for detail in [1.0,1.55]:
				recorder.detail=detail
				for origin in [Vector2.ZERO,Vector2(390,250),Vector2(-1100,-700),Vector2(1800,1200),Vector2(0,880),Vector2(1360,0)]:
					recorder.origin=origin
					for heading in [Vector2.DOWN,Vector2.UP,Vector2.RIGHT,Vector2.LEFT]:
						recorder.culling=false;recorder.commands=[]
						Neighborhood.draw_oriented_car(recorder,at,heading,"a2b3b3")
						var baseline=recorder.commands.duplicate()
						recorder.culling=true;recorder.commands=[]
						Neighborhood.draw_oriented_car(recorder,at,heading,"a2b3b3")
						check(visible_keys(baseline,viewport)==visible_keys(recorder.commands,viewport),"oriented vehicle culling preserves visible drawing commands")
						removed+=baseline.size()-recorder.commands.size()
	check(removed>0,"oriented offscreen cars are culled")
	var guest={"id":7,"phase":"leaving","x":-.85,"z":12.4,"route":[Vector2(-.85,12.5)],"route_index":0,"heading":Vector2.DOWN,"parking_visit":true}
	var street=Street.new();snapshot=guest.duplicate(true)
	street.observe_customers([guest],.1,1.5)
	guest.phase="dirty";guest.z=12.5
	street.observe_customers([guest],.1,1.5)
	check(street.observed_leaving.is_empty() and street.departures.is_empty(),"parking guest marker suppresses street continuation after dirty phase")
	guest=snapshot.duplicate(true);guest.erase("parking_visit")
	street.observe_customers([guest],.1,1.5,[{"id":7}]);street.observe_customers([],.1,1.5,[{"id":7}])
	check(street.observed_leaving.is_empty() and street.departures.is_empty(),"parking ledger suppresses continuation when service guest disappears")
	street.observe_customers([guest],.1,1.5);street.observe_customers([],.1,1.5)
	check(street.departures.has(7),"ordinary walking guest still continues down pavement")
	street.motion.update("street_departure_7",Vector2(-.85,12.5),.1);street.active_motion["street_departure_7"]=true
	street.observe_customers([],.1,1.5,[{"id":7}])
	check(street.departures.is_empty() and not street.active_motion.has("street_departure_7") and not street.motion._actors.has("street_departure_7"),"restored parking ownership retires stale departure and motion rig")
	root.size=Vector2i(1654,951)
	var art=StreetArt.new();var game=TestGame.new();var model=ParkingModel.new()
	game.model=model;art.game=game;art.origin=Vector2(800,345);art.street_pedestrians.walkers.clear();root.add_child(art)
	model.parking_visits=[visits[0].duplicate(true)]
	art._draw_street_people(true)
	check(art.recorded.is_empty(),"unowned parking does not draw even a stale ledger")
	model.parking_owned=true;model.people=[{"id":1,"x":1.0,"z":-7.15,"phase":"parking_walk","heading":Vector2.DOWN},{"id":99,"x":1.9,"z":-7.15,"phase":"parking_walk","heading":Vector2.DOWN}]
	art._draw_street_people(true)
	check(art.characters==[1,99],"parking pedestrians use each same-ID original character exactly once")
	check(art.recorded.front()=="guest_1" and art.recorded.back()=="guest_99" and "car" in art.recorded,"cars and exterior people share ground-depth ordering")
	art.characters.clear();art.recorded.clear();art._draw_street_people(false)
	check(art.characters.is_empty() and "car" in art.recorded,"editing hides service people while retaining occupied vehicle")
	# Decorate hides every exterior person, not just authoritative customers.
	art.street_pedestrians=Street.new()
	for index in art.street_pedestrians.walkers.size():art.street_pedestrians.walkers[index].position=Vector2(-1,3) if index==0 else Vector2(-1,500)
	var people_before=model.people.duplicate(true);var visits_before=model.parking_visits.duplicate(true)
	# Keep both the waiting passenger and the parking queue inside the view.
	art.origin=Vector2(960,525)
	var wait=art.bus_stop_pedestrians.WAIT
	check(art.render_view_rect().has_point(art.iso(wait.x,wait.y)),"waiting passenger in frame for Decorate/Done")
	var walkers_before=art.street_pedestrians.walkers.duplicate(true);var bus_before=art.bus_stop_pedestrians.actors.duplicate(true)
	art.characters.clear();art.recorded.clear()
	art._draw_street_people(false);art._draw_bus_stop_people(true,false);art._draw_bus_stop_people(false,false)
	check(art.characters.is_empty(),"Decorate hides ambient street, queue/parking guests and both bus-stop layers")
	check("car" in art.recorded,"Decorate retains occupied cars and their illustration")
	art._draw_street_people(true);art._draw_bus_stop_people(true,true);art._draw_bus_stop_people(false,true)
	check(art.characters.size()>model.people.size(),"Done restores ambient people as well as exterior customers")
	check(art.characters.any(func(id):return id>=400),"Done restores bus-stop visitors")
	check(model.people==people_before and model.parking_visits==visits_before and art.street_pedestrians.walkers==walkers_before and art.bus_stop_pedestrians.actors==bus_before,"hiding and restoring never deletes or resets people, queue or parking state")
	for point in Neighborhood.POCKETS:check(not Neighborhood.LOT.has_point(point),"low planting stays off the parking surface")
	var ids={}
	for prop in Neighborhood.TREES:
		check(not Neighborhood.LOT.has_point(prop.ground),"no tree in a parking bay or turning area")
		check(not ids.has(prop.id) and prop.ground is Vector2 and prop.occlusion in ["street","local"],"scenery has one authored ground anchor and draw group per ID")
		ids[prop.id]=true
	check(ids.has("street_oak"),"street oak keeps a stable authored ID")
	model.parking_owned=false
	model.people=[]
	art.street_pedestrians.walkers.clear()
	var a:=Vector2(-1.35,1.0)
	var b:=Vector2(-1.35,2.0)
	var tie:=a.x+a.y
	var trees:=[{"tree_id":"late","depth":.8},{"tree_id":"b_tie","depth":tie},{"tree_id":"a_tie","depth":tie},{"tree_id":"mid","depth":.2},{"tree_id":"early","depth":-.8}]
	for heading in [-1.0,1.0]:
		art.street_pedestrians.walkers.assign([
			{"key":"fixture_a","appearance":112,"position":a,"heading":Vector2(0,heading),"speed":0.0},
			{"key":"fixture_b","appearance":113,"position":b,"heading":Vector2(0,-heading),"speed":0.0}
		])
		art.recorded.clear()
		art._draw_street_people(true,trees.duplicate())
		check(art.recorded==["early","a_tie","b_tie","guest_112","mid","guest_113","late"],"ground anchors merge once with deterministic tree/actor ties and both headings")
	art.recorded.clear()
	art._draw_street_people(false,trees.duplicate())
	check(art.recorded==["early","a_tie","b_tie","mid","late"],"Decorate keeps authored scenery and hides walkers")
	art.recorded.clear()
	art._draw_street_people(true)
	check(art.recorded==["guest_112","guest_113"],"empty tree group leaves actor-only ordering unchanged")
	game.model=HistoricalModel.new()
	check(art._parking_visits().is_empty(),"historical controller without parking fails open to empty ledger")
	art.queue_free();game.free();await process_frame
	print("PARKING_RENDER_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"culled_commands":removed}));quit(0 if failures.is_empty() else 1)

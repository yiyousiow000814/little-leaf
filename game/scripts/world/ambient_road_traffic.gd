extends RefCounted
## Fixed presentation-only pool. Offscreen road and inactive gameplay freeze it.
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Extent=preload("res://scripts/world/exterior_world_extent.gd")
const COUNT=8
const Stop=preload("res://scripts/world/bus_stop_pedestrians.gd")
const LANES=[Neighborhood.Parking.CAR_START.x,Stop.LANE]
var cars:Array[Dictionary]=[]
var elapsed=0.0
# Texture references live with their street slot or visit. Godot shares
# identical paths, including when the same model is parked and driving.
var road_sheets:Dictionary={}
var visit_sheets:Dictionary={}
var turn_key := ""
var turn_departing := false
var turn_page:Texture2D
var turn_loader:Thread
func _init():
	# Two small groups in the far lane leave a safe window for the arriving service.
	for i in range(COUNT):
		var z=-65.0+i*19.0
		if i%2:
			z=Stop.BERTH.y-2.1+12.*((i>>1)%2)-(.5*Stop.ROAD_LENGTH if i<4 else 0.)
			z=wrapf(z,Extent.STREET_Z_MIN,Extent.STREET_Z_MAX)
		cars.append({"position":Vector2(LANES[i%2],z),"direction":1 if i%2==0 else -1,"style":i,"color":Neighborhood.Cars.paint(i)})
		if i%2:cars[-1].headway=12. if i%4==3 else Stop.ROAD_LENGTH*.5-12.

static func road_visible(origin:Vector2,tile:Vector2,viewport:Rect2)->bool:
	var corners=PackedVector2Array()
	for x in [Neighborhood.ROAD_LEFT,Neighborhood.ROAD_RIGHT]:
		for z in [Extent.STREET_Z_MIN,Extent.STREET_Z_MAX]:corners.append(origin+Vector2((x-z)*tile.x,(x+z)*tile.y))
	# Polygon intersection avoids a huge road bounding box falsely staying active.
	var polygon=PackedVector2Array([corners[0],corners[2],corners[3],corners[1]])
	var view=PackedVector2Array([viewport.position,Vector2(viewport.end.x,viewport.position.y),viewport.end,Vector2(viewport.position.x,viewport.end.y)])
	return not Geometry2D.intersect_polygons(polygon,view).is_empty()
const Parking=Neighborhood.Parking
const CRUISE=Stop.CRUISE
const HEADWAY=6.25
const CAR_HALF_WIDTH=1.40
const LANE_MARGIN=.2
const MOUTH=Vector2(Parking.CAR_START.x,Parking.AISLE_Z)
var exit_times={}

# Preview the actual acceleration profile once per bay and route. Keep the
# clock in world seconds so changing frame rate does not change priority.
func _lane_times(visit:Dictionary,far:bool)->Dictionary:
	var key=int(visit.bay)*2+int(far)
	if not exit_times.has(key):
		var preview=visit.duplicate()
		var times={"bend":0.,"near_lane":0.,"merge":0.,"oncoming":0.}
		for i in 480:
			Parking._drive(preview,.05)
			var seconds=(i+1)*.05
			if times.bend==0. and preview.car_position.x<=Parking.STEER_X:times.bend=seconds
			if times.near_lane==0. and preview.car_position.x<=MOUTH.x:times.near_lane=seconds
			if preview.car_index==2:
				if times.merge==0.:times.merge=seconds
				if not far:break
				# The front moves upstream while the rear is still in the
				# near lane. Predict until the whole arc clears oncoming cars.
				var pose=Neighborhood.parking_cars([preview])[0]
				if pose.position.x<=Parking.FAR_END.x+.12:
					times.oncoming=seconds*CRUISE+MOUTH.y-pose.position.y+1.4
					break
		exit_times[key]=times
	return exit_times[key]

func exit_wait(visit:Dictionary,stop=null)->float:
	var wait=0.
	var far=visit.car_route[-1]==Parking.FAR_END
	var times=_lane_times(visit,far)
	for car in cars:
		if car.direction<0 and not far:continue
		var ahead=(car.position.y-MOUTH.y)*car.direction
		var eta=times.near_lane if car.direction>0 else times.merge
		# Reserve the entire sweep, not just the instant we face down
		# the new lane. Allow extra headway when following a through car.
		var crossing=far and car.direction>0
		var required=times.oncoming if crossing else CRUISE*eta+10.
		if ahead<=-required:continue
		var clear_at=times.near_lane if car.direction>0 else times.bend
		var lead=9.55 if car.direction>0 else 3.7
		wait=maxf(wait,(lead-ahead)/CRUISE-clear_at)
	if far and stop!=null and stop.extra!=null and stop.leaving_line and stop.extra.travel>=0.:
		var bus=stop.extra
		var rest=maxf(0.,stop.closing+.65-bus.dwell) if bus.travel==0. else 0.
		var eta=rest+Stop.RAMP*.5+(Stop.BERTH.y-MOUTH.y)/CRUISE-bus.travel
		if eta<times.merge+13./CRUISE:
			wait=maxf(wait,eta+(Neighborhood.BUS_REAR+4.)/CRUISE-times.bend)
	if far and stop!=null and stop.travel>=0.:
		# At these distances the bus is past its acceleration ramp.
		# Even a bus still at the berth can depart before our turn.
		var launch=maxf(0.,stop.closing+.65-stop.dwell) if stop.travel==0. else 0.
		var crossing=launch+Stop.RAMP*.5+(Stop.BERTH.y-MOUTH.y)/CRUISE-stop.travel
		if crossing<times.merge+13./CRUISE:
			# The full rear overhang and a visible gap must have passed
			# before the car starts steering, even from the closest bay.
			var tail_delay=Stop.FOLLOW_DELAY+Stop.OFFSET.y/CRUISE if stop.paired() else 0.
			wait=maxf(wait,crossing+tail_delay+(Neighborhood.BUS_REAR+4.)/CRUISE-times.bend)
	# Recheck long waits while a bus is yielding at its stop.
	return minf(wait,5.)

# The four cars on one lane share a phase. Reserve one moving gap, keeping
# their spacing even after many laps. The opposite lane is independent.
func _arrival_step(delta:float,visits:Array)->float:
	var step=CRUISE*delta
	for visit in visits:
		if visit.phase!="car_arriving":continue
		var p:Vector2=visit.car_position
		if p==Parking.CAR_START or p.x>MOUTH.x+HEADWAY:continue
		var z=p.y
		for car in cars:
			if car.direction<0:continue
			var gap=car.position.y-z
			# The next car may still be at the far end of the street.
			# Hold it before wrapping into a newly spawned visitor.
			if gap>Stop.ROAD_LENGTH-HEADWAY-2.:
				return minf(step,maxf(0.,Stop.ROAD_LENGTH-HEADWAY-gap)*minf(1.,delta*3.))
			if gap>-HEADWAY+.001:
				if gap>HEADWAY+7.:continue
				var clearance=HEADWAY-gap
				# On a cold load or at the spawn boundary only the
				# overlapping vehicle needs re-spacing, never the entire lane.
				if clearance>step+.001:
					car.position.y+=clearance-step
					car.offset=car.get("offset",0.)+clearance-step
				return step
			if gap>-HEADWAY-2.:
				# Ease off behind a slowing car as well as at the stop line.
				return minf(step,maxf(0.,-HEADWAY-gap)*minf(1.,delta*3.))
			if gap>=-HEADWAY-step:return maxf(0.,-HEADWAY-gap)
	return step

# The rear corner swings out when the nose turns into the bay. Keep
# through cars behind that corner until the full lane path is clear.
static func _blocks_lane(bus)->bool:
	if bus==null or bus.travel>0.:return false
	var edge=bus.position.x+absf(bus.heading.x)*Neighborhood.BUS_REAR+absf(bus.heading.y)*Neighborhood.BUS_HALF.x
	return edge+LANE_MARGIN>Stop.LANE-CAR_HALF_WIDTH

# Limit each driver by the nearest bumper ahead. The stopping distance
# is integrated over this frame, so wheel travel freezes at rest as well.
func _follow(car:Dictionary,blocking_bus,dt:float)->float:
	var room=INF
	if blocking_bus!=null:
		var separation=car.position.y-blocking_bus.position.y
		if separation>0.:room=separation-Neighborhood.BUS_REAR-4.1
	for other in cars:
		if other.direction>0 or other==car:continue
		var gap=car.position.y-other.position.y
		if gap>0.:room=minf(room,gap-7.15)
	var speed:float=car.get("speed",CRUISE)
	if room>12. and speed>=CRUISE:return dt*CRUISE
	var start_delay=.35 if speed==0. else 0.
	var target=0. if room<=start_delay else sqrt(2.*1.1*room)
	var next=minf(CRUISE,minf(speed+dt*.98,target))
	var step=minf(maxf(0.,room),(speed+next)*dt*.5)
	car.speed=0. if step>=room else next
	return step

func advance(delta:float,origin:Vector2,tile:Vector2,viewport:Rect2,visits:Array=[],stop=null):
	if not is_finite(delta) or delta<=0.0:return
	if not road_visible(origin,tile,viewport) and (stop==null or not stop.area_visible(origin,tile,viewport)):
		# A queued or committed departure needs a live gap even off camera.
		if not visits.any(func(v):return v.phase=="car_departing"):return
	elapsed+=delta
	var forward=_arrival_step(delta,visits)
	var backward=CRUISE*delta
	var blocking_bus=null
	if stop!=null:
		stop.advance(delta,origin,tile,viewport,cars,backward)
		if _blocks_lane(stop.extra):blocking_bus=stop.extra
	for car in cars:
		var step=forward if car.direction>0 else (_follow(car,blocking_bus,delta) if stop!=null else backward)
		# Absorb exceptional spawn spacing far from the shared driveway.
		if car.get("offset",0.)>0. and (car.position.y-MOUTH.y)*car.direction>10.:
			var correction=minf(car.offset,step*.3)
			step-=correction
			car.offset-=correction
		var next_y:float=car.position.y+step*car.direction
		if next_y<Extent.STREET_Z_MIN and stop!=null and car.direction<0:
			# Re-enter at the far edge only when the previous group is clear.
			# A queue must not collapse subsequent through-traffic gaps.
			var headway=car.get("headway",HEADWAY)
			if cars.any(func(other):return other.direction<0 and other.position.y>Extent.STREET_Z_MAX-headway):
				car.position.y=float(Extent.STREET_Z_MIN)
				continue
		if next_y>=Extent.STREET_Z_MAX or next_y<Extent.STREET_Z_MIN:
			# Reuse the eight actors. Change the model only off the end of the street.
			car.style=posmod(car.get("style",0)-COUNT*car.direction,Neighborhood.Cars.FLEET.size())
			road_sheets.erase(car.color)
			car.color=Neighborhood.Cars.paint(car.style)
		car.position.y=Extent.STREET_Z_MIN+fposmod(next_y-Extent.STREET_Z_MIN,Extent.STREET_Z_MAX-Extent.STREET_Z_MIN)

func _notification(what:int):
	if what==NOTIFICATION_PREDELETE and turn_loader!=null:
		turn_loader.wait_to_finish()

# One maneuver at a time. The worker only returns a texture, never touches
# the scene, and is joined even if the visitor leaves during a load.
func _prepare_turn(key:String,departing:bool):
	if key!=turn_key or departing!=turn_departing:
		turn_departing=departing
		if turn_loader!=null:
			turn_loader.wait_to_finish()
			turn_loader=null
		turn_page=null
		turn_key=key
		if key.is_empty():return
		if not OS.has_feature("web"):
			turn_loader=Thread.new()
			if turn_loader.start(Neighborhood.Cars.turn_sheet.bind(key,departing))==OK:return
			turn_loader=null
		turn_page=Neighborhood.Cars.turn_sheet(key,departing)
	elif turn_loader!=null and not turn_loader.is_alive():
		turn_page=turn_loader.wait_to_finish()
		# The joined thread also holds its return value.
		turn_loader=null

func parking_cars(visits:Array)->Array:
	var entries=Neighborhood.parking_cars(visits)
	if entries.is_empty() and visit_sheets.is_empty():return entries
	var active:Dictionary={}
	var turning := ""
	var departing := false
	for entry in entries:
		var key=entry.color
		active[key]=visit_sheets[key] if visit_sheets.has(key) else Neighborhood.Cars.road_sheet(key)
		# Start before the first rounded corner, excluding occupied bays.
		var distance=absf(entry.position.y-Parking.AISLE_Z)
		# A second driver may already be waiting in a bay. Never let
		# a queued departure evict the active driver's turn sheet.
		var out_of_bay=entry.position.x<Parking.STEER_X or entry.position.y>Parking.BAY_Z
		var leaving=entry.departing and out_of_bay and distance<Parking.STEER_X-Parking.FAR_END.x+.65
		if leaving or (entry.arriving and distance<Parking.AISLE_Z-Parking.BAY_Z):
			turning=key
			departing=entry.departing
	_prepare_turn(turning,departing)
	visit_sheets=active
	return entries

func draw(a,stop=null,parking:Array=[]):
	if stop!=null:stop.draw(a)
	# The camera looks across the near lane. Fixed lane order prevents
	# a passing car from swapping depth with the bus at centre alignment.
	for direction in [-1,1]:
		if direction>0:
			for entry in parking:
				if on_far_lane(entry):
					Neighborhood.draw_oriented_car(a,entry.position,entry.heading,entry.color,entry.travel)
		for car in cars:
			if car.direction!=direction:continue
			# The car renderer owns conservative projected-footprint culling. A fixed
			# anchor box clips edge-visible bodywork, especially at detail zoom.
			if not road_sheets.has(car.color):
				road_sheets[car.color]=Neighborhood.Cars.road_sheet(car.color)
			Neighborhood.draw_car(a,car.position,car.direction,car.color,Vector2.ZERO,car.position.y*car.direction)

static func on_far_lane(entry:Dictionary)->bool:
	return entry.position.x<(Neighborhood.ROAD_LEFT+Neighborhood.ROAD_RIGHT)*.5

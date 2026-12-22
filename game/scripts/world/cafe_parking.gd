extends RefCounted
## Fixed four-bay upgrade. Real trips share the existing arrival clock and IDs.
const FORMAT="little_leaf.parking.v1"
const PRICE=50000 # New purchases; historical paid_cost remains authoritative.
const CAPACITY=4
const BAY_X=[2.2,6.6,11.,15.4]
const BAY_Z=-11.85
const AISLE_Z=-5.85
const PATH_Z=-15.8
# Outside the first bay nose sweep, even when backing out at full lock.
const CROSS_X=-1.30
const CURB=2.95
# Half-diagonal of the largest chassis plus pedestrian clearance.
const CLEARANCE=3.45
const REAR_AXLE=1.04
const REVERSE_RADIUS=2.19
const REVERSE_STRAIGHT=AISLE_Z-BAY_Z-REAR_AXLE-REVERSE_RADIUS
const REVERSE_LENGTH=REVERSE_STRAIGHT+PI*.5*REVERSE_RADIUS
const SHIFT=.15
const REVERSE_SCALE=REVERSE_LENGTH/(AISLE_Z-BAY_Z-SHIFT)
const FORWARD_OFFSET=REVERSE_RADIUS-REAR_AXLE
const PULL_OUT=2.6
const YIELD_X=Vector2(2.2,0.).x # stop on the lot side of the pedestrian crossing
const Footprint=preload("res://scripts/gameplay/cafe_footprint.gd")
const HANDOFF=Vector2(-2.76,-Footprint.WALL_ROW-.5)
const OLD_HANDOFF=Vector2(-2.76,-.26)
const CAR_START=Vector2(-5.05,-82.0)
const CAR_END=Vector2(-5.05,82.0)
const FAR_END=Vector2(-10.14,-82.)
const CAR_SPEED=2.8 # Shared street cruise, in cells per second.
const AISLE_SPEED=1.6
const BAY_SPEED=1.2
const TURN_RADIUS=2.3
# Both exits ease into the turn across the crossing. The far turn sweeps across
# the near lane on one wider arc instead of cutting a second corner.
const STEER_X=-1.52
const ARC_EASE=2.-PI*.5

static func exit_progress(p:Vector2,lane:Vector2)->float:
	var run=STEER_X-p.x+absf(p.y-AISLE_Z)
	return clampf(run/(2.*(STEER_X-lane.x)),0.,1.)

static func exit_angle(t:float)->float:
	return t*PI*.5+ARC_EASE*t*(1.-t)*(1.-2.*t)

const PENDING=["car_arriving","walking_in","queued"]
const PHASES=["car_arriving","walking_in","queued","dining","walking_return","car_departing"]

static func bay_point(bay:int)->Vector2:return Vector2(BAY_X[bay],BAY_Z)
static func door_point(bay:int,legacy:=false)->Vector2:
	return bay_point(bay)+Vector2(.82 if legacy else 2.06,0)
static func car_route(bay:int,departing:=false,far_lane:=false)->Array:
	var aisle=Vector2(BAY_X[bay],AISLE_Z)
	if not departing:return [Vector2(CAR_START.x,AISLE_Z),aisle,bay_point(bay)]
	var exit=FAR_END if far_lane else CAR_END
	return [aisle,Vector2(exit.x,AISLE_Z),exit]
static func inward_route(bay:int,handoff:Vector2=HANDOFF,legacy:=false)->Array:
	var path=AISLE_Z if legacy else PATH_Z
	var link=.34 if legacy else CROSS_X
	return [Vector2(door_point(bay,legacy).x,path),Vector2(link,path),Vector2(link,handoff.y),handoff]
static func return_route(bay:int,origin:Vector2,handoff:Vector2=HANDOFF,legacy:=false)->Array:
	var route=inward_route(bay,handoff,legacy)
	route.reverse()
	return [Vector2(handoff.x,origin.y)]+route+[door_point(bay,legacy)]

static func _approach_speed(distance:float)->float:
	return lerpf(AISLE_SPEED,CAR_SPEED,smoothstep(TURN_RADIUS,7.,distance))

# Decide only at the curb. A walker already on the stripes keeps moving.
# Bound the earliest front bumper arrival in this walker's lane. The last
# stretch into the bend is slower than street speed, even for a distant car.
static func crossing_busy(visits:Array,lane:float,speed:float)->bool:
	var clear_time=(CURB+1.2)/speed+.16
	for v in visits:
		var p:Vector2=v.car_position
		if v.phase=="car_arriving":
			if p.x>lane+CLEARANCE:continue
			var approach=maxf(0.,AISLE_Z-p.y)
			var bend=minf(approach,3.5)
			var eta=(approach-bend)/CAR_SPEED+bend/_approach_speed(bend)
			eta+=maxf(0.,lane-p.x-CLEARANCE)/AISLE_SPEED
			if eta<=clear_time:return true
		elif v.phase=="car_departing":
			if p.x<lane-CLEARANCE:continue
			# A reversing car first backs away from the crossing. No
			# reservation while the driver walks back from the cafe.
			var run=BAY_X[v.bay]-p.x
			var offset=FORWARD_OFFSET*maxf(0.,1.-run/PULL_OUT)
			# Use the street limit beyond the yield line so pedestrians
			# never count on the old slow aisle speed during launch.
			var approach=maxf(0.,p.x+offset-lane-CLEARANCE)
			var aisle=minf(approach,maxf(0.,p.x-YIELD_X))
			var eta=aisle/AISLE_SPEED+(approach-aisle)/CAR_SPEED
			if v.car_index==0:
				var left=maxf(0.,AISLE_Z-p.y-SHIFT)*REVERSE_SCALE
				# Brake ramp, change of direction and initial pull-away.
				eta+=(left+minf(.35,left))/BAY_SPEED
				eta+=.25*clampf((AISLE_Z-p.y)/SHIFT,0.,1.)
			if run<.4:eta+=.4-run
			eta+=float(v.get("exit_wait",0.))
			if eta<=clear_time:return true
	return false

static func curb_step(p:Vector2,heading:Vector2,step:float,visits:Array,speed:float)->float:
	if visits.is_empty() or p.x>0. or p.x< -3. or absf(heading.y)<.99:return step
	var remaining=(AISLE_Z-p.y)*heading.y-CURB
	if remaining<-.0001 or remaining>step:return step
	return maxf(0.,remaining) if crossing_busy(visits,p.x,speed) else step

static func find(model,id:int)->Dictionary:
	for visit in model.parking_visits:
		if int(visit.id)==id:return visit
	return {}
static func reserved_slots(model)->Dictionary:
	var slots={}
	for visit in model.parking_visits:
		if visit.phase in ["car_arriving","walking_in"]:slots[int(visit.slot)]=true
	return slots
static func pending_count(model)->int:return reserved_slots(model).size()
static func reserve(model)->bool:
	if not model.parking_owned or model.parking_visits.size()>=CAPACITY or model.outside_queue.size()+pending_count(model)>=model.OutsideQueue.CAPACITY:return false
	# One throat/aisle maneuver at a time; never stack waiting cars at origin.
	for visit in model.parking_visits:
		if visit.car_position.distance_to(CAR_START)<5.45:return false
	var bays={};var slots=reserved_slots(model)
	for visit in model.parking_visits:bays[int(visit.bay)]=true
	for visitor in model.outside_queue:slots[int(visitor.slot)]=true
	var bay=0;var slot=0
	while bays.has(bay):bay+=1
	while slots.has(slot):slot+=1
	model.parking_visits.append({"id":model._next_customer_id,"bay":bay,"slot":slot,"phase":"car_arriving","cancelled":false,"car_position":CAR_START,"car_heading":Vector2.DOWN,"car_route":car_route(bay),"car_index":0,"walk_origin":door_point(bay),"walk_position":door_point(bay),"walk_heading":Vector2.UP,"walk_route":inward_route(bay),"walk_index":0})
	model._next_customer_id+=1
	return true
static func visual_walkers(model)->Array:
	var actors=[]
	for visit in model.parking_visits:
		if visit.phase not in ["walking_in","walking_return"]:continue
		actors.append({"id":visit.id,"x":visit.walk_position.x,"z":visit.walk_position.y,"heading":visit.walk_heading,"phase":"parking_walk","seated":false,"waiting":false,"table_id":-1,"chair_id":-1,"parking_visit":true})
	return actors
static func _move(visit:Dictionary,prefix:String,budget:float):
	var position:Vector2=visit[prefix+"position"];var route:Array=visit[prefix+"route"];var index=int(visit[prefix+"index"])
	while budget>.000001 and index<route.size():
		var difference:Vector2=route[index]-position;var distance=difference.length()
		if distance<.000001:index+=1;continue
		visit[prefix+"heading"]=difference/distance
		var step=minf(distance,budget);position+=visit[prefix+"heading"]*step;budget-=step
		if step+.000001>=distance:position=route[index];index+=1
	visit[prefix+"position"]=position;visit[prefix+"index"]=index
# Derive pace from the route so loading mid-turn needs no velocity state.
# Accelerate from the stop line. Keep the tighter turn below 60 degrees
# per second and reach street speed as the wheels straighten.
const LAUNCH_DISTANCE=1.5
static func _departure_speed(p:Vector2,lane:Vector2,run:float,dt:float)->float:
	var radius=STEER_X-lane.x
	var bend_speed=minf(2.52,radius*1.0)
	var scale=1.+FORWARD_OFFSET/PULL_OUT if run<PULL_OUT else 1.
	var u=clampf((YIELD_X-p.x)*scale/LAUNCH_DISTANCE,0.,1.)
	if u<1.:
		# Cubic squared speed over ground distance. Its slope gives
		# gentle initial acceleration, a stronger middle and zero at cruise.
		var speed=bend_speed*sqrt(u*(.5+u*(2.-1.5*u)))
		var acceleration=.5*bend_speed*bend_speed/LAUNCH_DISTANCE*(1.-u)*(.5+4.5*u)
		return minf(bend_speed,speed+.5*acceleration*dt)/scale
	var along=absf(p.y-AISLE_Z)
	var accelerate_from=0. if lane==FAR_END else radius
	return lerpf(bend_speed,CAR_SPEED,smoothstep(accelerate_from,radius+1.5,along))/scale

static func _drive(visit:Dictionary,delta:float,gap_check:=Callable()):
	var arriving=visit.phase=="car_arriving"
	while delta>0. and not _settled(visit,"car_"):
		var p:Vector2=visit.car_position
		var segment=visit.car_index if arriving else 2-visit.car_index
		var dt=minf(delta,.1)
		var speed:float
		if not arriving and segment<2 and p.x<=YIELD_X:
			speed=_departure_speed(p,visit.car_route[2],BAY_X[visit.bay]-p.x,dt)
		elif segment==0:
			speed=_approach_speed(absf(p.y-AISLE_Z))
		elif segment==1:
			speed=lerpf(BAY_SPEED,AISLE_SPEED,smoothstep(TURN_RADIUS,4.,absf(p.x-BAY_X[visit.bay])))
			if not arriving:
				var run=BAY_X[visit.bay]-p.x
				if run<PULL_OUT:
					var scale=1.+FORWARD_OFFSET/PULL_OUT
					speed*=sqrt(clampf(run*scale/.65,.01,1.))/scale
		elif not arriving:
			# Use the saved cardinal route as a distance clock. Brake to
			# rest, then spend a quarter second stationary changing gear.
			var left=AISLE_Z-p.y-SHIFT
			if left<=0.:
				speed=SHIFT/.25
			else:
				var ramp=minf(left,p.y-BAY_Z)*REVERSE_SCALE
				speed=1.16/REVERSE_SCALE*sqrt(clampf(ramp/.7,.01,1.))
		else:
			# Ease to a stop in the bay.
			speed=BAY_SPEED*sqrt(clampf(absf(p.y-BAY_Z)/.7,.01,1.))
		var distance=speed*dt
		if not arriving and segment==2:
			# End the gear change exactly on the aisle, even in the first bay.
			distance=minf(distance,AISLE_Z-p.y)
		if not arriving and segment==1:
			# A fixed yield point keeps a waiting vehicle out of both lanes.
			# Encode the braking and launch ramps in the route itself.
			var remaining=p.x-YIELD_X
			if remaining==0.:
				# Keep the crossing open during a known gap wait. Honor that
				# time even after a save/reload, then reassess both lanes.
				var wait=maxf(0.,float(visit.get("exit_wait",0.))-dt)
				if wait<=0. and gap_check.is_valid():wait=gap_check.call(visit)
				if wait>0.:
					visit.exit_wait=wait
					return
				visit.erase("exit_wait")
			if remaining>0.:distance=minf(distance,AISLE_SPEED*sqrt(clampf(remaining/.65,.01,1.))*dt)
			if remaining>0. and distance>=remaining:
				visit.car_position.x=YIELD_X
				return
		if not arriving and segment<2 and p.x<STEER_X:
			# Convert ground speed into route progress. The arc is shorter
			# than the two saved legs, especially around their junction.
			var t=exit_progress(p,visit.car_route[2])
			distance/=1.-3.*ARC_EASE*t*(1.-t)
		_move(visit,"car_",distance)
		delta-=dt

static func _walk(visit:Dictionary,step:float,visits:Array,speed:float):
	if not _settled(visit,"walk_"):
		var p:Vector2=visit.walk_position
		var heading=p.direction_to(visit.walk_route[visit.walk_index])
		_move(visit,"walk_",curb_step(p,heading,step,visits,speed))
static func _settled(visit:Dictionary,prefix:String)->bool:return int(visit[prefix+"index"])==visit[prefix+"route"].size()
static func _drive_out(visit:Dictionary):
	visit.phase="car_departing";visit.slot=-1
	# Parking arrivals use even guest IDs. Alternate the destination
	# independently of which bay happens to be free, including after reload.
	visit.car_route=car_route(int(visit.bay),true,(int(visit.id)>>1)%2==1);visit.car_index=0
static func start_return(model,id:int,position:Vector2)->bool:
	var visit=find(model,id)
	if visit.is_empty() or visit.phase in ["walking_return","car_departing"]:return false
	visit.phase="walking_return";visit.slot=-1
	visit.walk_origin=position;visit.walk_position=position;visit.walk_route=return_route(int(visit.bay),position);visit.walk_index=0
	return true
static func return_queued(model,visitor:Dictionary)->bool:
	if find(model,int(visitor.id)).is_empty():return false
	start_return(model,int(visitor.id),Vector2(float(visitor.x),float(visitor.z)))
	model.outside_queue.erase(visitor)
	return true
static func admitted(model,guest:Dictionary):
	var visit=find(model,int(guest.id))
	if visit.is_empty():return
	visit.phase="dining";visit.slot=-1;guest["parking_visit"]=true
static func close(model):
	for visit in model.parking_visits:
		if visit.phase in ["car_arriving","walking_in"]:visit.cancelled=true
	for visitor in model.outside_queue.duplicate():return_queued(model,visitor)
static func _handoff(model,visit:Dictionary):
	if not visit.cancelled and model.admit_from_sidewalk(int(visit.id),visit.walk_position,float(CAR_START.y),visit.walk_heading):return
	start_return(model,int(visit.id),visit.walk_position)
static func _driving(visit:Dictionary)->bool:
	if visit.phase not in ["car_arriving","car_departing"]:return false
	var origin=CAR_START if visit.phase=="car_arriving" else bay_point(int(visit.bay))
	return int(visit.car_index)>0 or visit.car_position!=origin
static func advance(model,delta:float,gap_check:=Callable()):
	var moving_id=-1
	# A maneuver already in progress keeps the throat, even if an older diner
	# finishes walking back while that car is moving. No mid-route preemption.
	for visit in model.parking_visits:
		if _driving(visit):moving_id=int(visit.id);break
	for visit in model.parking_visits:
		if moving_id<0 and visit.phase in ["car_arriving","car_departing"]:moving_id=int(visit.id)
	var retired=[]
	for visit in model.parking_visits:
		if not model.operating_open and visit.phase in ["car_arriving","walking_in"]:visit.cancelled=true
		match visit.phase:
			"car_arriving","car_departing":
				if int(visit.id)!=moving_id:continue
				_drive(visit,delta,gap_check)
				if not _settled(visit,"car_"):continue
				if visit.phase=="car_departing":retired.append(visit)
				elif visit.cancelled:_drive_out(visit)
				else:visit.phase="walking_in"
			"walking_in":
				_walk(visit,model.WALK_SPEED*delta,model.parking_visits,model.WALK_SPEED)
				if _settled(visit,"walk_"):_handoff(model,visit)
			"walking_return":
				_walk(visit,model.WALK_SPEED*delta,model.parking_visits,model.WALK_SPEED)
				if _settled(visit,"walk_"):_drive_out(visit)
	for visit in retired:model.parking_visits.erase(visit)

static func _on_route(point:Vector2,origin:Vector2,route:Array,index:int)->bool:
	if index==route.size():return point.distance_to(route[-1])<.0001
	var start=origin if index==0 else route[index-1]
	var end:Vector2=route[index]
	return absf(point.distance_to(start)+point.distance_to(end)-start.distance_to(end))<.0001
# Before the street enlargement a different centre, path and far lane
# were stored. Accept only the exact former routes and preserve progress.
static func _upgrade_small_bays(v:Dictionary,bay:int):
	var x:float=[1.3,4.2,7.1,10.0][bay]
	var old=Vector2(x,-7.15)
	var outgoing=v.phase=="car_departing"
	var far=outgoing and v.car_route.back()==Vector2(-7.35,-82.)
	var lane=Vector2(-7.35,-82.) if far else Vector2(-4.65,82.)
	var old_start=old if outgoing else Vector2(-4.65,-82.)
	var drive=[Vector2(x,-4.8),Vector2(lane.x,-4.8),lane] if outgoing else [Vector2(-4.65,-4.8),Vector2(x,-4.8),old]
	if v.car_route!=drive or not _on_route(v.car_position,old_start,drive,v.car_index):return
	var returning=v.phase=="walking_return" or (outgoing and v.walk_route.size()==6)
	for legacy in [false,true]:
		for link in [HANDOFF,OLD_HANDOFF]:
			if not legacy and link!=HANDOFF:continue
			var door=old+Vector2(.82 if legacy else 1.32,0)
			if not returning and v.walk_origin!=door:continue
			var path=-4.8 if legacy else -9.3
			var cross=.34 if legacy else -.5
			var walk=[Vector2(door.x,path),Vector2(cross,path),Vector2(cross,link.y),link]
			if returning:
				walk.reverse()
				walk=[Vector2(link.x,v.walk_origin.y)]+walk+[door]
			if v.walk_route!=walk or v.walk_index>walk.size() or not _on_route(v.walk_position,v.walk_origin,walk,v.walk_index):continue
			var start=bay_point(bay) if outgoing else CAR_START
			var dest=car_route(bay,outgoing,far)
			v.car_position=_map_segment(v.car_position,v.car_index,[old_start]+drive,[start]+dest)
			v.car_route=dest
			if v.has("exit_wait"):v.car_position.x=YIELD_X
			var origin=v.walk_origin if returning else door_point(bay)
			dest=return_route(bay,origin) if returning else inward_route(bay)
			v.walk_position=_map_segment(v.walk_position,v.walk_index,[v.walk_origin]+walk,[origin]+dest)
			v.walk_origin=origin
			v.walk_route=dest
			return

static func _map_segment(p:Vector2,i:int,old:Array,new_path:Array)->Vector2:
	if i+1>=old.size():return new_path[-1]
	var t=p.distance_to(old[i])/maxf(.00001,old[i].distance_to(old[i+1]))
	return new_path[i].lerp(new_path[i+1],clampf(t,0.,1.))

static func validate(raw,customers:Array,queue:Array,next_id:int,open:bool)->Dictionary:
	var codec=preload("res://scripts/persistence/cafe_runtime_codec.gd").new()
	var data=codec.decode(raw)
	if codec.error!="" or not data is Dictionary or not data.get("format") is String or data.get("format")!=FORMAT or not data.get("owned") is bool or not codec._integer(data.get("paid_cost"),0,1000000000) or not data.get("visits") is Array:return {"ok":false,"error":"Invalid parking format"}
	if (data.owned and data.paid_cost<=0) or (not data.owned and (data.paid_cost!=0 or not data.visits.is_empty())) or data.visits.size()>CAPACITY:return {"ok":false,"error":"Invalid parking ownership or capacity"}
	var ids={};var bays={};var slots={};var guests={};var visitors={}
	for guest in customers:
		if guest.has("parking_visit") and (not guest.parking_visit is bool or not guest.parking_visit):return {"ok":false,"error":"Invalid parking guest marker"}
		guests[int(guest.id)]=guest
	for visitor in queue:visitors[int(visitor.id)]=visitor;slots[int(visitor.slot)]=int(visitor.id)
	var pending=0;var driving=0
	for visit in data.visits:
		if not visit is Dictionary:return {"ok":false,"error":"Invalid parking visit"}
		for key in ["id","bay","slot","phase","cancelled","car_position","car_heading","car_route","car_index","walk_origin","walk_position","walk_heading","walk_route","walk_index"]:
			if not visit.has(key):return {"ok":false,"error":"Incomplete parking visit"}
		if not codec._integer(visit.id,1,next_id-1) or ids.has(int(visit.id)) or not codec._integer(visit.bay,0,CAPACITY-1) or bays.has(int(visit.bay)) or visit.phase not in PHASES or not visit.cancelled is bool:return {"ok":false,"error":"Invalid parking identity/bay/phase"}
		if not codec._integer(visit.slot,-1,model_queue_capacity()-1) or not visit.car_route is Array or not visit.walk_route is Array:return {"ok":false,"error":"Invalid parking slot or route type"}
		if visit.has("exit_wait"):
			var wait=visit.exit_wait
			if not (wait is float or wait is int) or not is_finite(wait) or wait<0. or wait>6. or visit.phase!="car_departing" or visit.car_index!=1 or not visit.car_position is Vector2 or visit.car_position.x not in [Vector2(1.3,0.).x,YIELD_X]:return {"ok":false,"error":"Invalid driveway wait"}
		for point in visit.car_route+visit.walk_route:
			if not point is Vector2 or not point.is_finite():return {"ok":false,"error":"Invalid parking route point"}
		var id=int(visit.id);var bay=int(visit.bay)
		ids[id]=visit;bays[bay]=true
		for key in ["car_position","car_heading","walk_origin","walk_position","walk_heading"]:
			if not visit[key] is Vector2 or not visit[key].is_finite():return {"ok":false,"error":"Invalid parking coordinate"}
		for key in ["car_heading","walk_heading"]:
			if visit[key] not in [Vector2.UP,Vector2.DOWN,Vector2.LEFT,Vector2.RIGHT]:return {"ok":false,"error":"Invalid parking heading"}
		if not codec._integer(visit.car_index,0,3) or not codec._integer(visit.walk_index,0,6):return {"ok":false,"error":"Invalid parking route index"}
		if visit.car_route.size()==3:_upgrade_small_bays(visit,bay)
		if visit.has("exit_wait") and visit.car_position.x!=YIELD_X:return {"ok":false,"error":"Invalid wait point"}
		# Validate old saves against their exact original polyline before
		# projecting the same segment and fractional progress onto the path.
		var handoff=HANDOFF
		var legacy=false
		for old in [HANDOFF,OLD_HANDOFF]:
			if visit.walk_route==inward_route(bay,old,true) or visit.walk_route==return_route(bay,visit.walk_origin,old,true):
				handoff=old
				legacy=true
				break
		var cancelled_before_exit=visit.phase=="car_departing" and visit.cancelled and visit.walk_route==inward_route(bay,handoff,legacy) and int(visit.walk_index)==0 and visit.walk_position==door_point(bay,legacy)
		var returning=visit.phase=="walking_return" or (visit.phase=="car_departing" and not cancelled_before_exit)
		if returning:
			if not codec._number(visit.walk_origin.x,HANDOFF.x,-.85) or not codec._number(visit.walk_origin.y,-2.5,28):return {"ok":false,"error":"Invalid parking return origin"}
		elif visit.walk_origin!=door_point(bay,legacy):return {"ok":false,"error":"Invalid parking walk origin"}
		var expected_walk=return_route(bay,visit.walk_origin,handoff,legacy) if returning else inward_route(bay,handoff,legacy)
		var departing=visit.phase=="car_departing"
		if (visit.car_route!=car_route(bay,departing) and not (departing and visit.car_route==car_route(bay,true,true))) or visit.walk_route!=expected_walk or not codec._integer(visit.car_index,0,3) or not codec._integer(visit.walk_index,0,expected_walk.size()):return {"ok":false,"error":"Invalid parking route"}
		if not _on_route(visit.car_position,bay_point(bay) if departing else CAR_START,visit.car_route,int(visit.car_index)) or not _on_route(visit.walk_position,visit.walk_origin,visit.walk_route,int(visit.walk_index)):return {"ok":false,"error":"Parking actor is off route"}
		if visit.phase not in ["car_arriving","car_departing"] and (visit.car_position!=bay_point(bay) or int(visit.car_index)!=3):return {"ok":false,"error":"Driver left an unparked car"}
		if visit.phase=="car_arriving" and (visit.walk_position!=door_point(bay,legacy) or int(visit.walk_index)!=0):return {"ok":false,"error":"Driver exists before parking"}
		if visit.phase=="car_departing" and not cancelled_before_exit and not _settled(visit,"walk_"):return {"ok":false,"error":"Car departed before driver boarded"}
		if legacy:
			var i=int(visit.walk_index)
			var old_start:Vector2=visit.walk_origin if i==0 else expected_walk[i-1]
			var progress=0.
			if i<expected_walk.size():
				progress=old_start.distance_to(visit.walk_position)/maxf(.0001,old_start.distance_to(expected_walk[i]))
			if not returning:visit.walk_origin=door_point(bay)
			visit.walk_route=return_route(bay,visit.walk_origin) if returning else inward_route(bay)
			var start:Vector2=visit.walk_origin if i==0 else visit.walk_route[i-1]
			visit.walk_position=start if i==expected_walk.size() else start.lerp(visit.walk_route[i],clampf(progress,0.,1.))
		if visit.phase=="dining" and visit.cancelled:return {"ok":false,"error":"Cancelled parking request owns dining"}
		if _driving(visit):driving+=1
		if driving>1:return {"ok":false,"error":"Multiple cars own parking maneuver"}
		if visit.phase in ["queued","dining"] and not _settled(visit,"walk_"):return {"ok":false,"error":"Driver has not reached pavement"}
		if visit.phase in PENDING:
			if not codec._integer(visit.slot,0,model_queue_capacity()-1):return {"ok":false,"error":"Invalid reserved queue slot"}
			if slots.has(int(visit.slot)) and int(slots[int(visit.slot)])!=id:return {"ok":false,"error":"Duplicate reserved queue slot"}
			slots[int(visit.slot)]=id
			if visit.phase!="queued":pending+=1
		elif visit.slot!=-1:return {"ok":false,"error":"Finished request retains queue slot"}
		if not open and visit.phase in ["car_arriving","walking_in"] and not visit.cancelled:return {"ok":false,"error":"Closed cafe has uncancelled parking arrival"}
		if visit.phase=="queued":
			if not visitors.has(id) or visitors[id].phase!="outside_queue" or int(visitors[id].slot)!=int(visit.slot) or guests.has(id) or visit.cancelled:return {"ok":false,"error":"Parking queue ownership mismatch"}
			if visitors[id].origin_z!=-82.0 or float(visitors[id].z)<HANDOFF.y-.00001:return {"ok":false,"error":"Parking queue guest predates pavement handoff"}
		elif visitors.has(id):return {"ok":false,"error":"Duplicate parking pedestrian"}
		if visit.phase=="dining":
			if not guests.has(id) or guests[id].phase in ["dirty","cleaning"] or guests[id].get("parking_visit",false)!=true:return {"ok":false,"error":"Parking dining ownership mismatch"}
		elif guests.has(id) and (visit.phase not in ["walking_return","car_departing"] or guests[id].phase not in ["dirty","cleaning"] or guests[id].get("parking_visit",false)!=true):return {"ok":false,"error":"Duplicate parking guest"}
	if queue.size()+pending>model_queue_capacity():return {"ok":false,"error":"Parking requests exceed outside capacity"}
	for guest in customers:
		if guest.has("parking_visit"):
			if guest.parking_visit!=true or (guest.phase not in ["dirty","cleaning"] and (not ids.has(int(guest.id)) or ids[int(guest.id)].phase!="dining")):return {"ok":false,"error":"Orphan parking guest"}
	return {"ok":true,"state":data}
static func model_queue_capacity()->int:return 6
static func empty_state()->Dictionary:return {"format":FORMAT,"owned":false,"paid_cost":0,"visits":[]}

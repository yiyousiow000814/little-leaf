extends RefCounted
## Pavement movement before seat admission. The historical save key keeps
## its old name so visits from older saves can finish their walk.
const CAPACITY=6
const WAIT_SECONDS=90.0
const LANE_X=-1.6
const HEAD_Z=7.5
const SPACING=1.1
const STREET_X=-2.76
const END=82.0
const FORMAT="little_leaf.outside_queue.v1"
const APPROACH="outside_approach"
const PASSING="outside_passing"
const STOREFRONT_Z=5.5
# Entrants and departing diners use separate lanes at -2.76 and -1.25.
# Walk-by traffic keeps opposite directions apart on the same pavement.
# Leave a clearance of .6875 cells between the walk-by lanes and the exit at -1.25.
const SOUTHBOUND_X=-2.625
const NORTHBOUND_X=-1.9375
const OLD_SOUTHBOUND_X=-2.25
const OLD_NORTHBOUND_X=-1.55
const STOREFRONT_HEADWAY_SECONDS=16.0

static func target(slot:int)->Vector2:return Vector2(LANE_X,HEAD_Z+slot*SPACING)

static func approach_route(origin_z:float,legacy:=false)->Array:
	var lane=SOUTHBOUND_X if origin_z>0.0 else NORTHBOUND_X
	if legacy:lane=OLD_SOUTHBOUND_X if origin_z>0.0 else OLD_NORTHBOUND_X
	return [Vector2(lane,STOREFRONT_Z),Vector2(lane,-origin_z)]

static func schedule_approach(model):
	# Space storefront crossings rather than filling all six moving slots
	# in the first seconds. The two street origins are different distances away.
	var origin:float=model._arrival_start_position().y
	if not model.outside_queue.is_empty():
		var prior:Dictionary=model.outside_queue[-1]
		var previous_eta=absf(float(prior.origin_z)-STOREFRONT_Z)-absf(float(prior.z)-float(prior.origin_z))
		if absf(origin-STOREFRONT_Z)-previous_eta<model.WALK_SPEED*STOREFRONT_HEADWAY_SECONDS:return
	approach(model)

static func approaching_before_new_walk(model)->bool:
	var from_start=absf(float(model._arrival_start_position().y)-STOREFRONT_Z)
	for visitor in model.outside_queue:
		if visitor.phase==APPROACH and absf(float(visitor.z)-STOREFRONT_Z)<from_start:
			return true
	return false

static func approach(model)->bool:
	if model.outside_queue.size()+model.Parking.pending_count(model)>=CAPACITY:return false
	var slots=model.Parking.reserved_slots(model)
	for visitor in model.outside_queue:slots[int(visitor.slot)]=true
	var slot=0
	while slots.has(slot):slot+=1
	var origin_z:float=model._arrival_start_position().y
	var route=approach_route(origin_z)
	model.outside_queue.append({"id":model._next_customer_id,"slot":slot,"phase":APPROACH,"x":route[0].x,"z":origin_z,"heading":Vector2.UP if origin_z>0.0 else Vector2.DOWN,"origin_z":origin_z,"wait_seconds":0.0,"route":route,"route_index":0,"seated":false,"waiting":false,"table_id":-1,"chair_id":-1})
	model._next_customer_id+=1
	return true

static func cancel(visitor):
	if visitor.phase==APPROACH:visitor.phase=PASSING

static func resume_legacy_departures(model):
	for visitor in model.outside_queue.duplicate():
		if visitor.phase!="outside_queue" or model.Parking.return_queued(model,visitor):continue
		# Keep the original identity and position, then move out of the old line.
		visitor.phase="outside_return";visitor.waiting=false;visitor.wait_seconds=0.0
		visitor.route=[Vector2(STREET_X,float(visitor.z)),Vector2(STREET_X,-float(visitor.origin_z))]
		visitor.route_index=0

static func settled(visitor)->bool:return int(visitor.route_index)>=visitor.route.size()

static func advance(model,delta:float):
	var retired=[]
	var busy=model.Parking.crossing_busy(model.parking_visits)
	for visitor in model.outside_queue:
		if not model.operating_open:cancel(visitor)
		var position=Vector2(float(visitor.x),float(visitor.z))
		var budget=model.WALK_SPEED*delta
		while budget>.000001:
			if settled(visitor):
				retired.append(visitor);break
			if visitor.phase==APPROACH and int(visitor.route_index)==1:
				if model.admit_from_sidewalk(int(visitor.id),position,float(visitor.origin_z),visitor.heading):
					retired.append(visitor);break
				visitor.phase=PASSING
			var destination:Vector2=visitor.route[int(visitor.route_index)]
			var distance=position.distance_to(destination)
			if distance<.000001:visitor.route_index+=1;continue
			visitor.heading=(destination-position)/distance
			var step=model.Parking.curb_step(position,visitor.heading,minf(distance,budget),busy)
			if step<=.000001:break
			position+=visitor.heading*step;budget-=step
			if step+.000001>=distance:position=destination;visitor.route_index+=1
		visitor.x=position.x;visitor.z=position.y
	for visitor in retired:model.outside_queue.erase(visitor)

static func save_data(visitors:Array)->Dictionary:
	# Older readers can finish these exterior walks on their original street lane.
	# Their writer rebuilds the envelope, dropping the exact sidewalk resume data.
	var rows=[]
	var sidewalk={}
	for visitor in visitors:
		var row:Dictionary=visitor.duplicate()
		var key=str(int(row.id))
		if row.phase in [APPROACH,PASSING]:
			sidewalk[key]=[row.phase,row.route_index]
			row.origin_z=-float(row.origin_z)
			row.phase="outside_return";row.x=minf(float(row.x),LANE_X)
			row.route=[Vector2(STREET_X,float(row.z)),Vector2(STREET_X,float(row.origin_z))]
			row.route_index=0
		elif row.phase=="outside_return" and row.route[1].y!=row.origin_z:
			sidewalk[key]=["outside_return",row.origin_z]
			row.origin_z=row.route[1].y
		rows.append(row)
	var data={"format":FORMAT,"visitors":rows}
	if not sidewalk.is_empty():data["sidewalk"]=sidewalk
	return data

static func _restore_sidewalk(visitor:Dictionary,marker,codec)->bool:
	if not marker is Array or marker.size()!=2 or visitor.phase!="outside_return":return false
	if visitor.route[1]!=Vector2(STREET_X,float(visitor.origin_z)):return false
	var origin=-float(visitor.origin_z)
	if marker[0]=="outside_return":
		if marker[1]!=origin:return false
		visitor.origin_z=origin
		return true
	if marker[0] not in [APPROACH,PASSING] or not codec._integer(marker[1],0,2):return false
	# Older markers clamp the previous northbound lane to LANE_X.
	var route=approach_route(origin)
	if visitor.x!=route[0].x:route=approach_route(origin,true)
	if visitor.route_index!=0 or visitor.route[0]!=Vector2(STREET_X,float(visitor.z)) or visitor.x!=minf(route[0].x,LANE_X):return false
	visitor.phase=marker[0];visitor.route_index=int(marker[1]);visitor.origin_z=origin
	visitor.x=route[0].x;visitor.route=route
	return true

static func validate(raw,customers:Array,next_id:int)->Dictionary:
	var codec=preload("res://scripts/persistence/cafe_runtime_codec.gd").new()
	var decoded=codec.decode(raw)
	if codec.error!="" or not decoded is Dictionary or decoded.get("format")!=FORMAT or not decoded.get("visitors") is Array:return {"ok":false,"error":"Invalid outside queue format"}
	var visitors:Array=decoded.visitors
	if visitors.size()>CAPACITY:return {"ok":false,"error":"Outside queue exceeds capacity"}
	var sidewalk=decoded.get("sidewalk",{})
	if not sidewalk is Dictionary or sidewalk.size()>visitors.size():return {"ok":false,"error":"Invalid sidewalk resume data"}
	var ids={};var slots={};var previous=0
	for guest in customers:ids[int(guest.id)]=true
	for visitor in visitors:
		if not visitor is Dictionary:return {"ok":false,"error":"Invalid outside visitor"}
		for key in ["id","slot","phase","x","z","heading","origin_z","wait_seconds","route","route_index","seated","waiting","table_id","chair_id"]:
			if not visitor.has(key):return {"ok":false,"error":"Incomplete outside visitor"}
		if not codec._integer(visitor.id,1,next_id-1) or ids.has(int(visitor.id)) or int(visitor.id)<=previous or not codec._integer(visitor.slot,0,CAPACITY-1) or slots.has(int(visitor.slot)):return {"ok":false,"error":"Invalid outside visitor identity/slot"}
		ids[int(visitor.id)]=true;slots[int(visitor.slot)]=true;previous=int(visitor.id)
		if visitor.phase not in ["outside_queue",APPROACH,PASSING,"outside_return"] or visitor.seated!=false or not visitor.waiting is bool or visitor.table_id!=-1 or visitor.chair_id!=-1:return {"ok":false,"error":"Outside visitor owns interior state"}
		if not codec._number(visitor.x,STREET_X-.00001,OLD_NORTHBOUND_X+.00001) or not codec._number(visitor.z,-END,END) or not codec._number(visitor.wait_seconds,0,WAIT_SECONDS+.1) or not visitor.heading is Vector2 or not visitor.heading.is_finite() or visitor.heading.length()>1.001 or visitor.origin_z not in [-END,END]:return {"ok":false,"error":"Invalid outside visitor coordinates/clock"}
		if not visitor.route is Array or visitor.route.size()!=2 or not codec._integer(visitor.route_index,0,2):return {"ok":false,"error":"Invalid outside visitor route"}
		var key=str(int(visitor.id))
		if sidewalk.has(key):
			if not _restore_sidewalk(visitor,sidewalk[key],codec):return {"ok":false,"error":"Invalid sidewalk resume point"}
			sidewalk.erase(key)
		var point=Vector2(float(visitor.x),float(visitor.z))
		var index=int(visitor.route_index)
		var on_route=false
		if visitor.phase in [APPROACH,PASSING]:
			var route=approach_route(float(visitor.origin_z))
			if visitor.route!=route:route=approach_route(float(visitor.origin_z),true)
			if visitor.route!=route or visitor.waiting or visitor.wait_seconds!=0.0:
				return {"ok":false,"error":"Invalid sidewalk route"}
			if visitor.phase==APPROACH and index>0:
				# A slice can end at the decision point before admission is tried.
				on_route=index==1 and point.distance_to(route[0])<.00001
			elif index==2:on_route=point.distance_to(route[1])<.00001
			else:
				var start_z=float(visitor.origin_z) if index==0 else float(route[0].y)
				on_route=_on_lane(point,route[index],start_z)
		elif visitor.phase=="outside_queue":
			var destination=target(int(visitor.slot))
			if visitor.route!=[Vector2(STREET_X,destination.y),destination]:
				return {"ok":false,"error":"Invalid legacy outside approach"}
			if index==0:on_route=_on_lane(point,visitor.route[0],float(visitor.origin_z))
			elif index==1:on_route=absf(point.y-destination.y)<.00001 and point.x<=LANE_X+.00001
			else:on_route=point.distance_to(destination)<.00001
		else:
			var first=visitor.route[0]
			var last=visitor.route[1]
			if not first is Vector2 or absf(first.x-STREET_X)>.00001 or absf(first.y)>END or last not in [Vector2(STREET_X,float(visitor.origin_z)),Vector2(STREET_X,-float(visitor.origin_z))]:
				return {"ok":false,"error":"Invalid outside return"}
			if index==0:on_route=absf(point.y-first.y)<.00001 and point.x<=LANE_X+.00001
			elif index==1:on_route=_on_lane(point,last,first.y)
			else:on_route=point.distance_to(last)<.00001
		if not on_route:return {"ok":false,"error":"Outside visitor is off its route"}
	if not sidewalk.is_empty():return {"ok":false,"error":"Unknown sidewalk visitor"}
	return {"ok":true,"visitors":visitors}

static func _on_lane(point:Vector2,end:Vector2,start_z:float)->bool:
	return absf(point.x-end.x)<.00001 and point.y>=minf(start_z,end.y)-.00001 and point.y<=maxf(start_z,end.y)+.00001

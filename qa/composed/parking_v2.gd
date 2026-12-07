extends RefCounted
const Parking=preload("res://scripts/world/cafe_parking.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const FORMAT="little_leaf.parking.v2"
const MAX_MEMBERS=4
const ROOT_FIELDS=["format","owned","paid_cost","visits"]
const CAR_FIELDS=["id","bay","phase","car_position","car_heading","car_route","car_index","members"]
const MEMBER_FIELDS=["id","phase","slot","cancelled","walk_origin","walk_position","walk_heading","walk_route","walk_index"]
const MEMBER_PHASES=["reserved","walking_in","queued","reception","dining","walking_return","boarded"]
const CARDINAL=[Vector2.LEFT,Vector2.RIGHT,Vector2.UP,Vector2.DOWN]

static func reject(msg:String)->Dictionary:return {"ok":false,"error":msg}
static func shape(row:Variant,keys:Array)->bool:
	if not row is Dictionary or row.size()!=keys.size():return false
	for key in keys:
		if not row.has(key):return false
	return true
static func point(p:Variant)->bool:return p is Vector2 and p.is_finite()
static func walk_remaining(start:Vector2,route:Array,index:int,clear:Callable)->bool:
	for i in range(index,route.size()):
		if not point(route[i]) or not clear.call(start,route[i]):return false
		start=route[i]
	return true
static func garage_probe(car:Dictionary,bay:int)->Dictionary:
	var phase:String=car.phase
	var leaving:=phase=="car_departing"
	var arriving:=phase=="car_arriving"
	var gate:=Parking.door_point(bay)
	var origin:=Parking.HANDOFF if leaving else gate
	var walk:Array=Parking.return_route(bay,origin) if leaving else Parking.inward_route(bay)
	return {"id":car.id,"bay":bay,"phase":phase if arriving or leaving else "walking_in",
		"slot":-1 if leaving else bay,"cancelled":false,
		"car_position":car.car_position,"car_heading":car.car_heading,"car_route":car.car_route,"car_index":car.car_index,
		"walk_origin":origin,"walk_position":gate,"walk_heading":Vector2.DOWN,"walk_route":walk,"walk_index":walk.size() if leaving else 0}

# Read boundary only; customer and queue rows have already been strictly decoded by the stock readers.
# remaining_inside_exit must run the same actual legal exit builder as live timeout for a standing visitor.
static func validate_party_v2(raw:Variant,customers:Array,queue:Array,reception:Dictionary,next_id:int,open:bool,
		native_opt_in:bool,clear_segment:Callable,remaining_inside_exit:Callable)->Dictionary:
	if not native_opt_in or OS.has_feature("web"):return reject("native parking v2 capability required")
	if not clear_segment.is_valid() or not remaining_inside_exit.is_valid():return reject("parking requires actual layout validators")
	var codec:=Codec.new()
	var data:Variant=codec.decode(raw)
	if codec.error!="" or not shape(data,ROOT_FIELDS) or data.format!=FORMAT or not data.owned is bool or not codec._integer(data.paid_cost,0,1000000000) or not data.visits is Array:return reject("bad parking v2 header")
	if data.visits.size()>Parking.CAPACITY or (data.owned and int(data.paid_cost)<1) or (not data.owned and (int(data.paid_cost)!=0 or not data.visits.is_empty())):return reject("parking ownership/capacity mismatch")
	var diners:Dictionary={}
	var markers:Dictionary={}
	var waiters:Dictionary={}
	var slots:Dictionary={}
	var seen:Dictionary={}
	for guest in customers:
		if not codec._integer(guest.get("id"),1,next_id-1) or seen.has(int(guest.id)):return reject("duplicate or invalid diner identity")
		var gid:=int(guest.id)
		seen[gid]=true
		if guest.has("parking_visit") and (not guest.parking_visit is bool or not guest.parking_visit):return reject("bad parking diner flag")
		if guest.phase not in ["dirty","cleaning"]:
			diners[gid]=guest
			if guest.get("parking_visit",false):markers[gid]=true
	for outsider in queue:
		if not codec._integer(outsider.get("id"),1,next_id-1) or seen.has(int(outsider.id)):return reject("duplicate or invalid queue identity")
		if not codec._integer(outsider.get("slot"),0,Parking.model_queue_capacity()-1) or slots.has(int(outsider.slot)):return reject("duplicate or invalid outside slot")
		var qid:=int(outsider.id)
		waiters[qid]=outsider
		seen[qid]=true
		slots[int(outsider.slot)]=qid
	var rid:=-1
	if not reception.is_empty():
		if not codec._integer(reception.get("id"),1,next_id-1) or seen.has(int(reception.id)):return reject("duplicate or invalid reception identity")
		if reception.get("phase") not in ["walk_in","indoor_wait","walk_out"] or reception.get("seated",false) or int(reception.get("table_id",-1))!=-1 or int(reception.get("chair_id",-1))!=-1:return reject("reception cannot hold a diner claim")
		if not codec._number(reception.get("x"),-128.0,128.0) or not codec._number(reception.get("z"),-128.0,128.0):return reject("bad reception position")
		if not reception.get("route") is Array or reception.route.size()>384 or not codec._integer(reception.get("route_index"),0,reception.route.size()):return reject("bad reception route")
		var at:=Vector2(float(reception.x),float(reception.z))
		var i:=int(reception.route_index)
		for p in reception.route:
			if not point(p):return reject("bad reception route coordinate")
		if reception.phase=="indoor_wait":
			if i==0 or i!=reception.route.size() or not at.is_equal_approx(reception.route[-1]) or not remaining_inside_exit.call(reception):return reject("standing reception has no legal exit")
		else:
			if i>=reception.route.size():return reject("waiting route already complete")
			if i>0 and at.distance_to(Geometry2D.get_closest_point_to_segment(at,reception.route[i-1],reception.route[i]))>.001:return reject("waiting actor off remaining route")
			if not walk_remaining(at,reception.route,i,clear_segment):return reject("reception pending route intersects layout")
		if reception.has("parking_car_id"):
			if not codec._integer(reception.parking_car_id,1,next_id-1):return reject("reception car ID invalid")
			rid=int(reception.id)
		seen[int(reception.id)]=true
	var car_checks:Array=[]
	var member_owner:Dictionary={}
	var reception_matched:=false
	var pending:=0
	for car in data.visits:
		if not shape(car,CAR_FIELDS) or not codec._integer(car.id,1,next_id-1) or not codec._integer(car.bay,0,Parking.CAPACITY-1) or car.phase not in ["car_arriving","parked","car_departing"]:return reject("invalid parking v2 car record")
		if not car.members is Array or car.members.is_empty() or car.members.size()>MAX_MEMBERS:return reject("invalid party size")
		var car_id:=int(car.id)
		var bay:=int(car.bay)
		# Reuse stock geometric and single-throat checks; this projected row is
		# a temporary car-only witness, not a published pedestrian or writer.
		car_checks.append(garage_probe(car,bay))
		for i in range(car.members.size()):
			var member:Variant=car.members[i]
			if not shape(member,MEMBER_FIELDS) or not codec._integer(member.id,1,next_id-1) or member.phase not in MEMBER_PHASES or not member.cancelled is bool:return reject("invalid member fields")
			var id:=int(member.id);var phase:String=member.phase
			if member_owner.has(id) or (i==0 and id!=car_id):return reject("invalid primary or duplicate membership")
			member_owner[id]=car_id
			if (car.phase=="car_arriving" and phase!="reserved") or (car.phase=="car_departing" and phase!="boarded") or (car.phase=="parked" and phase=="reserved"):return reject("car moved before all members reached legal custody")
			if not point(member.walk_origin) or not point(member.walk_position) or member.walk_heading not in CARDINAL or not member.walk_route is Array:return reject("invalid member route fields")
			var returning:=phase in ["walking_return","boarded"]
			if returning:
				if not codec._number(member.walk_origin.x,Parking.HANDOFF.x,-.85) or not codec._number(member.walk_origin.y,-2.5,28):return reject("invalid return origin")
			elif member.walk_origin!=Parking.door_point(bay):return reject("invalid ingress origin")
			var canonical:=Parking.return_route(bay,member.walk_origin) if returning else Parking.inward_route(bay)
			if member.walk_route!=canonical or not codec._integer(member.walk_index,0,canonical.size()) or not Parking._on_route(member.walk_position,member.walk_origin,canonical,int(member.walk_index)):return reject("member off canonical route or wrong door")
			var ix:=int(member.walk_index)
			if (phase=="reserved" and ix!=0) or (phase in ["queued","reception","dining","boarded"] and ix!=canonical.size()) or (phase in ["walking_in","walking_return"] and ix==canonical.size()):return reject("member route conflicts with phase")
			if phase in ["walking_in","walking_return"] and not walk_remaining(member.walk_position,canonical,ix,clear_segment):return reject("member pending route intersects layout")
			if not open and phase in ["reserved","walking_in"] and not member.cancelled:return reject("closed cafe has uncancelled inbound member")
			if phase in ["queued","reception","dining"] and member.cancelled:return reject("cancelled request holds service custody")
			if phase in ["reserved","walking_in","queued"]:
				if not codec._integer(member.slot,0,Parking.model_queue_capacity()-1):return reject("invalid member slot")
				var slot:=int(member.slot)
				if slots.has(slot) and int(slots[slot])!=id:return reject("duplicate reserved member slot")
				slots[slot]=id
				if phase!="queued":pending+=1
			elif not codec._integer(member.slot,-1,-1):return reject("onward member retains outside slot")
			if phase=="queued":
				if not waiters.has(id) or waiters[id].phase!="outside_queue" or int(waiters[id].slot)!=int(member.slot) or float(waiters[id].origin_z)!=-82.0 or float(waiters[id].z)<Parking.HANDOFF.y-.00001:return reject("queue not owned by its parking member")
			elif waiters.has(id):return reject("member exists in unexpected outside queue")
			if phase=="dining":
				if not diners.has(id) or not markers.has(id):return reject("parking diner custody missing")
				markers.erase(id)
			elif diners.has(id):return reject("parking member exists in unexpected service ledger")
			if phase=="reception":
				if id!=rid or int(reception.parking_car_id)!=car_id or reception_matched:return reject("missing or mismatched parking visitor")
				reception_matched=true
				pending+=1
			elif id==rid or (not reception.is_empty() and id==int(reception.id)):return reject("unexpected duplicate reception member")
			member.id=id;member.slot=int(member.slot);member.walk_index=ix
		car.id=car_id;car.bay=bay
	if not markers.is_empty() or (rid!=-1 and not reception_matched):return reject("orphan parking identity")
	if queue.size()+pending>Parking.model_queue_capacity():return reject("service pending capacity exceeded")
	var stock:Dictionary=Parking.validate(codec.encode({"format":Parking.FORMAT,"owned":data.owned,"paid_cost":data.paid_cost,"visits":car_checks}),[],[],next_id,true)
	if not stock.ok:return reject("stock car geometry: "+stock.error)
	for car in data.visits:car.car_index=int(car.car_index)
	data.paid_cost=int(data.paid_cost)
	return {"ok":true,"state":data}

extends RefCounted
const P=preload("res://scripts/world/cafe_parking.gd")
const V2=preload("res://parking_v2.gd")
static func _phase(row:Dictionary)->String:
	if row.get("trial_boarded",false) or row.phase=="car_departing":return "boarded"
	return "reserved" if row.phase=="car_arriving" else str(row.phase)
static func _member(row:Dictionary)->Dictionary:
	var phase:=_phase(row)
	var slot:=int(row.slot) if phase in ["reserved","walking_in","queued"] else -1
	return {"id":int(row.id),"phase":phase,"slot":slot,"cancelled":row.cancelled,
		"walk_origin":row.walk_origin,"walk_position":row.walk_position,"walk_heading":row.walk_heading,
		"walk_route":row.walk_route.duplicate(),"walk_index":int(row.walk_index)}
static func clear(a:Vector2,b:Vector2,geometry)->bool:return not geometry.segment_blocked(a,b)
static func exit_valid(row:Dictionary,geometry)->bool:
	return not geometry._indoor_trial_exit_route(Vector2(float(row.x),float(row.z)),float(row.origin_z),row.has("parking_car_id")).is_empty()
static func pack(model,codec)->Dictionary:
	var visits:Array=[]
	for row:Dictionary in model.parking_visits:
		var members=[_member(row)]
		if not row.get("trial_companion",{}).is_empty():members.append(_member(row.trial_companion))
		var car_phase:=str(row.phase) if str(row.phase) in ["car_arriving","car_departing"] else "parked"
		visits.append({"id":int(row.id),"bay":int(row.bay),"phase":car_phase,"car_position":row.car_position,
			"car_heading":row.car_heading,"car_route":row.car_route.duplicate(),"car_index":int(row.car_index),"members":members})
	var raw:Dictionary=codec.encode({"format":V2.FORMAT,"owned":model.parking_owned,"paid_cost":model.parking_paid_cost,"visits":visits})
	var checked:Dictionary=V2.validate_party_v2(raw,model.customers,model.outside_queue,model.indoor_trial,model._next_customer_id,model.operating_open,true,
		clear.bind(model),exit_valid.bind(model))
	return {"ok":true,"encoded":raw} if checked.ok else checked
static func _row(member:Dictionary,bay:int)->Dictionary:
	var r:=member.duplicate(true)
	r.bay=bay
	if member.phase=="boarded":
		r.trial_boarded=true;r.phase="walking_return"
	return r
static func load_checked(raw:Variant,geometry,customers:Array,queue:Array,next:int,open:bool,indoor:Dictionary)->Dictionary:
	var checked:Dictionary=V2.validate_party_v2(raw,customers,queue,indoor,next,open,true,clear.bind(geometry),exit_valid.bind(geometry))
	if not checked.ok:return checked
	var visits:Array[Dictionary]=[]
	for car in checked.state.visits:
		# Current isolated runtime stores one companion. Do not silently drop
		# a third/fourth passenger until the production member loop is general.
		if car.members.size()>2:return {"ok":false,"error":"Private trial cannot restore more than two people per car"}
		var r:=_row(car.members[0],int(car.bay))
		if str(car.phase) in ["car_arriving","car_departing"]:r.phase=car.phase
		for k in ["car_position","car_heading","car_route","car_index"]:r[k]=car[k]
		if car.members.size()==2:r.trial_companion=_row(car.members[1],int(car.bay))
		visits.append(r)
	return {"ok":true,"state":{"owned":checked.state.owned,"paid_cost":checked.state.paid_cost,"visits":visits},"indoor":indoor}

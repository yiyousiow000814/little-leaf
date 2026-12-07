from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
# The stock renderer uses PHASES for the vehicle. v1 save validation must not
# use the new presentation phase or the unsupported marker.
swap('const PHASES=["car_arriving","walking_in","queued","dining","walking_return","car_departing"]','const SAVE_V1_PHASES=["car_arriving","walking_in","queued","dining","walking_return","car_departing"]\nconst PHASES=["car_arriving","walking_in","queued","dining","walking_return","car_departing","reception"]')
swap('or visit.phase not in PHASES or not visit.cancelled is bool','or visit.phase not in SAVE_V1_PHASES or not visit.cancelled is bool')
swap('static func pending_count(model)->int:return reserved_slots(model).size()',"""static func pending_count(model)->int:
	var pending:=reserved_slots(model).size()
	for car in model.parking_visits:
		if car.phase=="reception":pending+=1
		var companion:Dictionary=car.get("trial_companion",{})
		if not companion.is_empty() and companion.phase=="reception":pending+=1
	return pending""")
swap('if visit.phase in PENDING and not visit.cancelled and (id<0 or int(visit.id)<id):id=int(visit.id)','if (visit.phase in PENDING or visit.phase=="reception") and not visit.cancelled and (id<0 or int(visit.id)<id):id=int(visit.id)')
swap('["reserved","walking_in","queued"] and not other.cancelled','["reserved","walking_in","queued","reception"] and not other.cancelled')
swap('if visit.is_empty() or visit.phase in ["walking_return","car_departing"]:return false\n\tvisit.phase="walking_return";visit.slot=-1','if visit.is_empty() or visit.phase in ["reception","walking_return","car_departing"]:return false\n\t_begin_return(visit,position)\n\treturn true\n\nstatic func _begin_return(visit:Dictionary,position:Vector2):\n\tvisit.phase="walking_return";visit.slot=-1')
swap('visit.walk_origin=position;visit.walk_position=position;visit.walk_route=return_route(int(visit.bay),position);visit.walk_index=0\n\treturn true','visit.walk_origin=position;visit.walk_position=position;visit.walk_route=return_route(int(visit.bay),position);visit.walk_index=0')
swap('if find(model,int(visitor.id)).is_empty():return false\n\tstart_return(model,int(visitor.id),Vector2(float(visitor.x),float(visitor.z)))','var owner:=find(model,int(visitor.id))\n\tif owner.is_empty() or owner.phase=="reception":return false\n\tstart_return(model,int(visitor.id),Vector2(float(visitor.x),float(visitor.z)))')
swap('if visit.is_empty():return\n\tvisit.phase="dining";visit.slot=-1;guest["parking_visit"]=true','if visit.is_empty() or visit.phase=="reception":return\n\tvisit.phase="dining";visit.slot=-1;guest["parking_visit"]=true')
swap('static func close(model):',"""static func member_owner(model,id:int)->Dictionary:
	for car in model.parking_visits:
		if int(car.id)==id:return {"car":car,"member":car}
		var other:Dictionary=car.get("trial_companion",{})
		if not other.is_empty() and int(other.id)==id:return {"car":car,"member":other}
	return {}

static func _exclusive_customer(model,id:int)->bool:
	for diner in model.customers:
		if int(diner.id)==id:return false
	return true

static func _ready_identity(row:Dictionary)->bool:
	var value:Variant=row.get("id")
	return (value is int or value is float) and is_finite(float(value)) and float(value)==floorf(float(value)) and float(value)>=1.0 and float(value)<=2147483647.0

static func _body_point(row:Dictionary)->Vector2:
	var x:Variant=row.get("x")
	var z:Variant=row.get("z")
	if not (x is int or x is float) or not (z is int or z is float):return Vector2.INF
	return Vector2(float(x),float(z))

# Prevalidated route comes from the actual indoor entrance solver. This guard is
# the ownership transfer, not a second implementation of cafe pathfinding.
static func begin_reception(model,visitor:Dictionary,indoor:Dictionary)->bool:
	if not model.operating_open or not model.indoor_trial.is_empty() or not _ready_identity(visitor) or not _ready_identity(indoor):return false
	var id:=int(visitor.id)
	if int(indoor.id)!=id or visitor.get("phase")!="outside_queue" or indoor.get("phase")!="walk_in" or oldest_pending(model)!=id:return false
	if not _exclusive_customer(model,id):return false
	var owner:=member_owner(model,id)
	if owner.is_empty() or owner.car.get("phase") in ["car_arriving","car_departing"]:return false
	var member:Dictionary=owner.member
	if member.phase!="queued" or member.cancelled or not _settled(member,"walk_") or int(member.slot)!=int(visitor.get("slot",-1)):return false
	var route:Variant=indoor.get("route")
	var pos:=_body_point(visitor)
	var prepared_pos:=_body_point(indoor)
	if not route is Array or route.is_empty() or indoor.get("route_index")!=0 or not pos.is_finite() or not prepared_pos.is_finite() or not pos.is_equal_approx(prepared_pos):return false
	if not model.OutsideQueue.settled(visitor) or not pos.is_equal_approx(model.OutsideQueue.target(int(member.slot))):return false
	var qi:=-1
	for i in range(model.outside_queue.size()):
		var row:Dictionary=model.outside_queue[i]
		if int(row.id)!=id:continue
		if qi>=0 or not is_same(row,visitor):return false
		qi=i
	if qi<0:return false
	indoor["id"]=id
	indoor["parking_car_id"]=int(owner.car.id)
	member.phase="reception"
	member.slot=-1
	model.outside_queue.remove_at(qi)
	model.indoor_trial=indoor
	return true

static func _reception_owner(model,indoor:Dictionary)->Dictionary:
	if indoor.is_empty() or not is_same(model.indoor_trial,indoor) or not _ready_identity(indoor):return {}
	var id:=int(indoor.id)
	if not _exclusive_customer(model,id):return {}
	for row in model.outside_queue:
		if int(row.id)==id:return {}
	var owner:=member_owner(model,id)
	if owner.is_empty() or owner.member.phase!="reception" or int(owner.member.slot)!=-1 or owner.member.cancelled:return {}
	if int(indoor.get("parking_car_id",-1))!=int(owner.car.id) or owner.car.phase in ["car_arriving","car_departing"]:return {}
	return owner

# The caller chooses and validates a free table and walking route before
# invoking this transition; it must not append the diner separately.
static func admit_reception(model,indoor:Dictionary,diner:Dictionary)->bool:
	var owner:=_reception_owner(model,indoor)
	if owner.is_empty() or not model.operating_open or indoor.phase!="indoor_wait" or not _ready_identity(diner) or int(diner.id)!=int(indoor.id):return false
	var p:=_body_point(diner)
	var reference:=_body_point(indoor)
	if not p.is_finite() or not reference.is_finite() or not p.is_equal_approx(reference) or diner.get("phase")!="arriving" or diner.get("seated",false):return false
	if int(diner.get("chair_id",-1))<1 or int(diner.get("table_id",-1))<1:return false
	for current in model.customers:
		if bool(current.get("withdrawn",false)):continue
		if int(current.table_id)==int(diner.table_id) or int(current.chair_id)==int(diner.chair_id):return false
	diner["id"]=int(indoor.id)
	diner["parking_visit"]=true
	owner.member.phase="dining"
	model.customers.append(diner)
	model.indoor_trial={}
	return true

# No handoff from indoors or merely from a forged final route index. The
# same visitor must physically finish its previously validated exit at HANDOFF.
static func return_reception(model,indoor:Dictionary)->bool:
	var owner:=_reception_owner(model,indoor)
	var route:Variant=indoor.get("route")
	var p:=_body_point(indoor)
	if owner.is_empty() or indoor.get("phase")!="walk_out" or not route is Array or route.is_empty() or indoor.get("route_index")!=route.size():return false
	if not p.is_finite() or not p.is_equal_approx(HANDOFF) or route[-1]!=HANDOFF:return false
	_begin_return(owner.member,p)
	model.indoor_trial={}
	return true

static func close(model):""")
p.write_text(s)

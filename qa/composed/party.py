from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def swap(a,b):
 global s
 assert s.count(a)==1, a
 s=s.replace(a,b)
swap('if int(visit.id)==id:return visit\n\treturn {}','if int(visit.id)==id:return visit\n\t\tvar other:Dictionary=visit.get("trial_companion",{})\n\t\tif not other.is_empty() and int(other.id)==id:return other\n\treturn {}')
swap('if visit.phase in ["car_arriving","walking_in"]:slots[int(visit.slot)]=true\n\treturn slots','if visit.phase in ["car_arriving","walking_in"]:slots[int(visit.slot)]=true\n\t\tvar other:Dictionary=visit.get("trial_companion",{})\n\t\tif not other.is_empty() and other.phase in ["reserved","walking_in"]:slots[int(other.slot)]=true\n\treturn slots')
swap('for visitor in model.outside_queue:\n\t\tif visitor.phase=="outside_queue" and (id<0 or int(visitor.id)<id):id=int(visitor.id)','for visit in model.parking_visits:\n\t\tvar other:Dictionary=visit.get("trial_companion",{})\n\t\tif not other.is_empty() and other.phase in ["reserved","walking_in","queued"] and not other.cancelled and (id<0 or int(other.id)<id):id=int(other.id)\n\tfor visitor in model.outside_queue:\n\t\tif visitor.phase=="outside_queue" and (id<0 or int(visitor.id)<id):id=int(visitor.id)')
swap('static func visual_walkers(model)->Array:',"""static func trial_reserve_pair(model)->bool:
	if model.outside_queue.size()+pending_count(model)+2>model.OutsideQueue.CAPACITY:return false
	if not reserve(model):return false
	var occupied=reserved_slots(model)
	for row in model.outside_queue:occupied[int(row.slot)]=true
	var slot:=0
	while occupied.has(slot):slot+=1
	var visit:Dictionary=model.parking_visits[-1]
	var bay:=int(visit.bay)
	visit["trial_companion"]={"id":model._next_customer_id,"bay":bay,"slot":slot,"phase":"reserved","cancelled":false,
		"walk_origin":door_point(bay),"walk_position":door_point(bay),"walk_heading":Vector2.DOWN,"walk_route":inward_route(bay),"walk_index":0}
	model._next_customer_id+=1
	return true

static func visual_walkers(model)->Array:""")
swap('for visit in model.parking_visits:\n\t\tif visit.phase not in ["walking_in","walking_return"]:continue\n\t\tactors.append({"id":visit.id,"x":visit.walk_position.x,"z":visit.walk_position.y,"heading":visit.walk_heading,"phase":"parking_walk","seated":false,"waiting":false,"table_id":-1,"chair_id":-1,"parking_visit":true})',"""for root in model.parking_visits:
		var persons:Array=[root]
		if root.has("trial_companion"):persons.append(root.trial_companion)
		for visit in persons:
			if visit.phase not in ["walking_in","walking_return"] or visit.get("trial_boarded",false):continue
			actors.append({"id":visit.id,"x":visit.walk_position.x,"z":visit.walk_position.y,"heading":visit.walk_heading,"phase":"parking_walk","seated":false,"waiting":false,"table_id":-1,"chair_id":-1,"parking_visit":true})""")
swap('static func advance(model,delta:float):',"""static func _trial_boarded(root:Dictionary,member:Dictionary)->bool:
	if member.is_empty() or member.phase!="walking_return" or int(member.bay)!=int(root.bay):return false
	if not _settled(member,"walk_") or not (member.walk_position as Vector2).is_equal_approx(door_point(int(root.bay))):return false
	member["trial_boarded"]=true
	return true

static func _trial_step(model,root:Dictionary,delta:float):
	var other:Dictionary=root.get("trial_companion",{})
	if other.is_empty():return
	if other.phase=="reserved":
		if root.phase=="car_arriving":return
		other.phase="walking_in"
	if other.phase=="walking_in":
		if not model.operating_open:other.cancelled=true
		_move(other,"walk_",model.WALK_SPEED*delta)
		if _settled(other,"walk_"):_handoff(model,other)
	elif other.phase=="walking_return" and not other.get("trial_boarded",false):
		_move(other,"walk_",model.WALK_SPEED*delta)
		_trial_boarded(root,other)
	if root.phase=="walking_return" and root.get("trial_boarded",false) and other.get("trial_boarded",false):
		_drive_out(root)

static func advance(model,delta:float):""")
swap('elif visit.cancelled:_drive_out(visit)\n\t\t\t\telse:visit.phase="walking_in"','elif visit.cancelled and not visit.has("trial_companion"):_drive_out(visit)\n\t\t\t\telse:visit.phase="walking_in"')
swap('if _settled(visit,"walk_"):_drive_out(visit)\n\tfor visit in retired',"""if _settled(visit,"walk_"):
					if visit.has("trial_companion"):_trial_boarded(visit,visit)
					else:_drive_out(visit)
		_trial_step(model,visit,delta)
	for visit in retired""")
swap('var ids={};var bays={};var slots={};var guests={};var visitors={}','for row in data.visits:\n\t\tif row is Dictionary and row.has("trial_companion"):return {"ok":false,"error":"Multi-guest trips cannot be written or loaded as parking v1"}\n\tvar ids={};var bays={};var slots={};var guests={};var visitors={}')
p.write_text(s)

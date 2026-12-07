from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def span(a,b,replacement):
 global s
 assert s.count(a)==1 and s.count(b)==1,(a,b)
 i=s.index(a);j=s.index(b,i)
 s=s[:i]+replacement+s[j:]
s=s.replace(',"car_departing","reception"]',',"car_departing","reception","parked"]',1)
span('static func find(', 'static func reserve(', '''# V1 singleton aliases its own member; V2 separates vehicle from members.
static func members_of(car:Dictionary)->Array:
	return car.members if car.has("members") else [car]

static func find(model,id:int)->Dictionary:
	return member_owner(model,id).get("member",{})

static func reserved_slots(model)->Dictionary:
	var slots={}
	for car in model.parking_visits:
		for member in members_of(car):
			if member.phase in ["car_arriving","reserved","walking_in"]:slots[int(member.slot)]=true
	return slots

static func pending_count(model)->int:
	var pending:=reserved_slots(model).size()
	for car in model.parking_visits:
		for member in members_of(car):
			if member.phase=="reception":pending+=1
	return pending

static func oldest_pending(model)->int:
	var id:=-1
	for car in model.parking_visits:
		for member in members_of(car):
			if (member.phase in PENDING or member.phase in ["reserved","reception"]) and not member.cancelled and (id<0 or int(member.id)<id):id=int(member.id)
	for visitor in model.outside_queue:
		if visitor.phase=="outside_queue" and (id<0 or int(visitor.id)<id):id=int(visitor.id)
	return id

''')
span('static func trial_reserve_pair(', 'static func _move(', '''# Opt-in only. Stock reserve (including its singleton persistence) stays unchanged.
static func reserve_party(model,count:int)->bool:
	if count<1 or count>4 or model._next_customer_id>2147483647-count:return false
	if model.outside_queue.size()+pending_count(model)+count>model.OutsideQueue.CAPACITY:return false
	if not reserve(model):return false
	var car:Dictionary=model.parking_visits[-1]
	var bay:=int(car.bay)
	var occupied:=reserved_slots(model)
	for row in model.outside_queue:occupied[int(row.slot)]=true
	var members:Array=[]
	for i in range(count):
		var slot:=int(car.slot)
		var id:=int(car.id)
		if i>0:
			slot=0
			while occupied.has(slot):slot+=1
			id=model._next_customer_id
			model._next_customer_id+=1
		occupied[slot]=true
		members.append({"id":id,"bay":bay,"slot":slot,"phase":"reserved","cancelled":false,
			"walk_origin":door_point(bay),"walk_position":door_point(bay),"walk_heading":Vector2.DOWN,"walk_route":inward_route(bay),"walk_index":0})
	for field in ["slot","cancelled","walk_origin","walk_position","walk_heading","walk_route","walk_index"]:car.erase(field)
	car.members=members
	return true

static func visual_walkers(model)->Array:
	var actors=[]
	for car in model.parking_visits:
		for visit in members_of(car):
			if visit.phase not in ["walking_in","walking_return"]:continue
			actors.append({"id":visit.id,"x":visit.walk_position.x,"z":visit.walk_position.y,"heading":visit.walk_heading,"phase":"parking_walk","seated":false,"waiting":false,"table_id":-1,"chair_id":-1,"parking_visit":true})
	return actors
''')
s=s.replace('["reception","walking_return","car_departing"]','["reception","walking_return","car_departing","boarded","reserved"]',1)
s=s.replace('if owner.is_empty() or owner.phase=="reception":return false\n\tstart_return(model,int(visitor.id),Vector2(float(visitor.x),float(visitor.z)))','if owner.is_empty() or owner.phase!="queued":return false\n\t_begin_return(owner,Vector2(float(visitor.x),float(visitor.z)))',1)
span('static func member_owner(', 'static func _exclusive_customer(', '''static func member_owner(model,id:int)->Dictionary:
	for car in model.parking_visits:
		for member in members_of(car):
			if int(member.id)==id:return {"car":car,"member":member}
	return {}

''')
span('static func close(', 'static func _handoff(', '''static func close(model):
	for car in model.parking_visits:
		for visit in members_of(car):
			if visit.phase in ["car_arriving","reserved","walking_in"]:visit.cancelled=true
	for visitor in model.outside_queue.duplicate():return_queued(model,visitor)
''')
span('static func _trial_boarded(', 'static func _on_route(', '''static func _board(car:Dictionary,member:Dictionary,index:int)->bool:
	if member.is_empty() or member.phase!="walking_return" or int(member.bay)!=int(car.bay):return false
	if not _settled(member,"walk_") or not (member.walk_position as Vector2).is_equal_approx(door_point(int(car.bay))):return false
	# Match the registered live record, never a reconstructed actor with its ID.
	var assigned:=members_of(car)
	if index<0 or index>=assigned.size() or not is_same(assigned[index],member):return false
	if car.has("members"):member.phase="boarded"
	else:_drive_out(car)
	return true

static func _advance_member(model,car:Dictionary,member:Dictionary,index:int,delta:float):
	match member.phase:
		"walking_in":
			_move(member,"walk_",model.WALK_SPEED*delta)
			if _settled(member,"walk_"):_handoff(model,member,not car.has("members"))
		"walking_return":
			_move(member,"walk_",model.WALK_SPEED*delta)
			if _settled(member,"walk_"):_board(car,member,index)

static func advance(model,delta:float):
	var moving_id:=-1
	# Preserve nonpreempting single-throat selection and stock ordering.
	for car in model.parking_visits:
		if _driving(car):moving_id=int(car.id);break
	for car in model.parking_visits:
		if moving_id<0 and car.phase in ["car_arriving","car_departing"]:moving_id=int(car.id)
	var retired=[]
	for car in model.parking_visits:
		var party:bool=car.has("members")
		var members:=members_of(car)
		if not model.operating_open:
			for member in members:
				if member.phase in ["car_arriving","reserved","walking_in"]:member.cancelled=true
		if car.phase in ["car_arriving","car_departing"]:
			if int(car.id)!=moving_id:continue
			_move(car,"car_",CAR_SPEED*delta)
			if not _settled(car,"car_"):continue
			if car.phase=="car_departing":retired.append(car)
			elif party:
				car.phase="parked"
				for member in members:member.phase="walking_in"
			elif car.cancelled:_drive_out(car)
			else:car.phase="walking_in"
			# Stock singleton never starts foot movement on its arrival tick.
			continue
		var all_boarded:=party
		for index in range(members.size()):
			var member:Dictionary=members[index]
			_advance_member(model,car,member,index,delta)
			if member.phase!="boarded":all_boarded=false
		if all_boarded:
			_drive_out(car)
			car.erase("slot")
	for car in retired:model.parking_visits.erase(car)

''')
s=s.replace('static func _handoff(model,visit:Dictionary):','static func _handoff(model,visit:Dictionary,direct_admit:bool=true):',1)
s=s.replace('start_return(model,int(visit.id),HANDOFF);return','_begin_return(visit,HANDOFF);return',1)
s=s.replace('if oldest_pending(model)==int(visit.id) and','if direct_admit and oldest_pending(model)==int(visit.id) and',1)
s=s.replace('row.has("trial_companion")','(row.has("members") or row.has("trial_companion"))',1)
assert s.count("trial_companion")==1
p.write_text(s)

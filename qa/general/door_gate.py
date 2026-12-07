from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
swap('const CAR_SPEED=5.5','const CAR_SPEED=5.5\nconst DOOR_CLEARANCE=.8')
swap('if count<1 or count>4 or model._next_customer_id>2147483647-count:return false','if not model.operating_open or count<1 or count>4 or model._next_customer_id>2147483647-count:return false')
swap('"car_departing","boarded","reserved"]:return false','"car_departing","boarded","stayed_aboard","reserved"]:return false')
swap('''static func admitted(model,guest:Dictionary):
	var visit=find(model,int(guest.id))
	if visit.is_empty() or visit.phase=="reception":return
	visit.phase="dining";visit.slot=-1;guest["parking_visit"]=true''','''static func admitted(model,guest:Dictionary):
	var owner:=member_owner(model,int(guest.id))
	if owner.is_empty():return
	var visit:Dictionary=owner.member
	if visit.phase=="reception" or (owner.car.has("members") and visit.phase!="queued"):return
	visit.phase="dining";visit.slot=-1;guest["parking_visit"]=true''')
swap('''static func close(model):
	for car in model.parking_visits:
		for visit in members_of(car):
			if visit.phase in ["car_arriving","reserved","walking_in"]:visit.cancelled=true''','''static func _cancel_inbound(member:Dictionary):
	if member.phase=="reserved":
		# Nobody exited: preserve exact inward route origin/index for a save.
		member.phase="stayed_aboard";member.slot=-1;member.cancelled=true
	elif member.phase in ["car_arriving","walking_in"]:member.cancelled=true

static func close(model):
	for car in model.parking_visits:
		for visit in members_of(car):_cancel_inbound(visit)''')
swap('''			for member in members:
				if member.phase in ["car_arriving","reserved","walking_in"]:member.cancelled=true''','''			for member in members:_cancel_inbound(member)''')
swap('''			elif party:
				car.phase="parked"
				for member in members:member.phase="walking_in"
			elif car.cancelled:_drive_out(car)''','''			elif party:car.phase="parked"
			elif car.cancelled:_drive_out(car)''')
swap('''		var all_boarded:=party
		for index in range(members.size()):
			var member:Dictionary=members[index]
			_advance_member(model,car,member,index,delta)
			if member.phase!="boarded":all_boarded=false
		if all_boarded:''','''		var everyone_in_car:=party
		var launched:=false
		var door:=door_point(int(car.bay))
		var previous_clear:=true
		for index in range(members.size()):
			var member:Dictionary=members[index]
			if party and member.phase=="reserved" and not launched and previous_clear:
				member.phase="walking_in";launched=true
			# Test distance before stepping either rider this tick.
			previous_clear=member.phase not in ["reserved","walking_in"] or (member.phase=="walking_in" and door.distance_squared_to(member.walk_position)>=DOOR_CLEARANCE*DOOR_CLEARANCE)
			_advance_member(model,car,member,index,delta)
			if member.phase not in ["boarded","stayed_aboard"]:everyone_in_car=false
		if everyone_in_car:''')
p.write_text(s)

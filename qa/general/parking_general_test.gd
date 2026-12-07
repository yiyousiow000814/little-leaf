extends SceneTree
const M=preload("res://scripts/core/cafe_model.gd")
const P=preload("res://scripts/world/cafe_parking.gd")
const E=preload("res://scripts/world/exterior_environment.gd")
const S=preload("res://scripts/minimal_start.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const Pack=preload("res://parking_native_pack.gd")
class QueueOnly extends M:
	func _try_admit_queued_visitor(_visitor:Dictionary)->bool:return false

var m=QueueOnly.new()
var n:=0
var failures:=0
func _initialize():run.call_deferred()
func check(ok:bool,label:String)->bool:
	n+=1
	if not ok:failures+=1
	print(("PASS " if ok else "FAIL ")+label)
	return ok
func close_test():
	print("GENERAL_PARKING checks=",n," failures=",failures)
	quit(0 if failures==0 else 1)
func step():
	# Exercise actual Parking state machine and actual queue handoffs, without
	# unrelated service spawns/cashier. The dining custody is staged explicitly.
	P.advance(m,0.1)
func wait_until(condition:Callable,steps:int=700)->bool:
	for i in range(steps):
		if condition.call():return true
		step()
	return condition.call()
func reserve(count:int)->Dictionary:
	if not P.reserve_party(m,count):return {}
	return m.parking_visits[-1]
func queued(car:Dictionary)->bool:
	for member in P.members_of(car):
		if member.phase!="queued":return false
	return true
func stage_diner(member:Dictionary)->bool:
	# Leave real queue via Parking.admitted; this harness does not certify
	# Main cashier/chair/indoor acceptance or create any real save.
	for row in m.outside_queue.duplicate():
		if int(row.id)==int(member.id):
			P.admitted(m,row)
			m.outside_queue.erase(row)
			return member.phase=="dining" and row.get("parking_visit",false)
	return false
func check_stayed(car:Dictionary,label:String):
	for member in P.members_of(car):
		check(member.phase=="stayed_aboard" and member.cancelled and member.slot==-1 and member.walk_index==0 and member.walk_position.is_equal_approx(P.door_point(car.bay)),label+" "+str(member.id))
		check(not P.start_return(m,member.id,P.HANDOFF),"stayed member is not callable as a returning diner "+str(member.id))

func check_native_snapshot(codec,label:String):
	var p:Dictionary=Pack.pack(m,codec)
	if check(p.ok,label+" writes: "+str(p.get("error",""))):
		var loaded:Dictionary=Pack.load_checked(p.encoded,m,m.customers,m.outside_queue,m._next_customer_id,m.operating_open,{})
		if check(loaded.ok,label+" reads: "+str(loaded.get("error",""))):
			var live_members:=P.members_of(m.parking_visits[-1])
			var decoded_members:=P.members_of(loaded.state.visits[-1])
			for i in range(live_members.size()):
				check(decoded_members[i].phase==live_members[i].phase and decoded_members[i].id==live_members[i].id,label+" preserves member phase/identity "+str(i))

func walked(member:Dictionary)->float:
	var distance:=0.0
	var last:Vector2=member.walk_origin
	for i in range(member.walk_index):
		var endpoint:Vector2=member.walk_route[i]
		distance+=last.distance_to(endpoint);last=endpoint
	return distance+last.distance_to(member.walk_position)

func check_four_stagger(car:Dictionary)->bool:
	if not check(wait_until(func():return car.phase=="parked"),"four-member vehicle parks before anyone appears"):return false
	check(P.visual_walkers(m).is_empty(),"parked vehicle emits no overlapping door actors on transition tick")
	var released:={}
	var valid:=true
	for i in range(700):
		if queued(car):break
		step()
		var active_walkers:Array=[]
		for member in P.members_of(car):
			if member.phase=="walking_in":
				active_walkers.append(walked(member))
				if not released.has(member.id):released[member.id]=i
		for j in range(1,active_walkers.size()):
			if float(active_walkers[j-1])-float(active_walkers[j])<P.DOOR_CLEARANCE-.001:valid=false
		if i==0:
			check(released.size()==1 and P.members_of(car)[1].phase=="reserved","first visual tick frees only one member")
	check(valid and released.size()==4,"four members maintain >=door clearance in shared-path arc length")
	var times:=released.values()
	for j in range(1,times.size()):
		check(times[j]>times[j-1],"four distinct release ticks "+str(j))
	return true

func run():
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	if xdg.is_empty() or not OS.get_user_data_dir().begins_with(xdg+"/"):quit(2);return
	S.apply(m)
	m.first_guest_pending=false
	m.first_guest_start=Vector2.INF
	m.indoor_trial_enabled=true
	m.coins=70000
	m.begin_decoration_session()
	check(m.buy_parking(),"ordinary parking purchase")
	m.finish_decoration_session()
	check(m.set_operating_open(true),"stock open")
	# Disable service admission here without changing queue capacity or routes.
	m.customers.clear()
	var wall_clock:int=m._next_customer_id
	check(not P.reserve_party(m,0) and not P.reserve_party(m,5) and wall_clock==m._next_customer_id,"reject bad counts without allocating IDs")
	# Use independent v1 singleton and validate its encoded active trip.
	check(P.reserve(m),"v1 reserve")
	var legacy:Dictionary=m.parking_visits[-1]
	check(not legacy.has("members") and P.members_of(legacy).size()==1,"stock singleton shape intact")
	var codec=Codec.new()
	var legacy_data=codec.encode({"format":P.FORMAT,"owned":true,"paid_cost":m.parking_paid_cost,"visits":m.parking_visits})
	check(P.validate(legacy_data,[],[],m._next_customer_id,true).ok,"stock active singleton validate")
	P.close(m);m.operating_open=false
	if not check(wait_until(func():return m.parking_visits.is_empty()),"closed v1 singleton retires"):close_test();return
	m.operating_open=true
	var cars:Array=[]
	for count in range(1,5):
		var car:=reserve(count)
		if not check(not car.is_empty(),"reserves group "+str(count)):close_test();return
		cars.append(car)
		if count==4:
			# Canonical v2 pack/read is real codec, while all earlier cars are
			# staged in dining and intentionally not part of this writer unit.
			check(P.members_of(car).size()==4,"4-member runtime group exists")
		if count==4 and not check_four_stagger(car):close_test();return
		if not check(wait_until(queued.bind(car)),"every member walks to own FIFO slot "+str(count)):close_test();return
		for member in P.members_of(car):
			if not check(stage_diner(member),"queue-to-dining parking custody "+str(member.id)):close_test();return
	if not check(m.parking_visits.size()==4 and E.parking_cars(m.parking_visits).size()==4,"1/2/3/4 concurrently active; each has visible car"):close_test();return
	var ids:={}
	for car in cars:
		for member in P.members_of(car):
			if not check(not ids.has(member.id) and is_same(P.member_owner(m,member.id).car,car),"unique registered owner "+str(member.id)):close_test();return
			ids[member.id]=true
	check(ids.size()==10 and P.reserved_slots(m).is_empty(),"ten members do not consume pending slots while dining")
	# Start all but last member per car. One-member car therefore stays parked.
	for car in cars:
		for member in P.members_of(car).slice(0,-1):
			check(P.start_return(m,member.id,P.HANDOFF),"return from handoff "+str(member.id))
	for i in range(260):step()
	for car in cars:
		check(car.phase=="parked" and car.car_position.is_equal_approx(P.bay_point(car.bay)),"car waits for last passenger "+str(car.id))
		for member in P.members_of(car).slice(0,-1):
			check(member.phase=="boarded" and member.walk_position.is_equal_approx(P.door_point(car.bay)),"early rider reached own door "+str(member.id))
		var last:Dictionary=P.members_of(car)[-1]
		check(P.start_return(m,last.id,P.HANDOFF),"last return starts "+str(last.id))
		var forged:=last.duplicate(true)
		forged.walk_index=forged.walk_route.size()
		forged.walk_position=P.door_point((int(car.bay)+1)%4)
		check(not P._board(car,forged,P.members_of(car).size()-1),"wrong door rejected "+str(last.id))
		forged.walk_position=P.door_point(car.bay)
		check(not P._board(car,forged,P.members_of(car).size()-1),"clone rejected even at correct door "+str(last.id))
	if not check(wait_until(func():return m.parking_visits.is_empty(),1000),"last rider releases each repeated one-throat maneuver"):close_test();return
	for car in cars:
		for member in P.members_of(car):
			check(member.phase=="boarded" and member.walk_position.is_equal_approx(P.door_point(car.bay)),"final boarding exact original door "+str(member.id))
	# No synthetic diner rows needed: verify a clean canonical 4-member save
	# while all four members await the vehicle's initial parking maneuver.
	var car:=reserve(4)
	if not check(not car.is_empty(),"fresh four-member persistence canary"):close_test();return
	var p:Dictionary=Pack.pack(m,codec)
	if check(p.ok,"canonical v2 writer accepts 4 reserved members"):
		var loaded:Dictionary=Pack.load_checked(p.encoded,m,[],[],m._next_customer_id,true,{})
		if check(loaded.ok,"canonical v2 reader accepts 4 reserved members"):
			var restored:Dictionary=loaded.state.visits[0]
			check(P.members_of(restored).size()==4 and P.members_of(restored)[3].id==P.members_of(car)[3].id,"canonical reader retains fourth passenger")
	for i in range(9):step()
	var two:=reserve(2)
	if not check(not two.is_empty() and P.reserved_slots(m).size()==6,"4+2 consumes exactly six stock queue reservations"):close_test();return
	var next:int=m._next_customer_id
	check(not P.reserve_party(m,1) and m._next_customer_id==next,"seventh reservation refuses without losing IDs")
	m.operating_open=false
	P.close(m)
	check_stayed(car,"never displayed while car was arriving")
	check_stayed(two,"queued-at-maneuver car never displayed")
	check(P.visual_walkers(m).is_empty() and P.pending_count(m)==0,"arrival close synchronously hides all and frees pending slots")
	check_native_snapshot(codec,"closed while arriving")
	var visual_during_close:=false
	for i in range(1000):
		if m.parking_visits.is_empty():break
		step()
		visual_during_close=visual_during_close or not P.visual_walkers(m).is_empty()
	check(m.parking_visits.is_empty() and not visual_during_close,"closed arrivals retire without emitting actors")
	m.operating_open=true
	var parked:=reserve(4)
	if not check(not parked.is_empty() and wait_until(func():return parked.phase=="parked"),"fresh open vehicle parks"):close_test();return
	step()
	var first:Dictionary=P.members_of(parked)[0]
	check(first.phase=="walking_in" and P.visual_walkers(m).size()==1,"one real walker leaves before close")
	check_native_snapshot(codec,"open intermediate parked")
	m.operating_open=false
	P.close(m)
	check(first.phase=="walking_in" and first.cancelled,"currently visible member is cancelled synchronously")
	for member in P.members_of(parked).slice(1):
		check(member.phase=="stayed_aboard" and member.walk_index==0 and member.slot==-1,"reserved parked member remains aboard "+str(member.id))
	check_native_snapshot(codec,"closed intermediate parked")
	var seen_wrong_member:=false
	for i in range(1000):
		if m.parking_visits.is_empty():break
		step()
		for row in P.visual_walkers(m):
			if int(row.id)!=int(first.id):seen_wrong_member=true
	check(m.parking_visits.is_empty() and not seen_wrong_member,"only real walker returns before car retires")
	check(first.phase=="boarded" and first.walk_position.is_equal_approx(P.door_point(parked.bay)),"already walking member rejoins exact car")
	close_test()

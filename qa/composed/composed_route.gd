extends SceneTree
const P=preload("res://scripts/world/cafe_parking.gd")
const M=preload("res://scripts/core/cafe_model.gd")
const Start=preload("res://scripts/minimal_start.gd")
var count:=0
var failed:=0
func _initialize():run.call_deferred()
func ck(a:bool,b:String):
	count+=1
	print(("PASS " if a else "FAIL ")+b)
	if not a:failed+=1
func step(m):
	m._arrival_elapsed=0.0
	m.tick(.05)
func exterior(m,id:int)->Dictionary:
	for g in m.outside_queue:
		if int(g.id)==id:return g
	return {}
func diner(m,id:int)->Dictionary:
	for g in m.customers:
		if int(g.id)==id:return g
	return {}
func once(m,id:int)->bool:
	var n:=0
	for row in m.visual_customers():
		if int(row.id)==id:n+=1
	return n==1
func setup(near_vacancy:bool=false)->Dictionary:
	var m=M.new()
	Start.apply(m)
	m.first_guest_pending=false
	m.first_guest_start=Vector2.INF
	m.coins=70000
	m.begin_decoration_session()
	ck(m.buy_parking(),"lot genuinely bought")
	m.finish_decoration_session()
	ck(m.set_operating_open(true),"one-table cafe open")
	m._spawn_walkers(1)
	for i in range(2000):
		step(m)
		if m.customers.size()==1 and bool(m.customers[0].seated):break
	if m.customers.size()!=1 or not bool(m.customers[0].seated):
		print("INCUMBENT_NOT_SEATED ",m.customers," outside ",m.outside_queue)
		ck(false,"incumbent seated");return {}
	var inc:=int(m.customers[0].id)
	m.customers[0].settlement_mode="legacy"
	if near_vacancy:
		for i in range(1100):
			step(m)
			if m.customers[0].phase=="cooking" and float(m.customers[0].elapsed)>=30.0:break
	m.cooks=0
	m.indoor_trial_enabled=true
	ck(P.trial_reserve_pair(m),"first actual two-passenger reservation")
	for i in range(100):step(m)
	ck(P.trial_reserve_pair(m),"second independent reservation")
	if m.parking_visits.size()!=2:return {}
	var a:Dictionary=m.parking_visits[0]
	var b:Dictionary=m.parking_visits[1]
	var a1:=int(a.id)
	var a2:=int(a.trial_companion.id)
	for i in range(1900):
		step(m)
		if m.indoor_trial.get("phase")=="indoor_wait" and not exterior(m,a2).is_empty():break
	if m.indoor_trial.get("phase")!="indoor_wait":
		print("NO_WAIT phase=",m.indoor_trial," A=",a.phase," B=",b.phase," outside=",m.outside_queue)
		ck(false,"A1 naturally walks from actual parked car to indoor hold");return {}
	ck(int(m.indoor_trial.id)==a1 and int(m.indoor_trial.parking_car_id)==a1 and a.phase=="reception" and once(m,a1),"original A1 is a single visible indoor owner")
	var other:=exterior(m,a2)
	if other.is_empty():
		ck(false,"A2 actually queued");return {}
	other.wait_seconds=m.OutsideQueue.WAIT_SECONDS-.015
	for i in range(900):
		step(m)
		if a.trial_companion.get("trial_boarded",false):break
	ck(bool(a.trial_companion.get("trial_boarded",false)) and a.phase=="reception" and a.car_position==P.bay_point(int(a.bay)),"companion returns using its own route and A waits at its bay")
	ck(P.find(m,int(b.id)).phase=="queued","B remains independent")
	return {"m":m,"a":a,"b":b,"inc":inc}
func timeout():
	var f:=setup()
	if f.is_empty():return
	var m=f.m
	var a:Dictionary=f.a
	var id:=int(a.id)
	m.indoor_trial.wait_seconds=m.OutsideQueue.WAIT_SECONDS-.015
	var transfer:=false
	for i in range(1200):
		step(m)
		if a.phase=="walking_return":
			transfer=true
			ck(int(m.indoor_trial.get("id",-1))!=id and a.walk_origin.is_equal_approx(P.HANDOFF) and once(m,id),"same guest actually walks to original car handoff once")
			break
	ck(transfer,"timeout walks to parking handoff")
	for i in range(900):
		step(m)
		if a.phase=="car_departing":break
	ck(a.phase=="car_departing" and a.walk_position.is_equal_approx(P.door_point(int(a.bay))) and m.served==0,"original A departs only after both board; no timeout payout")
func promotion():
	var f:=setup(true)
	if f.is_empty():return
	var m=f.m
	var a:Dictionary=f.a
	var id:=int(a.id)
	m.cooks=1
	# Candidate live route test (not Main cashier). Give incumbent real legacy
	# simulation payment and confirm first vacancy is consumed by parked A1.
	var seated:=false
	for i in range(2500):
		step(m)
		var d:=diner(m,id)
		if not d.is_empty() and bool(d.seated):
			seated=true
			ck(int(m.indoor_trial.get("id",-1))!=id and d.get("parking_visit",false) and a.phase=="dining" and m.served==1,"same original parked guest seated after real incumbent model payment")
			break
	if not seated:print("PROMOTE_DIAG ",m.customers," late=",m.indoor_trial," served=",m.served," car=",a.phase)
	ck(seated,"A1 seats before its timeout")
func run():
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	if xdg.is_empty() or not OS.get_user_data_dir().begins_with(xdg+"/"):quit(2);return
	seed(381)
	timeout()
	seed(381)
	promotion()
	print("COMPOSED_ROUTE_RESULT checks=",count," failures=",failed)
	quit(0 if failed==0 else 1)

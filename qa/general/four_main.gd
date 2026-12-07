extends SceneTree
const V=preload("res://scripts/persistence/native_indoor_trial_save.gd")
const P=preload("res://scripts/world/cafe_parking.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const OBS:="user://composed-main-observation.json"
const Main=preload("res://scripts/main.gd")
var fails:=0
var checks:=0
func _initialize():run.call_deferred()
func ck(ok:bool,label:String):
	checks+=1
	print(("PASS " if ok else "FAIL ")+label)
	if not ok:fails+=1
func step(g):
	g.model._arrival_elapsed=0.0
	g._sync_staff_duty()
	g._tick_live_service(.1)
	g._animate_staff(.1,true)
func outside(m,id:int)->Dictionary:
	for row in m.outside_queue:
		if int(row.id)==id:return row
	return {}
func visual_count(m,id:int)->int:
	var n:=0
	for row in m.visual_customers():
		if int(row.id)==id:n+=1
	return n
func write(g):
	var m=g.model
	m.coins=70000
	m.service_snapshot=g._service_save_snapshot()
	ck(m.save(Contract.PRIMARY_FILE),"synthetic ordinary canary")
	var old_hash:=FileAccess.get_sha256(Contract.PRIMARY_FILE)
	m.first_guest_pending=false
	m.first_guest_start=Vector2.INF
	m.begin_decoration_session()
	ck(m.buy_parking(),"actual lot purchase")
	m.finish_decoration_session()
	ck(m.set_operating_open(true),"starter opens")
	m._spawn_walkers(1)
	var inc_id:=-1
	var occupied_cooks:=0
	for i in range(2200):
		step(g)
		if m.customers.size()==1 and m.customers[0].phase=="cooking":
			occupied_cooks+=1
			if occupied_cooks>=60:
				inc_id=int(m.customers[0].id);break
	ck(inc_id>=0,"incumbent naturally cooking before cars reserve")
	if inc_id<0:return
	m.indoor_trial_enabled=true
	ck(P.reserve_party(m,4),"A actual four-person trip")
	for i in range(65):step(g)
	ck(P.reserve_party(m,2),"B separately reserves a bay for a two-person trip")
	if m.parking_visits.size()!=2:return
	var a:Dictionary=m.parking_visits[0]
	var b:Dictionary=m.parking_visits[1]
	var a1:=int(a.id)
	var others:Array[int]=[]
	for member in P.members_of(a).slice(1):others.append(int(member.id))
	var early:Dictionary={}
	for i in range(670):
		step(g)
		for id in others:
			var companion:=outside(m,id)
			if not early.has(id) and not companion.is_empty() and m.OutsideQueue.settled(companion):
				companion.wait_seconds=m.OutsideQueue.WAIT_SECONDS-.01
				early[id]=true
		if m.indoor_trial.get("phase")=="indoor_wait" and int(m.indoor_trial.id)==a1 and P.members_of(a).slice(1).all(func(m):return m.phase=="boarded"):
			break
	var delayed:Dictionary=m.indoor_trial
	ck(delayed.get("phase")=="indoor_wait" and int(delayed.get("id",-1))==a1 and P.members_of(a)[0].phase=="reception","A1 actually waits indoors before vacancy")
	ck(P.members_of(a).slice(1).all(func(m):return m.phase=="boarded") and a.car_position.is_equal_approx(P.bay_point(int(a.bay))) and visual_count(m,a1)==1,"three companions return through their own road route; car stays and A1 has a single visual owner")
	if delayed.is_empty() or int(delayed.id)!=a1:return
	var identity:=delayed.duplicate(true)
	var at:=Vector2i(floori(identity.x),floori(identity.z))
	g.save_writes_suppressed=false
	g._toggle_edit()
	var edit=Plan.new()
	var proposal=edit.prepare(m,"rug",-1,0,at,[],Plan.Context.DECORATE)
	ck(proposal.ok and edit.commit(m,proposal),"legal rug draft")
	g._toggle_edit()
	g.save_writes_suppressed=true
	ck(not g.editing and m.indoor_trial==identity and m.item_at(at.x,at.y).kind=="rug","real Main Apply commits rug without reseating or changing clock: "+str(m.last_error))
	var good:=FileAccess.get_sha256(V.PATH)
	ck(not good.is_empty() and FileAccess.get_sha256(Contract.PRIMARY_FILE)==old_hash,"composed canonical file committed without changing old bytes")
	if good.is_empty() or g.editing:return
	var file:=FileAccess.open(OBS,FileAccess.WRITE)
	if file==null:ck(false,"synthetic observation writable");return
	file.store_string(JSON.stringify({"sha":good,"canary":old_hash,"a":a1,"companions":others,"b":b.id,"a_bay":a.bay,"b_bay":b.bay,"at":[identity.x,identity.z],"wait":identity.wait_seconds,"inc":inc_id,"served":m.served},"",true,true))
	file.close()
func read(g):
	var exp=JSON.parse_string(FileAccess.get_file_as_string(OBS))
	var recovered:bool=not g.save_recovery_blocked and g.startup_save_source==V.PATH
	ck(recovered and exp is Dictionary,"unmodified Main startup path restores one composed native snapshot")
	if not recovered or not exp is Dictionary:return
	var m=g.model
	var a=P.member_owner(m,int(exp.a))
	var b=P.member_owner(m,int(exp.b))
	var have_all:=true
	for id in exp.companions:
		var early:=P.member_owner(m,int(id))
		if early.is_empty() or int(early.car.id)!=int(exp.a) or early.member.phase!="boarded":have_all=false
	var r:Dictionary=m.indoor_trial
	ck(not a.is_empty() and not b.is_empty() and have_all and int(a.car.bay)==int(exp.a_bay) and int(b.car.bay)==int(exp.b_bay),"all four A and both B passengers are restored to separate original bays")
	if a.is_empty() or b.is_empty() or not have_all or r.is_empty():return
	var foot:=Vector2(float(r.x),float(r.z))
	ck(r.phase=="indoor_wait" and int(r.id)==int(exp.a) and absf(float(r.wait_seconds)-float(exp.wait))<1e-9 and foot.is_equal_approx(Vector2(float(exp.at[0]),float(exp.at[1]))) and m.item_at(floori(foot.x),floori(foot.y)).kind=="rug" and visual_count(m,int(exp.a))==1,"saved rug, waiting time, ID, position and sole body all survive")
	ck(have_all and a.member.phase=="reception","all three early companions remain aboard; A is parked")
	var payments:Dictionary={}
	var observe:=func(id:int,_amount:int):payments[id]=int(payments.get(id,0))+1
	m.meal_completed.connect(observe)
	var first_seat:=false
	var same_car_departed:=false
	var wrong:=false
	for i in range(2200):
		step(g)
		for guest in m.customers:
			if int(guest.id)==int(exp.a) and bool(guest.seated):first_seat=true
		var ow=P.member_owner(m,int(exp.a))
		if not ow.is_empty() and int(ow.car.id)!=int(exp.a):wrong=true
		if a.car.phase=="car_departing":
			same_car_departed=true
			break
	ck(first_seat and int(payments.get(int(exp.inc),0))==1,"real cashier pays incumbent once before A1 claims the free seat")
	ck(same_car_departed and not wrong and a.member.walk_position.is_equal_approx(P.door_point(int(exp.a_bay))),"same A1 returns to original door and A only then departs")
	ck(int(payments.get(int(exp.a),0))==1,"real Main pays A1 exactly once")
	m.meal_completed.disconnect(observe)
	ck(FileAccess.get_sha256(V.PATH)==str(exp.sha) and FileAccess.get_sha256(Contract.PRIMARY_FILE)==str(exp.canary),"read-only replay does not mutate either saved file")
func run():
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	var args:=OS.get_cmdline_user_args()
	if xdg.is_empty() or not "joined-saveguard" in xdg or not OS.get_user_data_dir().begins_with(xdg+"/") or not "--qualify-native-reception" in args:quit(2);return
	seed(422)
	var g=Main.new()
	root.add_child(g);g.set_process(false);g.illustration.set_process(false)
	if "write" in args:write(g)
	elif "read" in args:g.save_writes_suppressed=true;read(g)
	else:quit(2);return
	for player in g.audio_players.values():player.stop();player.stream=null
	g.settings_controls.sfx_player.stop();g.settings_controls.sfx_player.stream=null
	await create_timer(.15).timeout
	g.queue_free()
	await process_frame;await process_frame
	print("CANONICAL_MAIN_RESULT mode=",args[0]," checks=",checks," failures=",fails)
	quit(0 if fails==0 else 1)

extends SceneTree
const V20=preload("res://scripts/persistence/native_indoor_trial_save.gd")
const Model=preload("res://scripts/core/cafe_model.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const Reconcile=preload("res://scripts/gameplay/cafe_layout_reconcile.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
class Fixture extends "res://scripts/main.gd":
	func _load_startup():
		save_writes_suppressed=true
		fresh_start=true
		MinimalStart.apply(model)
var checks:=0
var failed:=0
func _initialize():run.call_deferred()
func ck(ok:bool,label:String):
	checks+=1
	if not ok:failed+=1;printerr("FAIL ",label)
func tick_model(m):
	m._arrival_elapsed=0.0
	m.tick(.1)
func place(m,kind:String,at:Vector2i,rotation:int=0)->bool:
	var planner=Plan.new()
	var q=planner.prepare(m,kind,-1,rotation,at,[],Plan.Context.DECORATE)
	return q.ok and planner.commit(m,q)
func sell(m, id:int)->bool:
	var planner=Plan.new()
	var q=planner.prepare_sell(m,id,Plan.Context.DECORATE)
	return q.ok and planner.commit(m,q)
func make_game()->Fixture:
	var game=Fixture.new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game.model.coins=10000
	return game
func dispose(game):
	for player in game.audio_players.values():player.stop();player.stream=null
	game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
	game.queue_free()
	await process_frame;await process_frame
func decorate(game):
	var m=game.model
	m.service_snapshot=game._service_save_snapshot()
	ck(m.save(Contract.PRIMARY_FILE),"stock profile canary writes before trial")
	var old_sha:=FileAccess.get_sha256(Contract.PRIMARY_FILE)
	m.indoor_trial_enabled=true
	m.first_guest_pending=false
	m.first_guest_start=Vector2.INF
	ck(m.set_operating_open(true),"open starter")
	m._spawn_walkers(1)
	for i in range(2000):
		tick_model(m)
		if m.customers.size()==1 and bool(m.customers[0].seated):break
	if m.customers.size()!=1 or not m.customers[0].seated:ck(false,"incumbent reached one seat");return
	m.cooks=0
	m._spawn_walkers(1)
	for i in range(2000):
		tick_model(m)
		if m.indoor_trial.get("phase")=="indoor_wait":break
	m.cooks=1
	if m.indoor_trial.get("phase")!="indoor_wait":ck(false,"actual waiting row created");return
	game._sync_service_guests()
	m.indoor_trial.wait_seconds=33.25
	var saved_wait:Dictionary=m.indoor_trial.duplicate(true)
	var at:=Vector2i(floori(saved_wait.x),floori(saved_wait.z))
	ck(not m._indoor_trial_exit_route(Vector2(saved_wait.x,saved_wait.z),saved_wait.origin_z).is_empty(),"original timeout exit remains available")
	game.save_writes_suppressed=false
	game._toggle_edit()
	ck(game.editing and m.decoration_session_active and m.indoor_trial==saved_wait,"opening actual Decorate freezes waiting identity and timer")
	ck(place(m,"rug",at),"harmless rug draft covers waiting floor")
	ck(m.save_data().is_empty(),"ordinary data guard remains closed")
	game._toggle_edit()
	ck(not game.editing and not m.decoration_session_active,"actual Done applies harmless rug: "+m.last_error)
	ck(m.indoor_trial==saved_wait and m.item_at(at.x,at.y).get("kind")=="rug" and m.customers.size()==1,"same guest/time, rug published, incumbent keeps unique seat")
	var committed_sha:=FileAccess.get_sha256(V20.PATH)
	ck(not committed_sha.is_empty() and FileAccess.get_sha256(Contract.PRIMARY_FILE)==old_sha,"private file committed; ordinary bytes unchanged")
	var reloaded:Variant=V20.open_trial(Model,true)
	ck(reloaded!=null and reloaded.indoor_trial==saved_wait and reloaded.item_at(at.x,at.y).get("kind")=="rug","reloaded rug and exact attendee")
	game._toggle_edit()
	ck(sell(m,int(m.item_at(at.x,at.y).id)) and place(m,"plant",at),"solid obstruction staged in real draft")
	game._toggle_edit()
	ck(game.editing and m.decoration_session_active and m.last_error.contains("Indoor guest"),"actual Done refuses occupied geometry: "+m.last_error)
	ck(m.indoor_trial==saved_wait and FileAccess.get_sha256(V20.PATH)==committed_sha and FileAccess.get_sha256(Contract.PRIMARY_FILE)==old_sha,"rejected changes no waiter or save bytes")
	game._cancel_edit()
	ck(not game.editing and m.indoor_trial==saved_wait and m.item_at(at.x,at.y).get("kind")=="rug","Cancel restores prior rug and exact attendee")
	game._toggle_edit()
	ck(DirAccess.make_dir_absolute(V20.PATH+".tmp")==OK,"simulate cannot-open temp path")
	game._toggle_edit()
	ck(game.editing and m.indoor_trial==saved_wait and FileAccess.get_sha256(V20.PATH)==committed_sha,"atomic write failure keeps Decorate open and preserves file")
	ck(DirAccess.remove_absolute(V20.PATH+".tmp")==OK,"dispose empty failure fixture")
	game._cancel_edit()

func detached_retry(game):
	var m=game.model
	m.first_guest_pending=false
	m.first_guest_start=Vector2.INF
	if not m.set_operating_open(true):ck(false,"retry starter opens");return
	m._spawn_walkers(1)
	var cooking:=false
	for i in range(2800):
		m._arrival_elapsed=0.0
		game._sync_staff_duty()
		game._tick_live_service(.1)
		game._animate_staff(.1,true)
		for w in game.staff_states:
			if w.job_kind=="cook" and int(w.job_step)==1 and float(w.job_elapsed)>.5:cooking=true
		if cooking:break
	if not cooking:ck(false,"natural Main cook is doing real work");return
	game._toggle_edit()
	var stove:Dictionary=m.items.filter(func(item):return item.kind=="stove")[0].duplicate(true)
	ck(sell(m,int(stove.id)),"real draft removes active stove")
	game._toggle_edit()
	var hold:Dictionary=m.service_snapshot.get("layout_hold",{})
	if hold.is_empty() or hold.guests.is_empty():ck(false,"real Main Apply detached the active service: "+m.last_error);return
	ck(not game.editing and not hold.staff.is_empty() and not hold.hosts.is_empty(),"real detached guest/worker/host exist")
	var original_token:int=hold.guests[0].token
	var original_visit:int=hold.guests[0].id
	m.begin_decoration_session()
	ck(place(m,"stove",Vector2i(int(stove.x),int(stove.z)),int(stove.rot)),"real planner adds compatible replacement")
	# Stage a solid object far from service, testing the retained-body gate
	# rather than an existing owner or a globally unreachable room.
	var ob:=Vector2i(7,7)
	ck(place(m,"plant",ob),"real planner places detached unrelated solid item")
	m.finish_decoration_session()
	m.indoor_trial_enabled=true
	var native_gate:Callable=game._indoor_layout_preflight()
	var baseline:Dictionary=Reconcile.plan(m,m.items,game._service_save_snapshot(),native_gate)
	ck(bool(baseline.ok) and not baseline.get("service",{}).has("layout_hold"),"same geometry without visitor can release real hold: "+str(baseline.get("error","")))
	var e:Dictionary=m.boundary_entries()[0]
	var p:=Vector2(ob)+Vector2(.5,.5)
	var id:int=m._next_customer_id
	m._next_customer_id+=1
	m.indoor_trial={"id":id,"phase":"indoor_wait","x":p.x,"z":p.y,"heading":Vector2.RIGHT,"wait_seconds":8.0,
		"origin_z":m.OutsideQueue.END,"entry_cell":e.cell,"entry_outside":e.outside,"entry_direction":e.direction,
		"route":[p],"route_index":1,"seated":false,"waiting":true,"table_id":-1,"chair_id":-1}
	var denied:Dictionary=Reconcile.plan(m,m.items,game._service_save_snapshot(),native_gate)
	ck(not denied.ok and str(denied.error).contains("Indoor guest"),"native preflight specifically denies blocked visitor")
	var with_visitor:Array=game._layout_capacity_signature()
	game._retry_layout_holds()
	ck(m.service_snapshot.has("layout_hold") and game._layout_retry_signature==with_visitor,"real retry remembers denial and retains hold")
	m.indoor_trial.wait_seconds+=1.0
	ck(game._layout_capacity_signature()==with_visitor,"wait clock does not churn retry key")
	# Test seam places the same guest at the end of its exit route; the
	# unmodified runtime exit-step still owns the actual disappearance.
	m.indoor_trial.phase="walk_out"
	m.indoor_trial.x=m.ARRIVAL_LANE_X
	m.indoor_trial.z=m.OutsideQueue.END
	m.indoor_trial.route=[Vector2(m.ARRIVAL_LANE_X,m.OutsideQueue.END)]
	m.indoor_trial.route_index=0
	m._indoor_trial_step(.1)
	var after_departure:Array=game._layout_capacity_signature()
	ck(m.indoor_trial.is_empty() and after_departure.slice(0,-1)==with_visitor.slice(0,-1) and after_departure!=with_visitor,"visitor retires; only waiter key changes, no navigation/duty/service change")
	game._retry_layout_holds()
	ck(not m.service_snapshot.has("layout_hold") and int(game.service_guests[original_visit].token)==original_token,"same real work and token rebind after visitor retirement")
func run():
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	if xdg.is_empty() or not OS.get_user_data_dir().begins_with(xdg+"/") or not "saveguard" in xdg:
		quit(2);return
	var g:=make_game();decorate(g);await dispose(g)
	var h:=make_game();detached_retry(h);await dispose(h)
	print("INDOOR_DECORATE_RETRY_RESULT ",checks," failures=",failed)
	quit(0 if failed==0 else 1)


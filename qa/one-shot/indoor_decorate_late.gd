extends SceneTree
const V20=preload("res://scripts/persistence/native_indoor_trial_save.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
class Fixture extends "res://scripts/main.gd":
	var recovered:=false
	func _load_startup():
		save_writes_suppressed=true
		if "cold" in OS.get_cmdline_user_args():
			var loaded:Variant=IndoorTrialSave.open_trial(Model,true)
			if loaded!=null:
				model=loaded;recovered=true;return
		fresh_start=true
		MinimalStart.apply(model)
var failures:=0
var checks:=0
func _initialize():run.call_deferred()
func ck(ok:bool,label:String):
	checks+=1
	if not ok:failures+=1;printerr("FAIL ",label)
func step(g):
	g.model._arrival_elapsed=0.0
	g._sync_staff_duty()
	g._tick_live_service(.1)
	g._animate_staff(.1,true)
func prepare(game):
	var m=game.model
	m.coins=10000
	m.service_snapshot=game._service_save_snapshot()
	ck(m.save(Contract.PRIMARY_FILE),"create stock canary in disposable profile")
	m.indoor_trial_enabled=true
	m.first_guest_pending=false;m.first_guest_start=Vector2.INF
	ck(m.set_operating_open(true),"open fresh starter")
	m._spawn_walkers(1)
	var trigger:=false
	var winner:=0
	var occupied_cooking_ticks:=0
	for i in range(2000):
		step(game)
		if m.customers.size()==1 and m.customers[0].phase=="cooking":
			occupied_cooking_ticks+=1
			if occupied_cooking_ticks>=200:
				trigger=true;winner=int(m.customers[0].id);break
	ck(trigger,"real first guest has cooked twenty seconds before second leaves street endpoint")
	if not trigger:return
	m._spawn_walkers(1)
	for i in range(1400):
		step(game)
		if m.indoor_trial.get("phase")=="indoor_wait":break
	ck(m.indoor_trial.get("phase")=="indoor_wait" and m.customers.size()==1 and m.customers[0].id==winner,"late natural arrival reaches hold before real incumbent pays")
	if m.indoor_trial.is_empty():return
	var waiter:Dictionary=m.indoor_trial.duplicate(true)
	var at:=Vector2i(floori(waiter.x),floori(waiter.z))
	game.save_writes_suppressed=false
	game._toggle_edit()
	var planner=Plan.new()
	var plan=planner.prepare(m,"rug",-1,0,at,[],Plan.Context.DECORATE)
	ck(plan.ok and planner.commit(m,plan),"stage harmless rug after late actual arrival")
	game._toggle_edit()
	ck(not game.editing and m.indoor_trial==waiter and FileAccess.file_exists(V20.PATH),"actual Apply writes same natural wait without advancing clock")
	print("NATURAL_WAIT_CHECKPOINT id=",waiter.id," age=",waiter.wait_seconds," incumbent=",winner," phase=",m.customers[0].phase)
func cold(game,sha:String,normal_sha:String):
	var m=game.model
	ck(game.recovered and m.indoor_trial.get("phase")=="indoor_wait" and m.customers.size()==1,"new process boots Main from actual Decorate save")
	if failures:return
	var waiting:Dictionary=m.indoor_trial.duplicate(true)
	var wanted:int=waiting.id
	var old:int=m.customers[0].id
	var chair:int=m.customers[0].chair_id
	var money:int=m.total_earned
	var p:=Vector2i(floori(waiting.x),floori(waiting.z))
	ck(m.item_at(p.x,p.y).get("kind")=="rug","real Main restores rug plus standing actor's same cell")
	var paid:=false
	var sat:=false
	var doubled:=false
	var timeout:=false
	for i in range(1400):
		step(game)
		timeout=timeout or m.indoor_trial.get("phase")=="walk_out"
		for g in m.customers:
			if int(g.id)==old and bool(g.get("paid",false)):paid=true
			if int(g.id)==wanted:
				doubled=doubled or m.customers.any(func(c):return int(c.id)==old and bool(c.get("seated",false)) and int(c.chair_id)==chair)
				if bool(g.get("seated",false)) and int(g.chair_id)==chair:sat=true
		if sat:break
	ck(paid and m.total_earned>money,"natural cashier finishes original customer's transaction")
	ck(sat and not doubled and not timeout and m.indoor_trial.is_empty(),"same waiter takes original seat after entitlement released, no duplicate or timeout")
	ck(FileAccess.get_sha256(V20.PATH)==sha and FileAccess.get_sha256(Contract.PRIMARY_FILE)==normal_sha,"separate Main replay does not rewrite either file")
	print("NATURAL_WAIT_REOPEN started_age=",waiting.wait_seconds," paid=",paid," seated=",sat)
func run():
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	if xdg.is_empty() or not OS.get_user_data_dir().begins_with(xdg+"/") or not "saveguard" in xdg:quit(2);return
	var sha:=FileAccess.get_sha256(V20.PATH)
	var normal_sha:=FileAccess.get_sha256(Contract.PRIMARY_FILE)
	var g=Fixture.new()
	root.add_child(g);g.set_process(false);g.illustration.set_process(false)
	if "cold" in OS.get_cmdline_user_args():cold(g,sha,normal_sha)
	else:prepare(g)
	for player in g.audio_players.values():player.stop();player.stream=null
	g.settings_controls.sfx_player.stop();g.settings_controls.sfx_player.stream=null
	g.queue_free()
	await process_frame;await process_frame
	print("NATURAL_INDOOR_MAIN_RESULT ",checks," failures=",failures)
	quit(0 if failures==0 else 1)


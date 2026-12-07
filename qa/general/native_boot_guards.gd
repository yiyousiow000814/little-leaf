extends SceneTree
const Main=preload("res://scripts/main.gd")
const Model=preload("res://scripts/core/cafe_model.gd")
const P=preload("res://scripts/world/cafe_parking.gd")
const V=preload("res://scripts/persistence/native_indoor_trial_save.gd")
const S=preload("res://scripts/minimal_start.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
var n:=0
var failures:=0
func _initialize():run.call_deferred()
func ck(ok:bool,label:String):
	n+=1
	print(("PASS " if ok else "FAIL ")+label)
	if not ok:failures+=1
func old_cancelled_stock()->bool:
	var m=Model.new()
	S.apply(m)
	m.first_guest_pending=false;m.first_guest_start=Vector2.INF
	m.coins=70000
	m.begin_decoration_session()
	if not m.buy_parking():return false
	m.finish_decoration_session()
	if not m.set_operating_open(true) or not P.reserve(m):return false
	if not m.set_operating_open(false):return false
	for i in range(800):
		P.advance(m,.1)
		if not m.parking_visits.is_empty() and m.parking_visits[0].phase=="car_departing":
			ck(not m.parking_visits[0].has("members") and int(m.parking_visits[0].walk_index)==0,"real stock car canceled before any guest disembarks")
			return m.save(Contract.PRIMARY_FILE)
	return false
func prepare_mode(mode:String):
	if mode in ["legacy","corrupt"]:
		ck(old_cancelled_stock(),"synthetic existing v1 with live canceled departure")
	if mode=="corrupt":
		var f:=FileAccess.open(V.PATH,FileAccess.WRITE)
		f.store_string("{");f.close()
func inspect_main(g,mode:String,old_sha:String,v20_sha:String):
	var m=g.model
	match mode:
		"fresh":
			ck(g.fresh_start and m.indoor_trial_enabled and not g.save_recovery_blocked,"real default Main uses fresh opt-in only in guarded profile")
			var test:=Model.new()
			S.apply(test)
			test.items.clear()
			test.items.append({"id":98,"kind":"table","x":2,"z":5,"rot":0})
			ck(test.segment_blocked(Vector2(.5,5.5),Vector2(4.5,5.5))==false and not test._indoor_save_segment_clear(Vector2(.5,5.5),Vector2(4.5,5.5)),"wall-clear forged path through real intermediate table rejected")
		"legacy":
			ck(not g.save_recovery_blocked and m.indoor_trial_enabled and g.startup_save_source==ProjectSettings.globalize_path(Contract.PRIMARY_FILE) and m.parking_visits.size()==1,"opt-in only after real ordinary native read")
			ck(not P.reserve_party(m,2),"new v2 party deferred while old car still in service")
			ck(g._save(),"actual native Main writer preserves old canceled passenger-free car")
			var raw=JSON.parse_string(FileAccess.get_file_as_string(V.PATH))
			ck(raw is Dictionary and raw.base.parking.format==P.FORMAT and raw.base.parking.visits.size()==1,"native envelope keeps entire v1 parking section")
			var cash:int=m.coins
			g._toggle_edit()
			m.coins+=100
			ck(g._save(),"actual native Main saves during unresolved Decorate")
			raw=JSON.parse_string(FileAccess.get_file_as_string(V.PATH))
			ck(g.editing and raw is Dictionary and int(raw.base.coins)==cash,"native draft writer preserves committed baseline, not draft geometry or wallet")
			ck(FileAccess.get_sha256(Contract.PRIMARY_FILE)==old_sha,"legacy original remains unchanged")
		"corrupt":
			ck(g.save_recovery_blocked and g.paused and g.startup_save_source==V.PATH,"corrupt preferred native file stops boot instead of falling back")
			g._save()
			ck(FileAccess.get_sha256(Contract.PRIMARY_FILE)==old_sha and FileAccess.get_sha256(V.PATH)==v20_sha,"recovery cannot mutate original paths")
		"drop":
			ck(not m.indoor_trial_enabled and g.fresh_start,"without explicit capability default native startup unchanged")
func run():
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	if xdg.is_empty() or not "joined-saveguard" in xdg or not OS.get_user_data_dir().begins_with(xdg+"/"):quit(2);return
	var args:=OS.get_cmdline_user_args()
	var mode:=args[0]
	prepare_mode(mode)
	var p:=FileAccess.get_sha256(Contract.PRIMARY_FILE)
	var v:=FileAccess.get_sha256(V.PATH)
	var g=Main.new()
	root.add_child(g)
	g.set_process(false);g.illustration.set_process(false)
	inspect_main(g,mode,p,v)
	for a in g.audio_players.values():
		a.stop();a.stream=null
	g.settings_controls.sfx_player.stop();g.settings_controls.sfx_player.stream=null
	await create_timer(.15).timeout
	g.queue_free()
	await process_frame;await process_frame
	print("NATIVE_BOOT_GUARDS mode=",mode," checks=",n," failures=",failures)
	quit(0 if failures==0 else 1)

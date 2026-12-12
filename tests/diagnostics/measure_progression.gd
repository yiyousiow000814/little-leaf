extends SceneTree
## Full controller, pinned service clock. Explicit disposable files only.
const Main=preload("res://scripts/main.gd")
const Minimal=preload("res://scripts/minimal_start.gd")
const Rules=preload("res://scripts/gameplay/cafe_progression.gd")
const PATH="user://economy-inflight.json"
class Fixture extends Main:
	var resume=false
	var policy={}
	func _load_startup():
		save_writes_suppressed=true
		MinimalStart.apply(model)
		if not policy.is_empty():assert(model.enable_economy_review(policy))
		fresh_start=not resume
		if resume:assert(model.load_save(PATH),model.last_error)

func _initialize():
	run.call_deferred()

func make_fixture():
	return Fixture.new()

func start(policy, resume=false):
	var g=make_fixture()
	g.policy=policy
	g.resume=resume
	root.add_child(g)
	g.set_process(false)
	g.illustration.set_process(false)
	g.settings_controls.sfx_enabled=false
	g.paused=false
	assert(g.model.set_operating_open(true))
	return g

func advance(g,seconds):
	for i in range(seconds*10):
		g._sync_staff_duty()
		g._tick_live_service(.1)
		g._animate_staff(.1,true)
		g.animation_time+=.1

func persist(g):
	g.model.service_snapshot=g._service_save_snapshot()
	assert(g.model.save(PATH),g.model.last_error)
	g.queue_free()
	await process_frame
	await process_frame

func run():
	if not "saveguard" in OS.get_user_data_dir() or not OS.is_debug_build():
		quit(2)
		return
	var policy=JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/economy-policy.json"))
	var manual=start(policy)
	var wallet=manual.model.coins
	var mess=manual.floor_tasks.spawn(Vector2i(4,6),"banana")
	var identity=manual.ground_mess_identity("floor",mess)
	assert(manual.interaction.manual_cleanup._complete(identity))
	assert(not manual.interaction.manual_cleanup._complete(identity))
	await persist(manual)
	manual=start(policy,true)
	assert(manual.model.restaurant.manual==1 and manual.model.restaurant.xp==1 and manual.model.coins==wallet+1)
	print("MANUAL_RELOAD_OK")
	await persist(manual)
	for legacy in [false,true]:
		var g=start({} if legacy else policy)
		# Foundation owns recipe definitions and binds the snapshot on admission.
		if "service_menu" in g:
			assert(g.service_menu.configure({"meal":{"id":"toast","prep_seconds":10.0}}))
		advance(g,90)
		if "service_menu" in g:
			assert(g.service_guests.values()[0].recipes.meal.id=="toast")
			assert(g.service_menu.configure({"meal":{"id":"soup","prep_seconds":12.0}}))
		assert(g.model.served==0 and g.model.customers.any(func(c):return c.phase=="cooking"))
		var cash=g.model.coins
		await persist(g)
		var next=policy.duplicate(true)
		next.reward=7
		g=start(next,true)
		if "service_menu" in g:
			assert(g.service_guests.values()[0].recipes.meal.id=="toast")
			assert(g.service_menu.configure({"meal":{"id":"soup","prep_seconds":12.0}}))
			print("MENU_SNAPSHOT_OK")
		assert(g.model.coins==cash and g.model.restaurant.xp==0)
		advance(g,120)
		var first=0 if legacy else 5
		assert(g.model.served==1 and g.model.restaurant.xp==first)
		await persist(g)
		g=start(next,true)
		assert(g.model.restaurant.xp==first)
		advance(g,900)
		assert(g.model.restaurant.xp==first+7*(g.model.served-1))
		assert(Rules.goals(g.model)[1].unlocked)
		print("RELOAD ",legacy," ",g.model.served," ",g.model.restaurant.xp)
		await persist(g)
	var broken=start({})
	var m=broken.model
	m.set_operating_open(false)
	m.coins=10000
	assert(m.expand() and m.remove(1) and m.coins==110)
	await persist(broken)
	var restored=Fixture.new()
	restored.policy=policy
	restored.resume=true
	root.add_child(restored)
	restored.set_process(false)
	restored.illustration.set_process(false)
	restored.settings_controls.sfx_enabled=false
	m=restored.model
	assert(not m.set_operating_open(true))
	restored._toggle_edit()
	assert(Rules.replace_missing(m,"stove",Vector2i(8,1),0,240))
	restored._toggle_edit()
	assert(not restored.editing and m.set_operating_open(true))
	advance(restored,240)
	assert(m.restaurant.principal==190 and m.restaurant.xp==5)
	m.service_snapshot=restored._service_save_snapshot()
	assert(m.save("user://review-outstanding.json"))
	await persist(restored)
	restored=start(policy,true)
	m=restored.model
	advance(restored,1000)
	assert(m.restaurant.principal==0 and m.restaurant.financed.is_empty())
	assert(m.coins-m.wages_due==m.total_earned-240-m.total_wages_paid-m.wages_due)
	assert(m.restaurant.xp==5*m.served)
	print("RECOVERED ",m.served," ",m.coins," ",m.wages_due)
	await persist(restored)
	print("PROGRESSION_OK")
	quit()

extends SceneTree
## Run from tools/qualification/economy_probe.py in a disposable profile.
const Main = preload("res://scripts/main.gd")
const First = preload("res://scripts/gameplay/cafe_first_guest.gd")
const STEP = 0.1

class Fixture extends Main:
	var layout: String
	var capital := 0
	var policy := {}
	var substitution := ""
	var slot := -1
	func _load_startup():
		save_writes_suppressed = true
		fresh_start = true
		MinimalStart.apply(model)
		if not policy.is_empty():
			assert(model.enable_economy_review(policy))
		capital = model.coins
		var mature = layout in ["mature", "team", "cleaner"]
		if mature or layout in ["chef", "land", "waiter"]:
			capital = 15000
		if layout == "debt":
			capital = 0
		model.coins = capital
		if mature or layout in ["sparse", "slow", "seat", "far", "stove", "chef", "waiter", "land"]:
			var cell = Vector2i(3, 6) if layout == "far" else Vector2i(6, 5)
			assert(model.place("table_set", cell.x, cell.y, 0), model.last_error)
		if mature or layout in ["stove", "chef"]:
			assert(model.place("stove", 7, 1, 0), model.last_error)
		if mature or layout == "chef":
			assert(model.hire_staff("chef"), model.last_error)
		if mature:
			for cell in [Vector2i(3, 6), Vector2i(6, 2), Vector2i(9, 5)]:
				assert(model.place("table_set", cell.x, cell.y, 0), model.last_error)
		if layout == "cleaner":
			assert(model.hire_staff("cleaner"), model.last_error)
		if layout in ["waiter", "team"]:
			assert(model.hire_staff("waiter"), model.last_error)
		if layout == "land":
			assert(model.expand(), model.last_error)
		if layout == "substitution":
			# Same placement and operating cash. Purchase cost is evaluated separately.
			slot = model._next_item_id
			assert(model.place(substitution, 7, 1, 0), model.last_error)
			model.coins = capital
		if layout == "decor":
			assert(model.place("plant", 1, 1, 0), model.last_error)

var payments := []
var elapsed := 0
func _initialize():
	run.call_deferred()

func run():
	var args = OS.get_cmdline_user_args()
	if not OS.is_debug_build():
		quit(2)
		return
	var game = Fixture.new()
	game.layout = args[0]
	if game.layout == "substitution":
		game.substitution = args[3]
	elif args.size() == 4:
		game.policy = JSON.parse_string(FileAccess.get_file_as_string(args[3]))
		assert(not game.policy.is_empty())
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game.paused = false
	game.settings_controls.sfx_enabled = false
	var m = game.model
	m.set_operating_open(true)
	seed(int(args[1]))
	m._arrival_elapsed = randf_range(0.0, 3.9) if int(args[1]) else 0.0
	m.meal_completed.connect(func(id, amount): payments.append([elapsed, id, amount]))
	var samples := []
	var busy := {}
	var orders := {}
	var occupied := 0
	var installed = m.items.duplicate(true) if game.slot >= 0 else []
	var start = m.coins
	var clock = Time.get_ticks_msec()
	for i in range(int(args[2]) * 10):
		elapsed = i + 1
		game._sync_staff_duty()
		if m.first_guest_pending and m._arrival_elapsed + STEP + 0.000001 >= m.ARRIVAL_INTERVAL:
			m.first_guest_start = First.offscreen_start(game)
		if game.layout == "sparse":
			m._arrival_elapsed -= STEP * 0.75
		game._tick_live_service(STEP)
		if game.layout == "slow":
			for guest in m.customers:
				if guest.phase == "eating" and not guest.has("extended"):
					guest.duration *= 1.5
					guest.extended = true
		game._animate_staff(STEP, true)
		game.animation_time += STEP
		if elapsed % 10 == 0:
			for guest in m.customers:
				if guest.seated:
					occupied += 1
				if guest.phase == "ordering" and not orders.has(guest.id):
					orders[guest.id] = elapsed
			for worker in game.staff_states:
				if worker.job_kind != "":
					busy[worker.role] = busy.get(worker.role, 0) + 1
		if elapsed % 600 == 0:
			samples.append([m.served, m.total_earned, m.total_wages_paid, m.wages_due, m.coins,
				m._next_customer_id - 1, m.total_cleaned])
	print("ECONOMY ", JSON.stringify({"layout":game.layout, "seed":int(args[1]),
		"installed":installed, "slot":game.slot, "product":m.get_item(game.slot).kind if game.slot >= 0 else "",
		"capital":game.capital, "start":start, "payments":payments, "samples":samples,
		"orders":orders, "occupied":occupied, "busy":busy, "duty":m.duty_counts, "catalog":m.catalog, "parcels":m.expansion_parcels(),
		"xp":m.restaurant.get("xp",0), "ms":Time.get_ticks_msec() - clock}))
	for player in game.audio_players.values():
		player.stop()
		player.stream = null
	game.settings_controls.sfx_player.stop()
	game.settings_controls.sfx_player.stream = null
	for tween in get_processed_tweens():
		tween.kill()
	game.queue_free()
	await process_frame
	await process_frame
	quit()

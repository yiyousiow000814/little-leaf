extends SceneTree

const Game = preload("res://scripts/main.gd")
var failures: Array[String] = []
var checks := 0

func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures.append(label)
		printerr(label)

func homes(game) -> Array:
	var result := []
	for worker in game.staff_states:
		result.append([worker.role, worker.idle_home_id, worker.idle_home_cell])
	return result

func same_as_full_scan(game, label: String) -> void:
	game._refresh_idle_homes()
	var retained := homes(game)
	game.idle_home_revision = -1
	game._refresh_idle_homes()
	check(retained == homes(game), label + ": same assignments as forced full scan")

# The model allows a synchronous subscriber to change installed furniture
# without notifying again. It must not strand a resting worker in that cell.
func raw_layout_edit(game, worker, during_signal: bool) -> void:
	var home: Vector2i = worker.idle_home_cell
	var plant := {"kind": "plant", "x": home.x, "z": home.y, "rot": 0, "id": 4444}
	var rev: int = game.model.revision
	if during_signal:
		game.model.changed.connect(func(): game.model.items.append(plant), CONNECT_ONE_SHOT)
	else:
		game.model.items.append(plant)
	game._change_staff_duty("waiter", -1)
	game._refresh_idle_homes()
	var ordinary: Vector2i = worker.idle_home_cell
	game.idle_home_revision = -1
	game._refresh_idle_homes()
	check(game.model.revision == rev + 1, "unnotified furniture is not a second model revision")
	check(not game._staff_walkable(home) and ordinary != home and ordinary == worker.idle_home_cell,
		"current layout wins over a retained assignment: callback=" + str(during_signal))
	game.model.items.erase(plant)
	game.idle_home_revision = -1
	game._change_staff_duty("waiter", 1)
	game._refresh_idle_homes()

func _initialize():
	run.call_deferred()

# A genuine layout rebuild, unlike a waiter-only duty toggle, must examine
# the current furniture. Compare the entire ordered set, not just its size.
func check_standby_geometry():
	var game = Game.new()
	var m = game.model
	m.routing_enabled = true
	for rotation in range(4):
		for rug_first in [false, true]:
			for open_door in [false, true]:
				var collision = [
					{"id":31,"kind":"table","x":5,"z":4,"rot":0},
					{"id":32,"kind":"rug","x":5,"z":4,"rot":0}]
				if rug_first: collision.reverse()
				m.items.assign(collision + [
					{"id":33,"kind":"chair","x":6,"z":4,"rot":rotation},
					{"id":34,"kind":"bin","x":4,"z":2,"rot":rotation},
					{"id":35,"kind":"register","x":7,"z":2,"rot":rotation},
					{"id":36,"kind":"stove","x":2,"z":6,"rot":rotation}])
				m.built_walls.assign([{"axis":"x","x":3,"z":3,"id":1,"height":"full","material":"sage_panels"}])
				m.wall_attachments.clear()
				if open_door:
					var host = m.OpeningGeometry.Walls.identity(m.built_walls[0])
					m.wall_attachments.assign([{"id":1,"kind":"door","wall_ids":[host],"offset":0.5,"width":0.7}])
				m.revision += 1
				for active in [false, true]:
					if active: m.begin_routing()
					check((m.active_routes != null) == active, "cover live and standalone route owners")
					var reached = m.path_tree_from(Game.Model.ENTRY_LANDING)
					var first: Array[Vector2i] = []
					var partial := {}
					for z in range(m.depth):
						for x in range(2,m.width-1):
							var cell := Vector2i(x,z)
							if not reached.has(cell): continue
							if (x+z)%3!=0: partial[cell]=true
							if game._standby_cell_static(cell): first.append(cell)
					var actual = game._standby_cells_for_new_layout(reached)
					check(actual==first and not first.is_empty(),"first occupant, stove/bin/register facing, door and ranking "+str([rotation,rug_first,open_door,active]))
					var filtered: Array[Vector2i] = []
					for cell in first:
						if partial.has(cell): filtered.append(cell)
					check(game._standby_cells_for_new_layout(partial)==filtered,"only originally reachable ordered cells")
					if active: m.end_routing()
	game.free()

func run():
	check_standby_geometry()
	var game = Game.new()
	game.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(game)
	check(game.save_writes_suppressed and OS.get_environment("XDG_DATA_HOME") != "", "isolated test profile")
	game.model.coins = 1000000
	game._hire_staff("waiter")
	game._hire_staff("cleaner")
	game._refresh_idle_homes()
	var waiter = game.staff_states.filter(func(s): return s.role == "waiter")[-1]
	var original := homes(game)
	var rev: int = game.model.revision
	var dirty: int = game.platform_dirty_generation
	game._change_staff_duty("waiter", -1)
	check(game.model.revision == rev + 1 and game.platform_dirty_generation == dirty + 1, "ordinary model and save observers see the accepted shift")
	check(game.idle_home_revision == game.model.revision and homes(game) == original, "waiter rests without invalidating assigned homes")
	check(not waiter.on_duty, "idle waiter actually comes off duty")
	same_as_full_scan(game, "waiter off")
	game._change_staff_duty("waiter", 1)
	check(waiter.on_duty and game.idle_home_revision == game.model.revision, "waiter immediately returns to duty")
	waiter.job_kind = "deliver_meal"
	game._change_staff_duty("waiter", -1)
	check(waiter.on_duty and waiter.duty_pending and waiter.job_kind == "deliver_meal", "worker retains custody of an in-flight job")
	waiter.job_kind = ""
	game._sync_staff_duty()
	check(not waiter.on_duty and not waiter.duty_pending and game.idle_home_revision == game.model.revision, "finishing that job does not invalidate every home")
	game._change_staff_duty("waiter", 1)
	var cleaner = game.staff_states.filter(func(staff): return staff.role == "cleaner")[-1]
	var cleaner_coins: int = game.model.coins
	check(game.model.duty_targets.cleaner == 2 and cleaner.on_duty, "fixture has two employed cleaners")
	game._change_staff_duty("cleaner", -1)
	check(game.model.duty_targets.cleaner == 1 and not cleaner.on_duty, "last hired cleaner can rest, core cleaner remains")
	check(game.idle_home_revision != game.model.revision, "effective cleaner release invalidates sink reservation")
	same_as_full_scan(game, "cleaner off")
	rev = game.model.revision
	game._change_staff_duty("cleaner", -1)
	check(game.model.revision == rev and game.model.duty_targets.cleaner == 1 and
		game.model.last_error == "Keep one core worker on duty", "core cleaner cannot be taken off duty")
	game._change_staff_duty("cleaner", 1)
	check(game.model.duty_targets.cleaner == 2 and cleaner.on_duty and game.model.coins == cleaner_coins,
		"resting cleaner resumes immediately without a hiring fee")
	check(game.idle_home_revision != game.model.revision, "effective cleaner resumption invalidates sink reservation")
	same_as_full_scan(game, "cleaner resumes")
	rev = game.model.revision
	game._change_staff_duty("cleaner", 1)
	check(game.model.revision == rev and game.model.duty_targets.cleaner == 2 and
		game.model.last_error == "Everyone is already on duty", "resuming beyond the hired roster is refused")
	# An effective chef change must release/reassign the stove. Seed two
	# workers, independently of this test restaurant's purchase entitlement.
	game.model.cooks += 1
	game.model.duty_targets.chef += 1
	game._update_people()
	game._sync_staff_duty()
	game._refresh_idle_homes()
	game._change_staff_duty("chef", -1)
	check(game.idle_home_revision != game.model.revision, "effective chef release invalidates stove reservation")
	same_as_full_scan(game, "chef off")
	rev = game.model.revision
	game._change_staff_duty("cashier", -1)
	check(game.model.revision == rev and game.idle_home_revision == rev, "rejected included-cashier request changes no generation")
	# A nested edit during changed.emit is a second, material revision.
	var attempted := [false]
	var placed := [false]
	game.model.changed.connect(func():
		if attempted[0]:
			return
		attempted[0] = true
		for z in game.model.depth:
			for x in game.model.width:
				if game.model.can_place("plant", x, z):
					placed[0] = game.model.place("plant", x, z)
					return
	, CONNECT_ONE_SHOT)
	rev = game.model.revision
	game._change_staff_duty("waiter", -1)
	check(placed[0] and game.model.revision == rev + 2, "real nested layout purchase completed")
	check(game.idle_home_revision != game.model.revision, "duty return does not swallow nested edit")
	same_as_full_scan(game, "nested layout edit")
	game.idle_home_revision = -1
	game._change_staff_duty("waiter", 1)
	check(game.idle_home_revision != game.model.revision, "already invalid assignment is not marked fresh")
	same_as_full_scan(game, "pre-existing invalidation")
	raw_layout_edit(game, waiter, false)
	raw_layout_edit(game, waiter, true)
	print("SHIFT_HOME_RESULT ", JSON.stringify({"checks": checks, "failures": failures}))
	game.queue_free()
	await process_frame
	quit(0 if failures.is_empty() else 1)

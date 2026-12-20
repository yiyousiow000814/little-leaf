extends SceneTree
## Run with tests staged under the game project. No save, network, or GPU readback.
const Book = preload("res://scripts/rendering/daybook_layers.gd")
const Frames = preload("res://scripts/rendering/asset_frames.gd")
var failures := []
var checks := 0


func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:failures.append(label)


func signature(book, turn: int) -> String:
	var names := {}
	for name in book._bank.cells:names[book._bank.cells[name]] = name
	var frames := []
	for tick in Book.END_TICK:
		var slots: Dictionary = book.cells(turn, tick)
		var layers := []
		for slot in slots:layers.append([slot, names[slots[slot]]])
		frames.append(layers)
	return JSON.stringify(frames).sha256_text()


func check_art(a, b) -> void:
	var pages := {}
	check(a._bank.cells.size() == b._bank.cells.size(), "same cell count")
	for key in a._bank.cells:
		var lhs = a._bank.cells[key]
		var rhs = b._bank.cells.get(key)
		if rhs == null:
			check(false, "missing " + str(key))
			continue
		check(lhs.bounds == rhs.bounds and lhs.region == rhs.region and lhs.anchors == rhs.anchors,"geometry " + str(key))
		if not pages.has(lhs.alpha):
			pages[lhs.alpha] = rhs.alpha
			check(lhs.alpha.get_data() == rhs.alpha.get_data(), "alpha bytes " + str(key))
		check(pages[lhs.alpha] == rhs.alpha, "page ownership " + str(key))
	check(pages.size() == 5, "exchange plus four entry pages")


func _initialize():
	var stock = Book.new()
	var candidate = Book.new()
	stock._threaded = false
	stock.observe_facing(0)
	check(stock._task == -1, "no task on a single-thread build")
	stock.warm_standby(0)
	check(stock._facings.has(0), "single-thread standby remains synchronous")
	for turn in [0,2,1,3]:
		check(stock.prepare(turn), "stock facing %d" % turn)
		candidate.observe_facing(turn)
		if OS.has_feature("threads"):
			check(candidate._task >= 0, "submitted real decode %d" % turn)
		check(candidate.prepare(turn), "first presentation can use facing %d immediately" % turn)
		check(candidate._task == -1, "job joined %d" % turn)
		check(signature(stock,turn) == signature(candidate,turn), "all 482 clip ticks %d" % turn)
	check_art(stock, candidate)
	# Verify the actual RGBA input to install_decoded independently of texture readback.
	var raw = Book.EntryDecode.new()
	var path := Book.FX+"entry-t2.frames"
	raw.run(path, Book.ENTRY_SHA[2])
	check(not raw.pack.is_empty(), "valid signed entry")
	for i in raw.pages.size():
		var original := Image.new()
		check(original.load_png_from_buffer(raw.pack.pages[i].png) == OK, "source PNG")
		original.convert(Image.FORMAT_RGBA8)
		check(original.get_data() == raw.pages[i].rgba.get_data(), "RGBA upload input")
		original.convert(Image.FORMAT_LA8)
		check(original.get_data() == raw.pages[i].alpha.get_data(), "pick mask input")
	var malformed = Book.EntryDecode.new()
	malformed.run(path, Book.ENTRY_SHA[1])
	check(malformed.pack.is_empty() and malformed.pages.is_empty(), "wrong digest rejected")
	malformed.run(Book.FX+"absent.frames", Book.ENTRY_SHA[2])
	check(malformed.pack.is_empty(), "missing source rejected")
	var broken: Array[Frames.DecodedPage] = [Frames.DecodedPage.new()]
	var before = [candidate._bank.cells.size(), candidate._bank.assets.size(), candidate._bank.pixels, candidate._bank.steps]
	check(not candidate._bank.install_decoded(raw.pack, broken), "incomplete handoff rejected")
	check(before == [candidate._bank.cells.size(), candidate._bank.assets.size(), candidate._bank.pixels, candidate._bank.steps], "bank rollback")
	if OS.has_feature("threads"):
		var changing = Book.new()
		changing.observe_facing(0)
		changing.observe_facing(2)
		changing.observe_facing(3)
		var end := Time.get_ticks_msec()+5000
		while (changing._job == null or changing._job.facing != 3) and Time.get_ticks_msec() < end:
			changing.poll_rotation()
			OS.delay_msec(1)
		check(changing._job != null and changing._job.facing == 3, "coalesces to latest facing")
		check(changing.prepare(3) and changing._facings.keys() == [3], "stale jobs never install")
		changing.observe_facing(1)
		changing.close()
		check(changing._task == -1 and changing._job == null and not changing._facings.has(1), "close joins without installing")
		# A failed worker leaves the old digest-checked source authoritative.
		var fallback = Book.new()
		fallback._job = Book.EntryDecode.new()
		fallback._job.facing = 2
		fallback._task = WorkerThreadPool.add_task(fallback._job.run.bind(path, Book.ENTRY_SHA[1]))
		check(fallback.prepare(2) and signature(fallback,2) == signature(stock,2), "failed prefetch falls back without losing the first frame")
		fallback.close()
	candidate.close()
	stock.close()
	print("DAYBOOK_PRELOAD ", JSON.stringify({"checks":checks,"failures":failures,"threaded":OS.has_feature("threads")}))
	quit(int(not failures.is_empty()))

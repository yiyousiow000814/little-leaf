extends SceneTree
## No external files, persisted settings or GPU readbacks. Validate both source and ownership.
const Owner = preload("res://scripts/rendering/startup_image_owner.gd")
const Bank = preload("res://scripts/rendering/prepared_traffic_frames.gd")
const ENABLE = "little_leaf/startup/prepare_images"
const DETAIL = "little_leaf/startup/prepare_stove_details"
const DIGEST = "little_leaf/render/traffic_sha256"
var checks := 0
var failures := []

func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures.append(label)

func _initialize():
	call_deferred("run")

func run():
	var enabled = ProjectSettings.get_setting(ENABLE)
	var detail = ProjectSettings.get_setting(DETAIL)
	var digest: String = ProjectSettings.get_setting(DIGEST)
	var normal = root.get_node("BootArtPreparation")
	check(not enabled and not detail, "release opts out by default")
	check(not normal.has_traffic() and normal.take_stove_parts().is_empty(), "no default tasks")
	ProjectSettings.set_setting(ENABLE, true)
	ProjectSettings.set_setting(DETAIL, true)
	var owner = Owner.new()
	check(owner.has_traffic() == OS.has_feature("threads"), "requires native thread support")
	if OS.has_feature("threads"):
		var duplicate = Owner.new()
		check(not duplicate.has_traffic() and not duplicate.registered, "one boot owner")
		duplicate.free()
		var bank = Bank.new()
		check(owner.take_traffic(bank, digest), "signed traffic installed transactionally")
		check(not owner.take_traffic(bank, digest), "traffic transferred only once")
		check(bank.cells.size() > 1000 and bank.dining.size() > 0, "actual traffic geometry loaded")
		var pages := {}
		for key in bank.cells:
			var cell = bank.cells[key]
			pages[cell.alpha] = cell.alpha.get_format()
		check(pages.size() == 19 and not pages.values().has(Image.FORMAT_RGBA8), "19 pick-mask pages")
		var parts: Array = owner.take_stove_parts()
		check(parts.size() == 157, "all actual stove detail parts")
		var nonempty := true
		var unique := {}
		var bytes := 0
		for row in parts:
			if row.size() != 3 or not row[1] is Rect2 or not row[2] is Image:
				nonempty = false
				continue
			unique[row[0]] = true
			bytes += row[2].get_data_size()
			if row[2].get_width() <= 0 or row[2].get_height() <= 0:
				nonempty = false
		check(nonempty and unique.size() == 157 and bytes <= 36*1024*1024, "bounded distinct source images")
		check(owner.take_stove_parts().is_empty(), "details transferred once")
		owner.free()
		check(Owner.current_owner == 0, "unentered owner retires")
		ProjectSettings.set_setting(DIGEST, "0".repeat(64))
		var rejected = Owner.new()
		var empty_bank = Bank.new()
		check(not rejected.take_traffic(empty_bank, digest), "wrong signature rejected")
		check(empty_bank.cells.is_empty() and rejected.take_stove_parts().is_empty(), "no partial state")
		rejected.free()
		ProjectSettings.set_setting(DIGEST, digest)
		var cancelled = Owner.new()
		var job = cancelled.traffic
		cancelled.free()
		check(job._task == -1 and job.pack.is_empty() and job.pages.is_empty(), "early shutdown joins and drops")
		check(Owner.current_owner == 0, "next launch has no stale owner")
	else:
		check(owner.take_stove_parts().is_empty(), "no-thread leaves serial fallback")
		owner.free()
	ProjectSettings.set_setting(ENABLE, enabled)
	ProjectSettings.set_setting(DETAIL, detail)
	ProjectSettings.set_setting(DIGEST, digest)
	print("STARTUP_IMAGE_OWNER_RESULT ", JSON.stringify({"checks": checks, "failures": failures}))
	quit(0 if failures.is_empty() else 1)

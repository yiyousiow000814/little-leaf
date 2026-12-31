extends SceneTree
## Export the centres used to open doors. This does not certify the walls or paving.
## godot --headless --path game --script ../tools/country/door_centres.gd -- <output.json>
const Villages = preload("res://terrain/entries/main.gd")
const Snow = preload("res://terrain/hand/snowgate.gd")
const Banks = preload("res://terrain/places/entries.gd")
var points := {}

func _initialize():
	call_deferred("run")

func record(id: String, area: String, x: float, z: float, y: float):
	points.get_or_add(id, []).append([area, x, z, y])

func run():
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Supply an output JSON path")
		quit(1)
		return
	var villages := Villages.new()
	root.add_child(villages)
	for slug in villages.regions:
		var entries: Dictionary = villages.regions[slug][1]
		for id in entries:
			for door in entries[id]:
				record(str(id), slug, door[0], door[2], door[1])
	villages.queue_free()
	var west = preload("res://terrain/places/westbay.gd").new()
	for filename in DirAccess.get_files_at(Banks.DIR):
		if not filename.ends_with(".bin"):continue
		var slug := filename.get_basename()
		var file := FileAccess.open(Banks.DIR + filename, FileAccess.READ)
		var bank = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
		for row in bank[0]:
			var id := str(row[0]).get_slice(":", 0)
			var shift: Vector3 = Snow.MOVES.get(id, Vector3.ZERO) if slug=="snowgate" else Vector3.ZERO
			if slug=="westbay":row=west.door(row)
			if slug=="star":row=preload("res://terrain/places/star_fronts.gd").door(row)
			row=preload("res://terrain/places/porch.gd").door(slug,row)
			record(id, slug, row[1]+shift.x, row[3]+shift.z, row[2])
	var out := FileAccess.open(args[0], FileAccess.WRITE)
	if out == null:
		push_error("Cannot open output")
		quit(1)
		return
	out.store_string(JSON.stringify(points, "", true, true))
	out.close()
	quit()

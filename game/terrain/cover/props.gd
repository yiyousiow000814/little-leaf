extends Node3D
## Approved #740 open-ground rows in absolute world metres. One grouped draw per
## model per visible 128 m page, sharing the main crossroads mesh cache.
const ROOT := "res://terrain/cover/props"
const TILE := 128
const LOAD := 168.
var pages := {}
var loaded := {}
var source_path := ROOT
var snapshot: PackedByteArray
var last := Vector2.INF
var crossings
var extras


func _ready() -> void:
	crossings = get_parent().get_node("crossings")
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(source_path + ".json"))
	var bank = FileAccess.open(source_path + ".bin", FileAccess.READ)
	# Keep the small (120 KB) payload and its directory as a matched pair.
	# Re-baking while a client runs must never invalidate active page offsets.
	snapshot = bank.get_buffer(bank.get_length())
	if index.has("payload_sha256"):
		var check = HashingContext.new()
		check.start(HashingContext.HASH_SHA256)
		check.update(snapshot)
		if check.finish().hex_encode() != index.payload_sha256:
			push_error("Cover prop data and directory are from different bakes.")
			return
	# Two town models don't occur along the rural roads. Reuse the same reader
	# without adding a second active traffic stream to the world.
	extras = preload("res://terrain/crossings/main.gd").new()
	extras.material = crossings.material
	extras.index = {"meshes": index.meshes}
	extras.library = bank
	for kind in index.meshes:
		extras.model(kind)
	bank.close()
	extras.library = null
	for page in index.pages:
		pages[Vector2i(page[0], page[1])] = page


func _exit_tree() -> void:
	if is_instance_valid(extras):
		extras.free()
	loaded.clear()
	pages.clear()


func focus(eye: Vector3) -> void:
	var here := Vector2(eye.x, eye.z)
	if here.distance_squared_to(last) < 8. * 8.:
		return
	last = here
	for key in loaded.keys():
		if not Rect2(Vector2(key * TILE), Vector2.ONE * TILE).grow(LOAD + 36.).has_point(here):
			loaded[key].queue_free()
			loaded.erase(key)
	var center := Vector2i((here / TILE).floor())
	for x in range(center.x - 2, center.x + 3):
		for z in range(center.y - 2, center.y + 3):
			var key := Vector2i(x, z)
			if loaded.has(key) or not pages.has(key):
				continue
			if Rect2(Vector2(key * TILE), Vector2.ONE * TILE).grow(LOAD).has_point(here):
				loaded[key] = _instantiate_page(pages[key])


func _instantiate_page(page: Array) -> Node3D:
	var group := Node3D.new()
	add_child(group)
	var offset := int(page[2])
	var raw := snapshot.slice(offset,offset+int(page[3])).decompress(int(page[4]), FileAccess.COMPRESSION_DEFLATE)
	var rows: Dictionary = JSON.parse_string(raw.get_string_from_utf8())
	for kind in rows:
		var multi := MultiMesh.new()
		multi.transform_format = MultiMesh.TRANSFORM_3D
		var source = extras if extras.index.meshes.has(kind) else crossings
		multi.mesh = source.model(kind)
		multi.instance_count = rows[kind].size()
		for i in multi.instance_count:
			var p: Array = rows[kind][i]
			var up := Vector3(-p[5], 1., -p[6]).normalized()
			var basis := Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, -p[3])
			var at := Transform3D(basis.scaled(Vector3.ONE * p[4]), Vector3(p[0], p[1], p[2]))
			multi.set_instance_transform(i, at)
		var batch := MultiMeshInstance3D.new()
		batch.name = kind
		batch.multimesh = multi
		group.add_child(batch)
	return group

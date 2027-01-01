extends RefCounted

# Only the I/O worker touches banks. A patch removes specified source triangles
# and appends the clipped wall fragments plus the original leaf, in metres.
const DIR = "res://terrain/places/entries/"
var banks := {}
var ignore := {}
var shelters: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/shelter_grade.json"))["offsets"]
var leaves := {}

func load_bank(filename: String):
	var fp := FileAccess.open(filename, FileAccess.READ)
	var meta = JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())
	for filename_key in meta[1]:
		var lookup := {}
		var table = meta[1][filename_key]
		for i in range(0,table.size(),2):
			lookup[int(table[i])] = int(table[i+1])
		banks[filename_key] = [fp,fp.get_position(),meta[0],lookup]

# One surveyed aperture, one trigger, two opposing leaves. Each material
# contains the complete left half followed by the matching right half.
const SWING_OUT := -1
const SLIDE_LEFT := 3
const SLIDE_RIGHT := 4

func _moving_surface(moving: Dictionary, uid: String, gate: Array, mat: int) -> Array:
	if not moving.has(uid):
		moving[uid] = [gate,{}]
	var streams: Dictionary = moving[uid][1]
	if not streams.has(mat):
		streams[mat] = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	return streams[mat]

func patch(path: String, offset: int, raw: Array, moving: Dictionary, mat: int):
	if shelters.has(path):
		var level = shelters[path].get(str(offset))
		if level:
			# A complete surveyed roof/post stream, not a door leaf.
			var xyz:PackedVector3Array = raw[0].to_vector3_array()
			for i in xyz.size():
				xyz[i].y+=level[1]
			raw[0]=xyz.to_byte_array()
	if ignore.has(path):
		return raw
	if not banks.has(path):
		if not path.begins_with("town/") or not path.get_file().begins_with("houses"):
			ignore[path] = true
			return raw
		var region = path.get_slice("/",1)
		var filename = DIR+region+".bin"
		if not FileAccess.file_exists(filename):
			ignore[path] = true
			return raw
		load_bank(filename)
		if not banks.has(path):
			ignore[path] = true
			return raw
	var bank = banks[path]
	if not bank[3].has(offset):
		return raw
	var pos = bank[3][offset]
	if pos < 0:
		return [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var file: FileAccess = bank[0]
	file.seek(bank[1]+pos)
	var size = file.get_32()
	var packet = file.get_buffer(file.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var cursor = packet.decode_u32(0)*4+4
	var items = packet.slice(4,cursor).to_int32_array()
	var start = items.find(-2)+1
	var wall := [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	for j in 3:
		var stride := 48 if j==2 else 36
		var last := 0
		for i in range(start,items.size(),2):
			if items[i]*stride>last:
				wall[j].append_array(raw[j].slice(last,items[i]*stride))
			last = items[i+1]*stride
		if last<raw[j].size():
			wall[j].append_array(raw[j].slice(last))
	for i in range(0,start-1,2):
		var id = items[i]
		var target = wall
		var other: Array = []
		if id>=0:
			var uid = path.get_slice("/",1)+":"+str(id)
			var gate: Array = bank[2][id]
			target = _moving_surface(moving, uid, gate, mat)
			if int(gate[8]) == SLIDE_LEFT:
				assert(items[i+1] % 2 == 0)
				var right := gate.duplicate()
				right[8] = SLIDE_RIGHT
				other = _moving_surface(moving, uid + ":right", right, mat)
		for j in 3:
			var n = items[i+1]*(48 if j==2 else 36)
			if other.is_empty():
				target[j].append_array(packet.slice(cursor,cursor+n))
			else:
				var middle: int = cursor + (n >> 1)
				target[j].append_array(packet.slice(cursor,middle))
				other[j].append_array(packet.slice(middle,cursor+n))
			cursor += n
	assert(cursor == packet.size())
	if path.begins_with("town/coast/houses"):
		for i in range(0,start-1,2):
			if items[i]>=0:preload("res://terrain/hand/coast_plaster.gd").threshold(wall,bank[2][items[i]])
	return wall

static func hinge_frame(p: Array) -> Transform3D:
	var origin = Vector3(p[1],p[2],p[3])
	var across = Vector3(p[4],0,p[5]).normalized()
	return Transform3D(Basis.IDENTITY,origin-across*(p[6]*.5-.015)-across.cross(Vector3.UP)*(p[9] if p.size()>9 else .09))

func mount(parent, item):
	var p = item[0]
	var origin = Vector3(p[1],p[2],p[3])
	var across = Vector3(p[4],0,p[5]).normalized()
	var hinge = hinge_frame(p).origin
	var pivot = Node3D.new()
	pivot.name = "Entry_"+str(p[0])
	pivot.position = hinge
	parent.add_child(pivot)
	var leaf = MeshInstance3D.new()
	leaf.mesh = item[1]
	leaf.add_to_group("world_entry_leaf")
	pivot.add_child(leaf)
	# A queued chunk may be discarded before it reaches the tree.
	pivot.tree_entered.connect(_remember.bind(pivot,[origin,across,hinge,p[6],p[7],int(p[8]),0.]),CONNECT_ONE_SHOT)

func _remember(pivot, data):
	leaves[pivot] = data
	pivot.tree_exiting.connect(_forget.bind(pivot),CONNECT_ONE_SHOT)

func _forget(node):
	leaves.erase(node)

func matches(p, eye, radius, margin):
	var delta: Vector3 = eye-p[0]
	return delta.y>-.55 and delta.y<p[4]+.44 and absf(delta.dot(p[1]))<p[3]*.5+margin and absf(delta.dot(p[1].cross(Vector3.UP)))<radius

func can_pass(foot: Vector3):
	for p in leaves.values():
		if matches(p,foot,1.03,-.24):
			return true
	return false

func tick(eye: Vector3, dt: float):
	for pivot in leaves:
		var p = leaves[pivot]
		var was: float = p[6]
		if was==0. and eye.distance_squared_to(p[0])>maxf(40.,p[3]*p[3]+12.):
			continue
		var opening = matches(p,eye,3.05 if was>0 else 2.7,.4)
		p[6] = move_toward(was,1. if opening else 0.,dt*(2.45 if opening else 1.72))
		if p[6] == was:continue
		var t = smoothstep(0.,1.,p[6])
		if p[5]==2:
			pivot.scale.y = 1.-t*.968
			pivot.position.y = p[2].y + p[4]*t*.968
		elif p[5]==SLIDE_LEFT or p[5]==SLIDE_RIGHT:
			var travel: float = p[3]*.5*(-1. if p[5]==SLIDE_LEFT else 1.)
			pivot.position = p[2]+p[1]*travel*t
		elif p[5]==SWING_OUT:
			pivot.rotation.y = -1.567*t
		elif p[5]:
			pivot.position = p[2]+p[1]*t*(p[3]+.05)-p[1].cross(Vector3.UP)*.16*smoothstep(0.,.3,t)
		else:
			pivot.rotation.y = 1.567*t

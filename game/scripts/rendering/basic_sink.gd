extends RefCounted
## Warm Basic sink: geometry and layer ordering only. No dish or job state.
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const Geometry = preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const PACK := "res://assets/furniture/basic_sink.frames"
const CHECK := "4f6e869387b8ca0e08ce39114aceda170b8ba0a5e286bf4fd6be78d935c6f419"
const PACK_BYTES := 281980
const ID := "sink.basic"

static var library
static var openings: Array[PackedVector2Array] = []
var after_hand := {}

static func create():
	if library == null:
		var source := FileAccess.open(PACK,FileAccess.READ)
		if source == null or source.get_length() != PACK_BYTES or FileAccess.get_sha256(PACK) != CHECK:return null
		var decoded = bytes_to_var(source.get_buffer(PACK_BYTES))
		if not decoded is Dictionary:return null
		var data := Frames.new()
		if not data.load_pack(decoded):return null
		if not data.assets.has(ID) or data.assets[ID].footprint != Vector2i.ONE:return null
		var contours: Array[PackedVector2Array] = []
		for rot in 4:
			var stack: Array = data.assets[ID].directions[rot].idle.sample(0.0)
			var needs_tap := Geometry.sink_tap_in_front(rot)
			if stack.size() != (2 if needs_tap else 1) or stack[0].slot != "body":return null
			if needs_tap and (stack[1].slot != "tap" or stack[1].plane != "foreground"):return null
			var marks: Dictionary = stack[0].cell.anchors
			if marks.stack.distance_to(Geometry.sink_plate_anchor(rot)) > .0001:return null
			var line := PackedVector2Array()
			for i in 64:
				if not marks.has("lip%d"%i):return null
				line.append(marks["lip%d"%i])
			contours.append(line)
		openings = contours
		for turn in 4:
			var parts: Array = data.assets[ID].directions[turn].idle.sample(0.0)
			var prefix := "Sink"+str(turn)
			preload("res://scripts/rendering/kitchen_hd.gd").bind(parts[0].cell,prefix+("body" if parts.size()>1 else "full"))
			if parts.size()>1:preload("res://scripts/rendering/kitchen_hd.gd").bind(parts[1].cell,prefix+"tap")
		library = data
		var icons := []
		for direction in data.assets[ID].directions:icons.append(direction.idle.sample(0.0))
		preload("res://scripts/rendering/kitchen_hd.gd").icons["sink"]=icons
	return new()

func defer_side_drop(target: Dictionary, delta: Vector2i) -> bool:
	if absi(delta.x) != 1 or absi(delta.y) != 1:return false
	if not Geometry.sink_tap_in_front(int(target.rot)) or after_hand.has(int(target.id)):return false
	after_hand[int(target.id)] = true
	return true

func layers(rotation:int) -> Array:
	return library.assets[ID].directions[posmod(rotation,4)].idle.sample(0.0)

func draw(a, p: Vector2, rotation: int, part: int) -> void:
	var layers: Array = self.layers(rotation)
	if layers.size() <= part:return
	var cell = layers[part].cell
	a.art_draw_texture_rect_region(cell.texture,Rect2(p+cell.bounds.position,cell.bounds.size),cell.region,Color(1,1,1,a.opacity))

# Release stays at the reachable corner. Do not descend through the draining
# ribs on the diagonal; align over the well first, then lower into the queue.
static func settle(drop: Dictionary, previous: Dictionary, final: Vector2, final_height: float, phase: float) -> void:
	var high: float = previous.from_height
	var centered := final + Vector2(0,final_height-high)
	var start: Vector2 = previous.from
	var start_time: float = previous.from_phase
	var middle := lerpf(start_time,1.0,.5)
	if start.distance_squared_to(centered) < .000001:
		middle = start_time
	var lower := smoothstep(middle,1.0,phase)
	drop.center = start.lerp(centered,smoothstep(start_time,middle,phase)) if phase < middle else centered.lerp(final,lower)
	drop.height = lerpf(high,final_height,lower)

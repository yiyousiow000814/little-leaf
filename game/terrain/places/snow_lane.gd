extends RefCounted
## Preserve the district's material groups when batching the open world.
## Scan just the block headers on first use by the streaming worker.
const SURFACES = {
	"streets": {"WetSetts":0, "Paving":1, "Sidewalk":2, "SandRoad":3},
	"earth": {"SnowDrift":3, "SandRoad":3},
}

var first: int
var heated
var sections := {}
var approach = preload("res://terrain/places/entries.gd").new()
var driveway = preload("res://terrain/places/entries.gd").new()

func reserve(materials: Array):
	driveway.load_bank("res://terrain/places/drive4626.bin")
	approach.load_bank("res://terrain/places/snow23.bin")
	first = materials.size()
	var noise = FastNoiseLite.new()
	noise.frequency = .21
	var grain = NoiseTexture2D.new()
	grain.noise = noise
	grain.seamless = true
	for mode in 4:
		var paint = ShaderMaterial.new()
		if mode == 0:
			paint.shader = preload("res://town/wetsetts.gdshader")
		else:
			paint.shader = preload("res://terrain/places/snow_lane.gdshader")
			paint.set_shader_parameter("mode", mode)
		paint.set_shader_parameter("grain", grain)
		materials.append(paint)

func batch(source: String, offset: int, geometry: Array, batches: Dictionary) -> bool:
	if driveway.banks.has(source) and driveway.banks[source][3].has(offset):
		var patched = driveway.patch(source,offset,geometry,{},0)
		for i in 3:geometry[i]=patched[i]
	if approach.banks.has(source) and approach.banks[source][3].has(offset):
		var patched = approach.patch(source,offset,geometry,{},0)
		for i in 3:geometry[i]=patched[i]
	var file := source.get_file().get_basename()
	var layer := file.left(-2)
	if not SURFACES.has(layer):
		return false
	if not sections.has(source):
		var slots := {}
		var info = JSON.parse_string(FileAccess.get_file_as_string("res://town/snow/"+layer+".json"))
		var stream := FileAccess.open("res://"+source, FileAccess.READ)
		for row in info.streams[int(file.right(2))]:
			var kind = SURFACES[layer].get(row[0])
			if kind != null:
				slots[stream.get_position()] = first + kind
			for i in 4:
				stream.get_32()
				var packed := stream.get_32()
				stream.seek(stream.get_position()+packed)
		sections[source] = slots
	var slot = sections[source].get(offset)
	if slot == null:
		return false
	if heated:
		if heated.record.is_valid():heated.record.call(source,offset,geometry)
		heated.sink(source,offset,geometry)
	if not batches.has(slot):
		batches[slot] = [PackedByteArray(), PackedByteArray(), PackedByteArray()]
	for channel in 3:
		batches[slot][channel].append_array(geometry[channel])
	return true

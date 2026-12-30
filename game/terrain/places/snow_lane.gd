extends RefCounted
## Preserve the district's material groups when batching the open world.
## Scan just the block headers on first use by the streaming worker.
const SURFACES = {
	"streets": {"WetSetts":0, "Paving":1, "Sidewalk":2, "SandRoad":3},
	"earth": {"SnowDrift":3, "SandRoad":3},
}

## Snow along the kerbs, from tools/country/snow_film.py.
const FILM := "res://terrain/places/snow_film.bin"
var film := {}
var film_slot: int
## Loose snow over the pavements of the other snowy places, from snow_rim.py.
const RIM := "res://terrain/places/snow_rim.bin"
var rims := {}
var rim_start: int
var film_start: int
var first: int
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
	film_slot = materials.size()
	var loose = ShaderMaterial.new()
	loose.shader = preload("res://terrain/places/snow_film.gdshader")
	loose.set_shader_parameter("grain",grain)
	materials.append(loose)
	var bank := FileAccess.open(FILM,FileAccess.READ)
	film = JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	film_start = bank.get_position()
	bank = FileAccess.open(RIM,FileAccess.READ)
	rims = JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	rim_start = bank.get_position()

func rim(source: String, offset: int, batches: Dictionary):
	var row = rims[source].get(str(offset))
	if row == null:return
	var bank := FileAccess.open(RIM,FileAccess.READ)
	bank.seek(rim_start+int(row[0]))
	var points := int(row[2])
	var raw := bank.get_buffer(int(row[1])).decompress(points*40,FileAccess.COMPRESSION_DEFLATE)
	if not batches.has(film_slot):
		batches[film_slot] = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	batches[film_slot][0].append_array(raw.slice(0,points*12))
	batches[film_slot][1].append_array(raw.slice(points*12,points*24))
	batches[film_slot][2].append_array(raw.slice(points*24))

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
	var sheet = film.get(source,{}).get(str(offset))
	if sheet != null:_relay(sheet,geometry,batches)
	if not batches.has(slot):
		batches[slot] = [PackedByteArray(), PackedByteArray(), PackedByteArray()]
	for channel in 3:
		batches[slot][channel].append_array(geometry[channel])
	return true

func _swept(c: Color) -> bool:
	return (absf(c.r-.918) < .007 and absf(c.b-.98) < .007) or (absf(c.r-.741) < .007 and absf(c.b-.847) < .007)

## Pave the flat white strips with the stone beside them and lay loose snow on top.
func _relay(sheet: Array, geometry: Array, batches: Dictionary):
	var tone: PackedColorArray = geometry[2].to_color_array()
	var kept := [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start := 0
	var count := tone.size()/3
	for i in count+1:
		if i < count and not _swept(tone[i*3]):continue
		if i > start:
			for channel in 3:
				var width := 48 if channel == 2 else 36
				kept[channel].append_array(geometry[channel].slice(start*width,i*width))
		start = i+1
	for channel in 3:geometry[channel] = kept[channel]
	var total := 0
	for run in sheet[2]:total += int(run)
	var bank := FileAccess.open(FILM,FileAccess.READ)
	bank.seek(film_start+int(sheet[0]))
	var raw := bank.get_buffer(int(sheet[1])).decompress(total*40,FileAccess.COMPRESSION_DEFLATE)
	# Setts, slabs, pavement, asphalt (the plain material), then the loose snow.
	var slots := [first,first+1,first+2,0,film_slot]
	var at := 0
	for kind in 5:
		var points := int(sheet[2][kind])
		if points == 0:continue
		if not batches.has(slots[kind]):
			batches[slots[kind]] = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
		var into: Array = batches[slots[kind]]
		into[0].append_array(raw.slice(at*12,(at+points)*12))
		into[1].append_array(raw.slice((total+at)*12,(total+at+points)*12))
		into[2].append_array(raw.slice(total*24+at*16,total*24+(at+points)*16))
		at += points

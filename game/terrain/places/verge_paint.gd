extends RefCounted
## The level shoulders round parking places were one flat green. They now use the
## painted ground of land.gdshader. verge_paint.json, from tools/country/bank_cover.py,
## names the batches that hold them.
const TONE := Color8(154,165,107)
var banks := {}
var paint: ShaderMaterial
var slot := -1

func reserve(materials: Array, world):
	if not world.get("connected") or not world.get("mats"):return
	banks = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/verge_paint.json"))
	paint = world.mats[0].duplicate(false)
	paint.set_shader_parameter("layer",4)
	slot = materials.size()
	materials.append(paint)

func take(source: String, offset: int, geometry: Array, batches: Dictionary):
	if not banks[source].has(float(offset)):return
	var tone: PackedColorArray = geometry[2].to_color_array()
	var kept := [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	if not batches.has(slot):
		batches[slot] = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start := 0
	var count := tone.size()/3
	var green := false
	for i in count+1:
		var now := i<count and _green(tone[i*3])
		if i<count and now==green:continue
		var into: Array = batches[slot] if green else kept
		for channel in 3:
			var width := 48 if channel==2 else 36
			into[channel].append_array(geometry[channel].slice(start*width,i*width))
		start = i
		green = now
	for channel in 3:geometry[channel] = kept[channel]

func _green(c: Color) -> bool:
	return absf(c.r-TONE.r)<.004 and absf(c.g-TONE.g)<.004 and absf(c.b-TONE.b)<.004

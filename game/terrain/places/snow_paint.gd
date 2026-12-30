extends RefCounted
## Snow keeps falling on the roads of the snow villages: no zebra crossings show.
## tools/country/snow_paint.py lists the street batches and the crossings.
const DATA := "res://terrain/places/snow_paint.json"
var rows := []
var sources := {}
var bands := {}

func _init():
	var info = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	rows = info.crossings
	for path in info.band:
		bands[path] = {}
		for offset in info.band[path]:bands[path][int(offset)] = true
	for path in info.paint:
		sources[path] = {}
		for offset in info.paint[path]:
			sources[path][int(offset)] = info.paint[path][offset]

## Runs on the street worker. Drops the white bars and the tactile strips at
## their ends from a finished batch. The road beneath is a closed mesh.
func clear(source: String, offset: int, geometry: Array):
	var band: bool = bands.has(source) and bands[source].has(offset)
	var hits = sources.get(source,{}).get(offset,[])
	if hits.is_empty() and not band:return
	var xyz: PackedVector3Array = geometry[0].to_vector3_array()
	var tone: PackedColorArray = geometry[2].to_color_array()
	var kept := [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start := 0
	var count := xyz.size()/3
	for i in count+1:
		if i < count and not (band and _guide(tone[i*3])) and not _painted(xyz,tone,i*3,hits):continue
		if i > start:
			for channel in 3:
				var width := 48 if channel == 2 else 36
				kept[channel].append_array(geometry[channel].slice(start*width,i*width))
		start = i+1
	for channel in 3:geometry[channel] = kept[channel]

## The orange guide band that runs along the pavements.
func _guide(c: Color) -> bool:
	return absf(c.r-.851) < .01 and absf(c.g-.655) < .01 and absf(c.b-.298) < .01

func _painted(xyz: PackedVector3Array, tone: PackedColorArray, k: int, hits: Array) -> bool:
	# Road white, or the two ochres of the tactile strip. Not a yellow bay line
	# (green .737), nor the guide band that runs on along the pavement (red .851).
	var white := tone[k].b > .8
	if not white and (tone[k].b > .45 or tone[k].r < .87 or absf(tone[k].g-.737) < .03):return false
	var p := (xyz[k]+xyz[k+1]+xyz[k+2])/3.
	for index in hits:
		var r = rows[int(index)]
		var x: float = p.x-r[0]
		var z: float = p.z-r[1]
		if absf(x*r[2]+z*r[3]) < r[4]+(.1 if white else 3.5) and absf(z*r[2]-x*r[3]) < r[5]+(.1 if white else 1.4):return true
	return false

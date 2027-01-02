extends RefCounted
## Only the archived sections replaced by the four registered tunnels.
var street:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/road.json"))[1]
var street_slot:int
var asphalt:=ShaderMaterial.new()

func _init():
	var path="town/kiln/streets00.bin"
	var clip=FileAccess.open("res://terrain/tunnels/dong_kiln.bin",FileAccess.READ)
	if not keep.has(path):keep[path]={}
	while clip.get_position()<clip.get_length():
		var key=str(clip.get_32())
		var count=clip.get_32()
		var ranges=[]
		for i in range(0,clip.get_32(),2):ranges.append([clip.get_32(),clip.get_32()])
		keep[path][key]=[count,ranges]

func reserve(materials:Array):
	street_slot=materials.size()
	asphalt.shader=Shader.new()
	asphalt.shader.code="#define TUNNEL_ROAD\n"+preload("res://town/shell.gdshader").code
	asphalt.set_shader_parameter("tint",Color(.565,.565,.575))
	asphalt.set_shader_parameter("surface_roughness",.87)
	materials.append(asphalt)

var keep: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/district.json"))

func filter(path: String, offset: int, raw: Array):
	if not keep.has(path):return
	var region = keep[path].get(str(offset))
	if region==null:return
	if raw[0].size()!=int(region[0])*36:
		push_error("Rebuild tunnel19 for "+path)
		return
	for channel in 3:
		var stride := 48 if channel==2 else 36
		var points := PackedByteArray()
		for interval in region[1]:
			points.append_array(raw[channel].slice(int(interval[0])*stride,int(interval[1])*stride))
		raw[channel]=points

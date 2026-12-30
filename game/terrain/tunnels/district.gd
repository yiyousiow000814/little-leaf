extends RefCounted
## Only the archived sections replaced by the four registered tunnels.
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

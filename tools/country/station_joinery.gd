extends SceneTree
## Save the same hinge-local vertices, normals and paint used in live assembly.
const DOOR=preload("res://terrain/places/station_door.gd")

func _initialize():
	var file=FileAccess.open("res://terrain/places/entries/leaf.bin",FileAccess.READ)
	var gates=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())[0]
	var shapes={}
	for p in gates:
		if not DOOR.WOOD.has(p[0]):continue
		var builder=DOOR.new()
		builder.carve(p,null,null)
		shapes[p[0]]=[p.slice(4,8)]+builder.parts
	if shapes.size()!=DOOR.WOOD.size():
		quit(1)
		return
	if "--write" in OS.get_cmdline_user_args():
		var out=FileAccess.open_compressed(DOOR.BANK,FileAccess.WRITE,FileAccess.COMPRESSION_DEFLATE)
		out.store_var(shapes)
		out.close()
	var saved=FileAccess.open_compressed(DOOR.BANK,FileAccess.READ,FileAccess.COMPRESSION_DEFLATE)
	if not saved or saved.get_var()!=shapes:
		push_error("Rebuild the station doors with --write")
		quit(1)
		return
	print("Verified both surfaces for ",shapes.size()," shop doors")
	quit()

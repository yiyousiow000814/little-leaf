extends RefCounted
## Sparse replacement index buffers for V14 surfaces hidden by the near kit.
## Keyed by absolute page offset in the original render stream.
var fp: FileAccess
var pages := {}

func _init(kind: String):
	fp = FileAccess.open("res://terrain/elder/"+kind+"_cut.bin",FileAccess.READ)
	while fp.get_position() < fp.get_length():
		var address := fp.get_32()
		var n := fp.get_32()
		var size := fp.get_32()
		var packed := fp.get_32()
		pages[address] = Vector4i(n,size,packed,fp.get_position())
		fp.seek(fp.get_position()+packed)

func clipped(address: int, original: PackedInt32Array) -> PackedInt32Array:
	if not pages.has(address):return original
	var item:Vector4i = pages[address]
	if item.x != original.size():
		push_error("Rebuild bough_cut.py for new elder geometry at %s" % address)
		return original
	if item.y == 0:return PackedInt32Array()
	fp.seek(item.w)
	return fp.get_buffer(item.z).decompress(item.y,FileAccess.COMPRESSION_DEFLATE).to_int32_array()

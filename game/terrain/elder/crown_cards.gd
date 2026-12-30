extends RefCounted
## Extra surfaces share the original LOD page. No second tree, independent
## range switch, physics mesh or per-frame buffer construction.
const ROOT := "res://terrain/elder/"
var materials := []
var blocks := {}
var banks := []

func open(boughs):
	for key in ["ElderLeaves", "ElderFoliage", "ElderSpray"]:
		materials.append(boughs.surface(key))
	var table := FileAccess.open(ROOT + "crown_cards.bin", FileAccess.READ)
	banks = [table, FileAccess.open(ROOT + "crown_near.bin", FileAccess.READ)]
	var count := table.get_32()
	var base := 4 + 24 * count
	for i in count:
		var key := table.get_32()
		var bank := table.get_32()
		var pos := table.get_32() + (0 if bank else base)
		var data := Vector4i(bank, pos, table.get_32(), table.get_32())
		blocks[key] = [data, table.get_32()]

func triangles(block:Vector4i) -> int:
	return blocks[block.x][1]

func decorate(arrays:Array, key:int) -> ArrayMesh:
	var b:Vector4i = blocks[key][0]
	var stream:FileAccess = banks[b.x]
	stream.seek(b.y)
	var data := stream.get_buffer(b.z).decompress(b.w, FileAccess.COMPRESSION_ZSTD)
	var offset := 0
	var mesh := ArrayMesh.new()
	for layer in 3:
		var attrs := [Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX] if layer == 0 else [
			Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX]
		if layer:
			arrays = []
			arrays.resize(Mesh.ARRAY_MAX)
		for attr in attrs:
			var size := data.decode_u32(offset)
			offset += 4
			if size == 0:continue
			var raw := data.slice(offset, offset + size)
			offset += size
			match attr:
				Mesh.ARRAY_COLOR: arrays[attr] = raw.to_color_array()
				Mesh.ARRAY_INDEX: arrays[attr] = raw.to_int32_array()
				_: arrays[attr] = raw.to_vector3_array()
		if arrays[Mesh.ARRAY_VERTEX] == null:continue
		var index := mesh.get_surface_count()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		mesh.surface_set_material(index, materials[layer])
	return mesh

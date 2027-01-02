extends RefCounted
## Only the seven old Timber parcels with authored doorstep furnishings.
## Invoked on the stream worker *after* the door cut, never on a door leaf.
const FILE:="res://terrain/hand/mai_goods.bin"
const BUCKETS := [0xa77248,0x60584b]
const BENCHES := [0x6f4a37,0x996244]
const BOOTS := [0x626f57,0xaa7954,0xc49c63]
const TONES := {
	961969:BOOTS, 1196775:BENCHES, 1455453:BENCHES, 1648774:BUCKETS,
	804540:BOOTS, 1115533:BUCKETS, 1558647:BUCKETS
}

static func fit(offset:int, geometry:Array):
	if not TONES.has(offset) or not FileAccess.file_exists(FILE):return
	var fp:=FileAccess.open(FILE,FileAccess.READ)
	var count:=fp.get_32()
	for j in count:
		var key:=fp.get_32()
		var position:=fp.get_32()
		if key==offset:
			fp.seek(position)
			var center:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			var span:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			var bounds:=AABB(center,span).grow(.006)
			var tint=geometry[2].to_color_array()
			var verts=geometry[0].to_vector3_array()
			var first:=0
			var kept:=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
			for i in range(0,verts.size(),3):
				if not ((tint[i].to_rgba32()>>8)&0xffffff) in TONES[offset]:continue
				if not bounds.has_point(verts[i]) or not bounds.has_point(verts[i+1]) or not bounds.has_point(verts[i+2]):continue
				if first<i:_retain(kept,geometry,first,i)
				first=i+3
			if first==0:
				push_error("No matching original doorstep at wheat/homes.bin %d"%offset)
				return
			if first<verts.size():_retain(kept,geometry,first,verts.size())
			for k in 3:
				var raw:=fp.get_32()
				var packed:=fp.get_buffer(fp.get_32())
				var extra:=packed.decompress(raw,FileAccess.COMPRESSION_DEFLATE)
				assert(extra.size()==raw)
				kept[k].append_array(extra)
			for k in 3:geometry[k]=kept[k]
			return
	push_error("Rebake the Maiqiu frontage furnishings")

static func _retain(output:Array, source:Array, first:int, end:int):
	for k in 3:
		var stride:=16 if k==2 else 12
		output[k].append_array(source[k].slice(stride*first,stride*end))

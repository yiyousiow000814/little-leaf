extends RefCounted

# Called on the scenery worker, after passage.bin. Keep the route collision
# and the district's original solid hedge rails untouched.
static func trim(mesh: Array):
	var fp := FileAccess.open("res://terrain/places/luoyu_hedge.bin",FileAccess.READ)
	var parts := []
	for id in [12311,12313]:
		var lo := fp.get_32()
		var hi := fp.get_32()
		var hash := HashingContext.new()
		hash.start(HashingContext.HASH_SHA256)
		hash.update(mesh[0].slice(lo*36,hi*36))
		if hash.finish() != fp.get_buffer(32):
			push_error("Recheck hedge %d in tools/country/luoyu_hedge.py" % id)
			return
		var chunk := [lo,hi]
		for channel in 3:
			var raw := fp.get_32()
			chunk.append(fp.get_buffer(fp.get_32()).decompress(raw,FileAccess.COMPRESSION_DEFLATE))
		parts.append(chunk)
	# Each of the new spans has more vertices than the old surface. Reuse
	# the old slot and append only the excess to the worker-owned buffer.
	for k in 3:
		var stride := 48 if k==2 else 36
		var channel: PackedByteArray = mesh[k]
		mesh[k]=PackedByteArray()
		for piece in parts:
			var begin: int = piece[0]*stride
			var length: int = (piece[1]-piece[0])*stride
			var clipped: PackedByteArray = piece[2+k]
			assert(clipped.size()>=length)
			for j in range(0,length,4):
				channel.encode_u32(begin+j,clipped.decode_u32(j))
			channel.append_array(clipped.slice(length))
		mesh[k]=channel

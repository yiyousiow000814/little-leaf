extends RefCounted
## B52: remove only the verified old #411 geometry from the mixed Leaf skyline cell.
## The archive itself remains unchanged; the four original triangle intervals
## were measured against the owner packets in houses00.bin.
const OLD_VERTEX_HASH := "88fb830b400134b6086194af84a79b4b9866ba5f9a16639c7eb207c38fe285f8"
const OLD_COLOR_HASH := "3d56a9403f2c36ec2819d84a690c8631178a7a3cd8db3a5821928f4b2cc9370e"
const FACES := 4830
const KEEP := [[1252,4458],[4502,4608],[4626,4784],[4788,4830]]

static func sha256(raw: PackedByteArray) -> String:
	var ctx:=HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(raw)
	return ctx.finish().hex_encode()

static func skyline(vertices: PackedByteArray, colors: PackedByteArray) -> Array:
	if vertices.size()!=FACES*36 or colors.size()!=FACES*12 or sha256(vertices)!=OLD_VERTEX_HASH or sha256(colors)!=OLD_COLOR_HASH:
		push_error("B52: mixed Leaf skyline cell no longer matches its audited source; retain the original bytes")
		return [vertices,colors]
	var kept_vertices:=PackedByteArray()
	var kept_colors:=PackedByteArray()
	for interval in KEEP:
		kept_vertices.append_array(vertices.slice(interval[0]*36,interval[1]*36))
		kept_colors.append_array(colors.slice(interval[0]*12,interval[1]*12))
	return [kept_vertices,kept_colors]

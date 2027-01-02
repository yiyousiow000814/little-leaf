extends RefCounted
# interior_bake.py encodes the surveyed picture number with CLOTH[n].
# Only retag visuals on the reviewed street. Preserve width, height, tint
# and transforms. The common mountain print remains available elsewhere.
const PALETTE = [0xa35748,0x668a87,0xd1a352,0x62829c]

static func mount(id: String, rows: PackedFloat32Array) -> PackedFloat32Array:
	if id not in preload("res://terrain/rooms/decor/station.gd").STREET:return rows
	for k in range(0,rows.size(),20):
		if roundi(rows[k+15]*255.)!=9:continue
		var rgb := (roundi(rows[k+16]*255.)<<16) | (roundi(rows[k+17]*255.)<<8) | roundi(rows[k+18]*255.)
		var slot := PALETTE.find(rgb)
		if slot>=0:rows[k+15]=(57.+slot)/255.
	return rows

extends RefCounted
## A round wood flight stops short of the square well cut in the upstairs floor.
## Only close the measured return. The entrance, stair pitch, rail and deck stay put.
static var slots: Dictionary

static func _corners(rows: PackedFloat32Array, index: int) -> Array[Vector2]:
	var corners: Array[Vector2] = []
	# Each tread was tessellated to two triangular prisms. Use the actual
	# vertices so the new piece mates to the outer chord and last radius.
	for k in [index*20,(index+1)*20]:
		if k+20>rows.size() or absf(rows[k+5]-.07)>.0001:return []
		var p:=Vector2(rows[k+3],rows[k+11])
		for v in [p,p+Vector2(rows[k],rows[k+8]),p-Vector2(rows[k+2],rows[k+10])]:
			if not corners.any(func(q):return q.distance_squared_to(v)<1.e-8):
				corners.append(v)
	return corners

static func _bridge(rows: PackedFloat32Array, solids: Array, k: int, tris: Array, heading: float):
	# Keep the wood continuous across the triangulated tread and extension
	# using the house-local floor mapping already in interior.gdshader.
	var start:=rows.size()
	for tri in tris:
		var p:Vector2=tri[0]
		var u:Vector2=tri[1]-p
		var v:Vector2=p-tri[2]
		var part:=rows.slice(k,k+20)
		part[0]=u.x
		part[8]=u.y
		part[2]=v.x
		part[10]=v.y
		part[3]=p.x
		part[11]=p.y
		solids.append([2,rows.size()/20])
		rows.append_array(part)
	for index in [k,k+20]+range(start,rows.size(),20):
		rows[index+16]=rows[index+3]
		rows[index+17]=rows[index+11]
		rows[index+18]=heading
		rows[index+19]=-2.

static func _return(rows: PackedFloat32Array, solids: Array, spec: Array, foot: bool, heading: float) -> bool:
	var first:=_corners(rows,int(spec[0]))
	var last:=_corners(rows,int(spec[1]))
	if first.size()!=4 or last.size()!=4:return false
	var k:=int(spec[1])*20
	var edge:=float(spec[3])
	if absf(rows[k+7]+rows[k+5]*.5-float(spec[2]))>.0001:return false
	first.sort_custom(func(a,b):return a.x<b.x if absf(a.x-b.x)>.0001 else a.y>b.y)
	last.sort_custom(func(a,b):return a.x<b.x)
	var left:=last[0]
	var right:=last[1]
	var tip:=last[3]
	var inner:=first[1]
	if absf(first[0].x-inner.x)>.0001 or absf(edge-first[0].y-.012)>.0001:return false
	if not (left.x<right.x and right.x<tip.x and tip.x<inner.x and
			tip.y<left.y and left.y<right.y and right.y<edge):return false
	var a:=Vector2(left.x,edge)
	var b:=Vector2(inner.x,edge)
	# Two polygons between tread and deck, two to close the sector at the
	# central post. Rendering and ConcavePolygonShape3D use the same rows.
	_bridge(rows,solids,k,[[left,a,right],[right,a,b],[right,b,tip],[tip,b,inner]],heading)
	if foot:
		# Star's lower deck also ends at the well. Extend the first tread
		# across the open 12–78 mm that separates the chord from the deck.
		var c:=Vector2(first[3].x,edge)
		_bridge(rows,solids,int(spec[0])*20,[[first[0],b,c],[first[0],c,first[3]]],heading)
	return true

static func fit(address: String, rows: PackedFloat32Array, solids: Array, axis: Vector3):
	if slots.is_empty():
		slots=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/rooms/spiral_landing.json"))
	if not slots.has(address):return
	var heading:=atan2(axis.z,axis.x)
	for spec in slots[address]:
		if not _return(rows,solids,spec,address.begins_with("star/"),heading):
			push_warning("Spiral changed at "+address+", recheck the landing")

# In two recessed Star entrances the square well was also cut from the
# ground floor. The approach at the left of step one exposed the terrain.
# Extend the matching floor itself through the empty well to the back wall.
static func ground(rows: PackedFloat32Array, id: String):
	if id not in ["15189","15157"]:return
	if rows.size()<20 or not is_equal_approx(rows[0],1.75) or not is_equal_approx(rows[5],.08):return
	if not is_equal_approx(rows[7],-.04) or not is_equal_approx(rows[10],1.25) or not is_equal_approx(rows[11],-.875):return
	rows[10]+=rows[0]
	rows[11]-=rows[0]*.5

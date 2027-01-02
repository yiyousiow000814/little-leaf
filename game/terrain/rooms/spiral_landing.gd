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
	var reveal:=edge-first[0].y
	if absf(first[0].x-inner.x)>.0001:return false
	if absf(reveal-.012)>.0001 and (not foot or absf(reveal-.014)>.0001):return false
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

# Fogport's customs tower has a tapered spiral with a half-step exit on
# each landing. Its final deck changes from a 2.10 m to a 1.90 m opening.
static func _customs(rows: PackedFloat32Array, solids: Array, heading: float):
	if rows.size()!=2340*20:return
	for idx in [980,1758,1860,1974,2088,2200,2318]:
		var k: int = idx*20
		var corners := _corners(rows,idx)
		if corners.size()!=4:return
		corners.sort_custom(func(a,b):return a.x<b.x)
		var left:=corners[0]
		var rim:=corners[1]
		var inner:=corners[3]
		if absf(rim.y+11.95775)>.001 or absf(inner.x-3.1108)>.001:return
		var edge:float=-12. if idx==2318 else -11.9
		var a:=Vector2(left.x,edge)
		var b:=Vector2(3.15,edge)
		var triangles: Array = []
		if rim.y>edge:
			# The final tread's second vertex extends 42 mm under the
			# narrower deck. Seat it against the edge, leaving no overlay.
			rows[k+8]=edge-rows[k+11]
			rim.y=edge
			triangles.append([left,a,rim])
		else:
			triangles.append_array([[left,a,rim],[rim,a,b]])
		triangles.append([rim,b,inner])
		_bridge(rows,solids,k,triangles,heading)

	for first in [946,1726,1834,1910,2024,2138,2250]:
		var corners := _corners(rows,first)
		if corners.size()!=4:return
		corners.sort_custom(func(a,b):return a.x<b.x)
		var inner:=corners[0]
		var rim:=corners[2]
		var right:=corners[3]
		if absf(rim.y+11.9637)>.001 or absf(inner.x-3.1911)>.001:return
		var b:=Vector2(3.15,-11.9)
		var c:=Vector2(right.x,-11.9)
		_bridge(rows,solids,first*20,[[inner,b,rim],[b,c,rim],[rim,c,right]],heading)

static func fit(address: String, rows: PackedFloat32Array, solids: Array, axis: Vector3):
	if address=="fogport/199":
		_customs(rows,solids,atan2(axis.z,axis.x))
		return
	if slots.is_empty():
		slots=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/rooms/spiral_landing.json"))
	# The wheat library also has a square well, edged by a triangulated round floor.
	if address=="wheat/2244":
		for spec in [[130,162,3.05,-2.65],[300,332,6.1,-2.65]]:
			if not _return(rows,solids,spec,false,atan2(axis.z,axis.x)):push_warning("Recheck library stair")
		return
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

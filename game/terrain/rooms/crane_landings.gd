extends RefCounted

## #740 白鹤城/房子设计/大房子/大房子.json: use upper deck heights, not
## storey count * 4. The corner tower has just two decks 23.44 m apart.
const DECK := {"205":63.50, "211":23.44}
const Spiral = preload("res://terrain/rooms/spiral_landing.gd")

# Mirror the room stream's surveyed deck allowance in the area index.
static func cover(table: Dictionary):
	var file := FileAccess.open("res://town/interior_data/crane.bin",FileAccess.READ)
	var plans: Array = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	for i in plans.size():
		if not DECK.has(plans[i][0]):continue
		var top := float(plans[i][2]) + float(DECK[plans[i][0]]) + 5.
		for item in table.values():
			if item[4].has(float(i)):item[3]=maxf(item[3],top)

# Last radial face to the next first face. The opening is on the west here,
# turned 90 degrees from the ordinary apartment flights.
static func fit(id:String, rows:PackedFloat32Array, solids:Array, axis:Vector3):
	if id not in ["205","2416"]:return
	var centre := Vector2(1.10,-3.60) if id=="2416" else Vector2(0.,-13.)
	var pairs := [[80,132,.15],[164,216,.15],[248,-1,.15]] if id=="2416" else [
		[2168,2302,-1.35],[2360,2510,-1.35],[2568,2718,-1.35],[2784,2934,-1.35],
		[3000,3150,-1.15],[3216,3414,-1.15],[3516,3666,-1.15],[3768,-1,-1.15]]
	for pair in pairs:
		var last:=Spiral._corners(rows,pair[0])
		if last.size()!=4:
			push_warning("Recheck Crane stair "+id)
			return
		last.sort_custom(func(a,b):return a.x<b.x)
		var outer:Vector2=last[0]
		var inner:Vector2=last[2]
		if not (outer.y<centre.y and inner.y<centre.y and outer.y>last[1].y and inner.y>last[3].y):
			push_warning("Recheck Crane stair chord "+id)
			return
		var edge:float=pair[2]
		# At 39 m the deck well narrows by 200 mm.
		if outer.x<edge:
			outer=outer.lerp(inner,(edge-outer.x)/(inner.x-outer.x))
		var shape:=PackedVector2Array([outer,inner])
		if pair[1]>=0:
			var first:=Spiral._corners(rows,pair[1])
			first.sort_custom(func(a,b):return a.x<b.x)
			shape.append(first[2])
			shape.append(first[0])
			shape.append(Vector2(edge,first[0].y))
		else:
			# No next flight on the top deck, finish to the far return.
			shape.append(Vector2(inner.x,centre.y+centre.x-edge))
			shape.append(Vector2(edge,centre.y+centre.x-edge))
		if outer.x>edge+.0001:
			shape.append(Vector2(edge,outer.y))
		var indices:=Geometry2D.triangulate_polygon(shape)
		var tris:=[]
		for i in range(0,indices.size(),3):
			tris.append([shape[indices[i]],shape[indices[i+2]],shape[indices[i+1]]])
		Spiral._bridge(rows,solids,int(pair[0])*20,tris,atan2(axis.z,axis.x))

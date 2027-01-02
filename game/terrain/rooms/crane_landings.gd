extends RefCounted

## #740 白鹤城/房子设计/大房子/大房子.json: use upper deck heights, not
## storey count * 4. The corner tower has just two decks 23.44 m apart.
const DECK := {"205":63.50, "209":20.08, "210":29.04, "211":23.44, "212":35.76}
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
	if LAST.has(id):_crown(id,rows,solids,axis)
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

# #740 4e1b9fef. The last radial step must meet the deck, but the
# earlier turn underneath it needs the entire surveyed square cutout.
const LAST := {"209":382,"210":514,"211":436,"212":588}

static func _rim(p:Vector2,r:float)->Vector2:
	if p.distance_squared_to(Vector2(0,-4.5))>2.56:return p
	return Vector2(signf(p.x)*r,-4.5+signf(p.y+4.5)*r)

static func _crown(id:String,rows:PackedFloat32Array,solids:Array,axis:Vector3):
	var r:=.95 if id=="209" else 1.05
	var end:=int(LAST[id])
	var last:=Spiral._corners(rows,end)
	if last.size()!=4:
		push_error("Recheck Crane last chord "+id)
		return
	for pair in solids:
		if pair.size()==5 and absf(pair[4]-float(DECK[id]))<.001:
			for i in [0,2]:
				pair[i]=signf(pair[i])*r
				pair[i+1]=4.5+signf(pair[i+1]-4.5)*r
	for k in range(0,rows.size(),20):
		if absf(rows[k+7]-float(DECK[id])+.07)>.002 or absf(rows[k+5]-.14)>.002:continue
		var p:=Vector2(rows[k+3],rows[k+11])
		var a:=_rim(p,r)
		var u:=_rim(p+Vector2(rows[k],rows[k+8]),r)-a
		var v:=a-_rim(p-Vector2(rows[k+2],rows[k+10]),r)
		rows[k+3]=a.x
		rows[k+11]=a.y
		rows[k]=u.x
		rows[k+8]=u.y
		rows[k+2]=v.x
		rows[k+10]=v.y
	last.sort_custom(func(a,b):return a.x<b.x)
	var inner:=last[1]
	var outer:=last[3]
	var shape:=PackedVector2Array([inner,outer,Vector2(r,outer.y),Vector2(r,-4.5-r),Vector2(inner.x,-4.5-r)])
	var indices:=Geometry2D.triangulate_polygon(shape)
	var tris:=[]
	for i in range(0,indices.size(),3):
		tris.append([shape[indices[i]],shape[indices[i+2]],shape[indices[i+1]]])
	Spiral._bridge(rows,solids,end*20,tris,atan2(axis.z,axis.x))

# Keep the barn in its surveyed district, never both extracts.
static func barn(key:String,table:Dictionary,skip:Array,step:int):
	var file:=FileAccess.open("res://town/interior_data/"+key+".bin",FileAccess.READ)
	var plans:Array=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	for i in plans.size():
		var p:Array=plans[i]
		if p[0]!="13732":continue
		if key=="cedar":
			if not skip.has(float(i)):skip.append(float(i))
			for cell in table.values():cell[4].erase(float(i))
			return
		skip.erase(float(i))
		for x in range(floori((p[1]-19.)/step),floori((p[1]+19.)/step)+1):
			for z in range(floori((p[3]-19.)/step),floori((p[3]+19.)/step)+1):
				var pos:=Vector2i(x,z)
				if not table.has(pos):table[pos]=[x,z,24.,36.5,[]]
				var cell:Array=table[pos]
				cell[2]=minf(cell[2],24.)
				cell[3]=maxf(cell[3],36.5)
				if not cell[4].has(float(i)):cell[4].append(float(i))
		return

static func rails(rows:PackedFloat32Array,id:String):
	if not LAST.has(id):return
	var old:float={"209":.63,"210":.8,"211":.73,"212":.8}[id]
	var ratio:=(.95 if id=="209" else 1.05)/old
	for k in range(0,rows.size(),20):
		if rows[k+7]<DECK[id]:continue
		var y:=rows[k+5]
		if absf(y-.98)>.001 and absf(y)>.001:continue
		var offset:=Vector2(rows[k+3],rows[k+11]+4.5)
		if absf(maxf(absf(offset.x),absf(offset.y))-old)>.001:continue
		rows[k+3]=offset.x*ratio
		rows[k+11]=offset.y*ratio-4.5
		rows[k+1]*=ratio
		rows[k+9]*=ratio

static func rail_payload(id:String,data:PackedByteArray)->PackedByteArray:
	if not LAST.has(id):return data
	var start:=4+data.decode_u32(0)
	var config:Array=JSON.parse_string(data.slice(4,start).get_string_from_utf8())
	start+=int(config[0][0])*80
	var end:=start+int(config[0][1])*80
	var rows:=data.slice(start,end).to_float32_array()
	rails(rows,id)
	var changed:=data.slice(0,start)
	changed.append_array(rows.to_byte_array())
	changed.append_array(data.slice(end))
	return changed

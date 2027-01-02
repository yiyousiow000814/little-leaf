extends RefCounted
## The replacement meshes already include the street-facing wall and roof edge.
## Cut by owner and local depth, never by camera or a world-space rectangle.
const FOUNDATION := Color("b3a994")
const SOURCE := "town/leaf/houses01.bin"
# Source wall pigments from the twelve existing shells. On the ground
# floor station_detail tags former shop paint at .28, and interior linings
# at .12. Above the shop, only exterior plaster has these source colours.
const OLD_PLASTER := {
	"17655":0xf5efe0ff, "17654":0xe6c9a4ff, "17653":0xefdfbdff,
	"17652":0xf1e4c6ff, "17651":0xf1e4c6ff, "17657":0xf1e4c6ff,
	"17656":0xecdcb8ff, "17448":0xf1e4c6ff, "17449":0xefdfbdff,
	"17450":0xf4ead2ff, "17451":0xc98b74ff, "17452":0xecdcb8ff,
}
var plans := {}
var owners := {}

# West shells predate station_detail.bin. The same house archive contains
# unrelated blocks, so restrict offsets by both the file and the owner.
# Walls, Stone, Timber, Roofs, Pane5, Windows, porch lamp, shop / upper pigments.
const WEST := {
	"17370":[203624,196614,198478,195823,194973,0,195449,0x4a8069ff,0xf1e4c6ff],
	"17371":[224184,217370,219340,216556,215836,238792,0,0xd3a24cff,0xefdfbdff],
	"17372":[247047,240618,242572,239828,238929,0,239454,0x7d6b90ff,0xf4ead2ff],
	"17373":[269120,263079,264854,262315,261536,0,261941,0x94674cff,0xf5efe0ff],
	"17374":[287086,278846,282131,278084,277190,0,277707,0xe4d6b4ff,0xe6c9a4ff],
	"17375":[309867,300808,304238,300018,298695,0,299644,0xe4d6b4ff,0xf1e4c6ff],
	"17376":[341842,333881,337134,333078,331673,368598,332705,0x4a8069ff,0xf1e4c6ff],
	"17400":[854823,847503,850775,846727,846311,0,0,0xe4d6b4ff,0xf1e4c6ff],
	"17401":[871257,862911,866268,862160,861091,0,861780,0x5d8ba3ff,0xefdfbdff],
	"17402":[896423,888610,891905,887781,887395,0,0,0x5d8ba3ff,0xe6c9a4ff],
	"17403":[916255,908738,912140,907941,906808,930508,907564,0xd3a24cff,0xf5efe0ff],
	"17404":[939648,932283,935694,931466,930644,957952,0,0x7d6b90ff,0xecdcb8ff],
	"17645":[4288772,4281162,4284231,4280361,4279669,0,4279992,0x94674cff,-1],
	"17646":[4301456,4293865,4297243,4293059,4292537,0,0,0x6b9672ff,0xf1e4c6ff],
	"17647":[4319366,4310658,4314212,4309807,4308696,4335888,4309429,0xc98b74ff,0xe4d6b4ff],
}
const CROSS_EAVES := ["17652","17371","17375","17401","17647"]
var west_parts := {}

func west(source:String,offset:int,geometry:Array,edges:Array):
	if source!=SOURCE or not west_parts.has(offset):return
	var part:Array=west_parts[offset]
	var id:String=part[0]
	var kind:int=part[1]
	var plan:Array=plans[id]
	if not edges.is_empty():
		for i in 3:geometry[i].append_array(edges[i])
		edges.clear()
	var points:PackedVector3Array=geometry[0].to_vector3_array()
	var ink:PackedColorArray=geometry[2].to_color_array()
	if points.is_empty():return
	if kind==3:_roof(id,plan,points,ink)
	var origin:Vector3=plan[0]
	var inward:Vector3=plan[1]
	var lift:float=plan[2]
	var n:PackedVector3Array=geometry[1].to_vector3_array()
	var write:=0
	for i in range(0,points.size(),3):
		var high:=maxf(points[i].y,maxf(points[i+1].y,points[i+2].y))
		var plinth:=kind==1 and ink[i].is_equal_approx(FOUNDATION) and high<origin.y+.001
		if kind==3:
			if id in CROSS_EAVES and i>=48 and i<84:continue
		elif not plinth:
			var depth:=maxf((points[i]-origin).dot(inward),maxf((points[i+1]-origin).dot(inward),(points[i+2]-origin).dot(inward)))
			if depth<=.405:continue
		var pigment:=ink[i].to_rgba32()
		var coat:bool=kind==0 and (pigment==WEST[id][7] or pigment==WEST[id][8])
		for j in range(i,i+3):
			var pt:=points[j]
			if not plinth:pt.y+=lift
			elif pt.y<origin.y-.1:pt.y+=minf(lift,0.)
			else:pt.y=origin.y+lift-.02
			points[write]=pt
			ink[write]=plan[5] if coat else ink[j]
			n[write]=n[j]
			write+=1
	points.resize(write)
	n.resize(write)
	ink.resize(write)
	geometry[0]=points.to_byte_array()
	geometry[1]=n.to_byte_array()
	geometry[2]=ink.to_byte_array()

# The station palette was chosen with warm pavement bounce in shade.
# Use street.gd's actual material, including its daytime and dusk uniforms.
func shade(forest:Dictionary,slot:int,offset:int,g:Array,mat:int)->bool:
	if mat!=0 or not west_parts.has(offset):return false
	var part:Array=west_parts[offset]
	var kind:int=part[1]
	if kind>3:return false
	if g[0].is_empty():return true
	if not forest.has(slot):
		forest[slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var batch:Array=forest[slot]
	var plan:Array=plans[part[0]]
	var origin:Vector3=plan[0]
	var axis:Vector3=plan[1]
	var right:=Vector3.UP.cross(axis)
	var v:PackedVector3Array=g[0].to_vector3_array()
	var n:PackedVector3Array=g[1].to_vector3_array()
	var c:PackedColorArray=g[2].to_color_array()
	var uv:=PackedVector2Array()
	var uv2:=PackedVector2Array()
	uv.resize(v.size())
	uv2.resize(v.size())
	for i in range(0,v.size(),3):
		var grain:=right if absf(n[i].dot(axis))>.65 else axis
		if absf(n[i].y)>.75:grain=right
		var across:=n[i].cross(grain).normalized()
		var material:=.39 if kind==0 else (.78 if kind==2 else .22)
		if kind==3 and not c[i].is_equal_approx(plan[3]):material=.75
		for j in range(i,i+3):
			uv[j]=Vector2((v[j]-origin).dot(grain),(v[j]-origin).dot(across))
			uv2[j]=Vector2(material,1.)
	batch[0].append_array(g[0])
	batch[1].append_array(g[1])
	batch[2].append_array(g[2])
	batch[3].append_array(uv.to_byte_array())
	batch[4].append_array(uv2.to_byte_array())
	return true

func _init():
	var survey=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for h in survey["房子"]:
		var centre=h["门面正中"]
		var axis=h["往屋里"]
		plans[str(int(h["编号"]))]=[
			Vector3(centre[0],h["旧设计的地板"],centre[1]),
			Vector3(axis[0],0.,axis[1]).normalized(),
			h["地板海拔"]-h["旧设计的地板"],Color(h["颜色"]["瓦"]),
			Color(h["颜色"].get("梁","85705a")),Color(h["颜色"]["墙"])]
	for id in WEST:
		if not plans.has(id):continue
		for i in 7:
			var offset:int=WEST[id][i]
			if offset!=0:
				west_parts[offset]=[id,i]
				owners[offset]=id
	var file=FileAccess.open("res://terrain/places/station_detail.bin",FileAccess.READ)
	var index=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	for offset in index[SOURCE]:
		var id=str(int(index[SOURCE][offset][1]))
		if plans.has(id):owners[int(offset)]=id

func front(gate:Array)->bool:
	var plan=plans.get(str(gate[0]))
	if plan==null:return false
	var at:=Vector3(gate[1],gate[2],gate[3])
	return absf((at-Vector3(plan[0])).dot(plan[1]))<.5

# Tile courses above the four west fasciae and #17652 run across the
# slope. The remaining courses run up the gables. Move only the exposed lip, not the ridge or rear.
static func _roof(id:String,plan:Array,points:PackedVector3Array,ink:PackedColorArray):
	var forward:Vector3=plan[1]
	var tile:Color=plan[3]
	var trim:Color=plan[4]
	for i in points.size():
		var face:=i/3
		var depth:float=(points[i]-plan[0]).dot(forward)
		if id in CROSS_EAVES:
			if depth<-.2:
				points[i]+=forward*(.08-depth)+Vector3.UP*.486
		elif depth<-.12:
			points[i]+=forward*(-.058-depth)
		if face in [0,1,8,9] or face>=40:
			ink[i]=tile
		elif face<16:
			ink[i]=trim.darkened(.15)
		else:
			ink[i]=trim

static func _plaster(ink:Color,old:int,points:PackedVector3Array,i:int)->bool:
	if ink.to_rgba32()==old or is_equal_approx(ink.a,.28):return true
	if not is_equal_approx(ink.a,.12):return false
	# The only exposed parts of the ground lining are 400 mm deep
	# returns at openings. Do not change the room-facing planes.
	for j in 3:
		var edge:=points[i+j]-points[i+(j+1)%3]
		if absf(edge.y)<.001 and absf(edge.length()-.4)<.002:return true
	return false

func cut(batch:Array,source:String,offset:int,geometry:Array,edges:Array,finish:int,finishes)->bool:
	if source!=SOURCE or not owners.has(offset) or west_parts.has(offset) or finish>4:return false
	var id:String=owners[offset]
	var plan:Array=plans[id]
	var raw=geometry.duplicate()
	# Retain UVs and edge-distance channels in exactly the source triangle
	# order. The old face and all its extra materials leave the same batch.
	if not edges.is_empty():
		for j in 3:raw[j]=raw[j]+edges[j]
	var points:PackedVector3Array=raw[0].to_vector3_array()
	if points.is_empty():return true
	if finish<4:
		for i in 4:raw.append(PackedByteArray())
		finishes.append(raw,offset,points.size())
	var c:PackedColorArray=raw[2].to_color_array()
	if finish==3:_roof(id,plan,points,c)
	var origin:Vector3=plan[0]
	var inward:Vector3=plan[1]
	var lift:Vector3=Vector3.UP*plan[2]
	var runs:=PackedInt32Array()
	var start:=-1
	for i in range(0,points.size(),3):
		var a:=(points[i]-origin).dot(inward)
		var b:=(points[i+1]-origin).dot(inward)
		var d:=(points[i+2]-origin).dot(inward)
		# Front masonry returns are 40 cm deep. Through-side slabs,
		# rear panes, and the buried stone skirt stay on the shell.
		var keep:=maxf(a,maxf(b,d))>.405 or finish==3
		var plinth:=finish==1 and c[i].is_equal_approx(FOUNDATION) and maxf(points[i].y,maxf(points[i+1].y,points[i+2].y))<origin.y+.001
		if plinth:keep=true
		# The supplied 17652 fascia spans the full width under the new tiles.
		if finish==3 and id=="17652" and i>=48 and i<84:keep=false
		if not keep:
			if start>=0:
				runs.append(start)
				runs.append(i)
				start=-1
			continue
		if start<0:start=i
		var coat:=finish==0 and _plaster(c[i],OLD_PLASTER[id],points,i)
		for j in range(i,i+3):
			if plinth:
				# Leave the foundation foot embedded even under a raised shop.
				# The actual playable surface is the separate interior floor.
				if points[j].y<origin.y-.1:
					points[j].y+=minf(0.,lift.y)
				else:
					points[j].y=origin.y+lift.y-.02
				continue
			points[j]+=lift
			if coat:c[j]=plan[5]
	if start>=0:
		runs.append(start)
		runs.append(points.size())
	raw[0]=points.to_byte_array()
	raw[2]=c.to_byte_array()
	const STRIDE:=[12,12,16,8,8,12,12]
	for channel in raw.size():
		var step:int=STRIDE[channel]
		for k in range(0,runs.size(),2):
			batch[channel].append_array(raw[channel].slice(runs[k]*step,runs[k+1]*step))
	return true

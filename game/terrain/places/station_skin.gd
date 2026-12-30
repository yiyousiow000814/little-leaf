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

# The tile row supplied for #17652 runs across the slope. The other eleven
# rows run up the gables. Move only the exposed lip, not the ridge or rear.
static func _roof(id:String,plan:Array,points:PackedVector3Array,ink:PackedColorArray):
	var forward:Vector3=plan[1]
	var tile:Color=plan[3]
	var trim:Color=plan[4]
	for i in points.size():
		var face:=i/3
		var depth:float=(points[i]-plan[0]).dot(forward)
		if id=="17652":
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
	if source!=SOURCE or not owners.has(offset) or finish>4:return false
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

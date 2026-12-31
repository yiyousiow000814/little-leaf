extends RefCounted
## Use the owner records from the same 造型 export as the open-door meshes.
## Never infer an address from the position of its vertices.
const BASE="res://town/snowgate/houses"
const MOVES={"12031":Vector3(2.01,0,-5.55),"12030":Vector3(2.19,0,-5.59),"12022":Vector3(1.68,0,2.54),"12020":Vector3(-1.54,0,4.23)}
var owners={}
var room_light={}
var slots:={}
var origin:={}

static func panel_course(width:int,height:int)->int:
	# 1 = masonry, 2 = lap siding, 3 = standing seam, 4 = staggered
	# tiles/brick, 5 = woven grid. Dimensions are exported in mm.
	if height>=3000:return 3
	if width==7000:return 2
	if width==600 and height==300:return 1
	if height==500 and width in [50,120]:return 5
	return 4

func reserve(materials:Array,maps:Texture2DArray,folder:String=BASE,selected:Dictionary={},restore_courses:=false):
	var info=JSON.parse_string(FileAccess.get_file_as_string(folder+".json" if folder==BASE else folder.get_base_dir()+"/village.json"))
	var f=FileAccess.open(folder+("00.bin" if folder==BASE else ".bin"),FileAccess.READ)
	var lookup={}
	var village=folder!=BASE
	if village:
		f.get_32()
		var size=f.get_32()
		f.seek(f.get_position()+size)
	for row in (info.homes if village else info.streams[0]):
		var name:String=row[0].get_slice("#",0)
		var owner:String=row[0].get_slice("#",1) if village else str(int(row[1]))
		owners[f.get_position()]=owner
		if village and name=="Windows" and selected.has(owner) and int(owner)%6==0:
			room_light[f.get_position()]=int(owner)
		if (selected.has(owner) if village else owner!="2312") and (name.begins_with("Panel_") or name=="Timber"):
			if not lookup.has(name):
				var mat:=ShaderMaterial.new()
				mat.shader=preload("res://terrain/hand/snowgate.gdshader")
				mat.set_shader_parameter("maps",maps)
				if name!="Timber":
					var t=name.split("_")
					mat.set_shader_parameter("pitch",Vector2(float(t[1]),float(t[2]))*.001)
					mat.set_shader_parameter("joint",float(t[3])*.001)
					mat.set_shader_parameter("grout",Color.from_string("#"+t[4],Color.WHITE))
					var layout=1 if t[1]=="600" else (2 if t[1]=="7000" else 3)
					if restore_courses:layout=panel_course(int(t[1]),int(t[2]))
					mat.set_shader_parameter("course",layout)
				lookup[name]=materials.size()
				materials.append(mat)
			var index:=f.get_position()
			slots[index]=lookup[name]
			var a=info.anchors[owner]
			origin[index]=Vector3(a[0],a[1],a[2])+(Vector3.ZERO if village else MOVES.get(owner,Vector3.ZERO))
		for j in (3 if village else 4):
			f.get_32()
			var length=f.get_32()
			f.seek(f.get_position()+length)

func take(key:int,geo:Array,edges:Array,groups:Dictionary)->bool:
	if not slots.has(key):return false
	var slot=slots[key]
	if not groups.has(slot):groups[slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedVector2Array(),PackedVector2Array()]
	var group=groups[slot]
	for data in [geo,edges]:
		if data.is_empty():continue
		for i in 3:group[i].append_array(data[i])
		var pos:PackedVector3Array=data[0].to_vector3_array()
		var base:Vector3=origin[key]
		var plan:=PackedVector2Array()
		var height:=PackedVector2Array()
		plan.resize(pos.size())
		height.resize(pos.size())
		for i in pos.size():
			var p:=pos[i]-base
			plan[i]=Vector2(p.x,p.z)
			height[i]=Vector2(p.y,0.)
		group[3].append_array(plan)
		group[4].append_array(height)
	return true

func relocate(key,geo,edges):
	var owner=owners.get(key)
	if owner=="2312":return true
	if MOVES.has(owner):
		for item in [geo,edges]:
			if not item.is_empty():
				var v=item[0].to_vector3_array()
				for j in v.size():v[j]+=MOVES[owner]
				item[0]=v.to_byte_array()
	return false

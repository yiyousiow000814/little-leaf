extends RefCounted
## Use the owner records from the same 造型 export as the open-door meshes.
## Never infer an address from the position of its vertices.
const BASE="res://town/snowgate/houses"
const MOVES={"12031":Vector3(2.01,0,-5.55),"12030":Vector3(2.19,0,-5.59),"12022":Vector3(1.68,0,2.54),"12020":Vector3(-1.54,0,4.23)}
var owners={}
var room_light={}
var slots:={}
var origin:={}
var bearings:={}
var curved:={}

static func panel_course(width:int,height:int)->int:
	# 1 = masonry, 2 = lap siding, 3 = standing seam, 4 = staggered
	# tiles/brick, 5 = woven grid. Dimensions are exported in mm.
	if height>=3000:return 3
	if width==7000:return 2
	if width==600 and height==300:return 1
	if height==500 and width in [50,120]:return 5
	return 4

# The connected world batches these precincts without their material names.
# Re-associate the original stream offsets here. Untagged geometry stays
# with the existing renderer, including authored stonework and joinery.
func reserve_panels(materials:Array,maps:Texture2DArray,rows:Array,path:String,anchors:Dictionary):
	var f=FileAccess.open(path,FileAccess.READ)
	var lookup={}
	for row in rows:
		var name:String=row[0]
		if name.begins_with("Panel_"):
			var eaves=path.begins_with("res://town/cedar/") and name.begins_with("Panel_200_500_")
			if eaves:curved[f.get_position()]=true
			if not lookup.has(name):
				lookup[name]=materials.size()
				var panel=panel_material(name,maps,true)
				panel.set_shader_parameter("eaves",eaves)
				panel.set_shader_parameter("painted",path.begins_with("res://town/sail/") and name.begins_with("Panel_7000_"))
				panel.set_shader_parameter("full_board",name.begins_with("Panel_7000_"))
				panel.set_shader_parameter("tread",name=="Panel_600_300_30_948e81")
				materials.append(panel)
			var index=f.get_position()
			slots[index]=lookup[name]
			var a=anchors[str(int(row[1]))]
			if a.size()>5:bearings[index]=a[5]
			origin[index]=Vector3(a[0],a[1],a[2])
		for j in 4:
			f.get_32()
			var length=f.get_32()
			f.seek(f.get_position()+length)

static func panel_material(name:String,maps:Texture2DArray,restore_courses:bool)->ShaderMaterial:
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
	return mat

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
				lookup[name]=materials.size()
				materials.append(panel_material(name,maps,restore_courses))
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
		var bearing:float=bearings.get(key,0.)
		var plan:=PackedVector2Array()
		var height:=PackedVector2Array()
		plan.resize(pos.size())
		height.resize(pos.size())
		if curved.has(key):
			if not preload("res://terrain/hand/cedar_courses.gd").unwrap(pos,plan,height):
				push_error("Incomplete roof rings for "+str(key))
		else:
			for i in pos.size():
				var p:=pos[i]-base
				plan[i]=Vector2(p.x,p.z)
				height[i]=Vector2(p.y,bearing)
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

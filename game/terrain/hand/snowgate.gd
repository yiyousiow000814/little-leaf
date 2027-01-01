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
var clay:={}

# #740 b88a68fa, 麦丘村/房子设计/房子 (麦丘 and 没有街名), 补过的瓦.
# Remaining surveyed roofs have only the original clay mix. Exclude handmade homes.
const REPAIRS := {
	"11040": 3, "11042": 8, "11047": 5, "11049": 5, "11050": 9, "11052": 5,
	"11055": 7, "11057": 5, "11058": 7, "11060": 3, "11061": 8, "11062": 6,
	"11066": 7, "11067": 6, "11068": 9, "11071": 3, "11074": 5, "11075": 7,
	"11076": 8, "11077": 5, "11080": 8, "11083": 4, "11084": 8, "11085": 5,
	"11087": 6, "11089": 4, "11090": 3, "11101": 5, "11103": 4, "11105": 7,
	"11108": 8, "11109": 6, "13602": 8, "13607": 6,
}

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
			var wheat_clay:=folder=="res://wheat/homes" and name=="Panel_200_280_9_844b38"
			var test:=wheat_clay and owner=="11082" and (OS.get_cmdline_user_args().has("--mai-light") or OS.get_cmdline_user_args().has("--mai-colour"))
			var label:String=name+"#11082" if test else name
			if not lookup.has(label):
				lookup[label]=materials.size()
				var mat:=panel_material(name,maps,restore_courses)
				if test:
					var variant:=Shader.new()
					var light:="#define MAI_LIGHT\n" if OS.get_cmdline_user_args().has("--mai-light") else ""
					variant.code="#define MAI_COLOUR\n"+light+mat.shader.code
					mat.shader=variant
				if wheat_clay:
					mat.set_shader_parameter("wheat_clay",true)
				materials.append(mat)
			var index:=f.get_position()
			if wheat_clay:
				clay[index]=REPAIRS.get(owner,0)
			slots[index]=lookup[label]
			var a=info.anchors[owner]
			origin[index]=Vector3(a[0],a[1],a[2])+(Vector3.ZERO if village else MOVES.get(owner,Vector3.ZERO))
		for j in (3 if village else 4):
			f.get_32()
			var length=f.get_32()
			f.seek(f.get_position()+length)

# Anchor a small patch to the inside of one large upward-facing triangle.
# Only the chosen plane uses UV2.y for the count. Its projected axes come
# from the normal, so this component is otherwise unused on sloping panels.
static func clay_patch(pos:PackedVector3Array,normals:PackedVector3Array,plan:PackedVector2Array,height:PackedVector2Array,count:int,owner:int):
	var best:=-1
	var area:=0.
	for i in range(0,pos.size(),3):
		if normals[i].y<.5 or normals[i].y>.99:continue
		var size:=(pos[i+1]-pos[i]).cross(pos[i+2]-pos[i]).length()
		if size>area*1.01:
			best=i
			area=size
	if best<0:return
	# Vary the location per property without drifting on reload or extending
	# to the edges of the triangle. Counts come from the housing schedule.
	var u:=.23+.018*((owner*7)%13)
	var v:=.23+.017*((owner*5)%11)
	var center:=pos[best]+(pos[best+1]-pos[best])*u+(pos[best+2]-pos[best])*v
	var n:=normals[best]
	for i in pos.size():
		var d:=pos[i]-center
		if n.dot(normals[i])>.9999 and absf(n.dot(d))<.005:
			plan[i]=Vector2(d.x,d.z)
			height[i]=Vector2(d.y,count)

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
		if clay.get(key,0)>0:
			clay_patch(pos,data[1].to_vector3_array(),plan,height,clay[key],int(owners[key]))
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

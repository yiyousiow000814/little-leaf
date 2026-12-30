extends RefCounted
## Only the reviewed Station Street rooms. All positions below are in
## the original piece's local axes. No world coordinates, no layout changes.
const STREET = ["17655","17654","17653","17652","17651","17657",
	"17656","17448","17449","17450","17451","17452",
	"17376","17374","17375","17373","17372","17370","17371","17646","17645",
	"17647","17400","17401","17404","17402","17403"]
const SHADER = preload("res://terrain/rooms/decor/station.gdshader")
const DYES = {
	"shelfA":["8ea2a7","c8895a","af683e"],"shelfB":["c8895a","af683e","8ea2a7"],
	"quiltA":["6e9978","f7eddb","6e9978"],"quiltB":["7c9bb7","f7eddb","c76950"],
	"quiltC":["efdfc2","f7eddb","deb052"],
	"coatsA":["c96a4f","e0ac50","e0a493"],"coatsB":["6e9a77","7d9bb8","efe2c0"],
	"coatsC":["c96a4f","e0ac50","e0a493"],
	"stoveA":["9abeb0","dfe7d9","8ead9c"],"stoveB":["d49375","eadfc3","deb979"],
	"stoveC":["afc5d3","efeada","98b1bd"]
}
# Match the plan, original mesh size and palette rather than world location.
const FLOWERS = {24882:"flowers",6216:"flowerTable",1590:"flowerDesk"}
const GOODS = {"17449":{1920:"loomShelf",1152:"loomTable",216:"swatches"},
	"17657":{1152:"bolts",216:"swatches"},
	"17656":{5176:"produce56",272:"produceDesk",1032:"produceTable",298:"crateA"},
	"17452":{5176:"produce52",272:"produceDeskB",1032:"produceTableB",298:"crateA"},
	"17653":{5176:"harvest",1884:"bushels",2072:"prepare",298:"crateA"},
	"17654":{96:"oven",2204:"bread"},
	"17652":{4944:"ironTable",7792:"rings",1272:"ironDesk"},
	"17655":{1920:"copper",3082:"tea"},
	"17451":{2484:"cabinet",1846:"table",2944:"jars",432:"pots"},
	"17450":FLOWERS,"17651":FLOWERS}
const KEEP = {"loomShelf":[31],"loomTable":[31],
	"bolts":[31],"swatches":[2235,5771,5772],
	"produce56":[4531],"produce52":[4531],"produceTableB":[31],"produceDeskB":[5771,5772,2235],"produceTable":[31],"produceDesk":[5771,5772,2235],
	"harvest":[4531],"bushels":[1430,1431],"crateA":[970],"crateB":[970],
	"prepare":[49,465,970,1430,1431,1800,1801,3044,3045],
	"copper":[5771,5772,2235],
	"tea":[8201],
	"oven":[3301],"bread":[2252],"ironTable":[31],"rings":[31],"ironDesk":[5771,5772,2235],
	"cabinet":[8306,8307,8308,45],
	"table":[31],
	"jars":[31],
	"pots":[5771,5772,2235],
	"flowers":[2688],
	"flowerTable":[31],
	"flowerDesk":[2235,5771,5772]}
# Only the station palette needs this switch. A global instance uniform
# reserved slots for every streamed chair, even on unrelated city blocks.
var board_paints: Dictionary = {}
var retained = {}
var additions = {}
var materials = {}
var curtain: ArrayMesh

# Decode one nearby product at a time. The job owns its file and arrays,
# never a scene node or a rendering resource. A teleport can still load a
# piece synchronously; the pending copy is then discarded on collection.
var pending := -1
var loading := ""
var decoded := []
var warm_frame := -1
var locations := {}

func finish_job():
	if pending<0:return
	WorkerThreadPool.wait_for_task_completion(pending)
	pending=-1
	if not additions.has(loading):
		additions[loading]=_upload(decoded)
	decoded=[]

func warm(plans: Array, eye: Vector3):
	if warm_frame==Engine.get_process_frames():return
	warm_frame=Engine.get_process_frames()
	if pending>=0:
		if not WorkerThreadPool.is_task_completed(pending):return
		finish_job()
	if locations.is_empty():
		for plan in plans:
			if not GOODS.has(plan[0]):continue
			var pieces: Array=[]
			for kind in GOODS[plan[0]].values():
				if kind in ["produce52","produce56"]:
					for j in 3:pieces.append(kind+str(j))
				else:
					pieces.append(kind)
					if kind=="crateA":pieces.append("crateB")
			locations[plan[0]]=[Vector3(plan[1],plan[2],plan[3]),pieces]
	var closest:=34.*34.
	var next_piece:=""
	for entry in locations.values():
		var d:=eye.distance_squared_to(entry[0])
		if d>=closest:continue
		for kind in entry[1]:
			if additions.has(kind):continue
			next_piece=kind
			closest=d
			break
	if next_piece.is_empty():return
	loading=next_piece
	pending=WorkerThreadPool.add_task(_unpack.bind(loading,decoded),false,"Station goods")

func _piece(kind: String) -> ArrayMesh:
	if additions.has(kind):return additions[kind]
	var arrays:=[]
	_unpack(kind,arrays)
	additions[kind]=_upload(arrays)
	return additions[kind]

static func _unpack(kind: String, arrays: Array):
	var file="goods" if KEEP.has(kind) else "station"
	if kind in ["cabinet","table","jars","pots"]:file="medicine"
	if kind.begins_with("produce"):file="produce"
	if kind in ["loomTable","loomShelf"]:file="cloth"
	var bank=FileAccess.open("res://terrain/rooms/decor/"+file+".bin",FileAccess.READ)
	var manifest=JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	var row=manifest[kind]
	bank.seek(bank.get_position()+int(row[0]))
	var raw=bank.get_buffer(int(row[1])).decompress(int(row[2]),FileAccess.COMPRESSION_DEFLATE)
	var n=int(row[3])
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=raw.slice(0,12*n).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL]=raw.slice(12*n,24*n).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR]=raw.slice(24*n,40*n).to_color_array()
	arrays[Mesh.ARRAY_INDEX]=raw.slice(40*n).to_int32_array()

static func _upload(arrays: Array) -> ArrayMesh:
	var result=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return result

func _finish(key: String):
	if materials.has(key):return materials[key]
	var mat=ShaderMaterial.new()
	mat.shader=SHADER
	if key.begins_with("swing"):
		mat.shader=Shader.new()
		mat.shader.code="#define SWING\n"+SHADER.code
	if key.begins_with("quilt"):mat.set_shader_parameter("pattern",["quiltA","quiltB","quiltC"].find(key))
	if DYES.has(key):
		for i in 3:
			mat.set_shader_parameter("dye"+str(i),Color(DYES[key][i]))
	materials[key]=mat
	return mat

# Preserve the original textured shoe bench, flue and its height override,
# stool, legs, lower shelf and glass lantern. Keep source geometry and
# materials immutable since other streets use the same cached mesh.
func _keep(kind: String, p: Vector3, slot: int) -> bool:
	if KEEP.has(kind):return slot in KEEP[kind]
	if kind=="coats":return p.y<.35 and slot in [31,49,55]
	if kind=="stove":return p.y>1.84 and p.z<-.05 and slot==6597
	if kind=="quilt":
		if slot==1363:return absf(p.y-.42)>.0001 and absf(p.y-.505)>.0001
		return slot in [1572,1660,1717]
	if kind=="swing":return slot==7089 and not (absf(absf(p.x)-.65)<.001 and p.y>1.92)
	if kind=="shelf":return slot in [31,49]
	if kind=="plants":return slot==4530
	if kind=="basket":return slot in [49,952] or (slot==1430 and p.y>.79)
	return slot in [31,1208,1209]

# Read the original vertex streams before upload. The outer array is
# private to each replacement, packed members are copy-on-write.
func _arrays(source: ArrayMesh, surface: int) -> Array:
	var rows: Array=source.get_meta("station_arrays",[])
	if surface<rows.size():return rows[surface].duplicate()
	return source.surface_get_arrays(surface)

func _base(key: String, kind: String, source: ArrayMesh):
	if retained.has(key):return retained[key]
	var base=ArrayMesh.new()
	for s in source.get_surface_count():
		var arr=_arrays(source,s)
		if kind in ["cabinet","table","jars","pots"] and s==1:
			# Glass body is now a closed, shouldered ceramic vessel.
			continue
		if kind=="cabinet":
			var boards: PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			for j in range(24,4*24):
				boards[j].x=clampf(boards[j].x,-.72,.72)
				if j>=48:boards[j].z=clampf(boards[j].z,-.17,.037)
			arr[Mesh.ARRAY_VERTEX]=boards
		if kind=="oven":
			# Allow for the two laid stone faces within the surveyed width.
			var core:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			for j in core.size():
				if roundi(arr[Mesh.ARRAY_TEX_UV2][j].x)==3301:
					core[j].x=clampf(core[j].x,-.786,.786)
			arr[Mesh.ARRAY_VERTEX]=core
		if kind=="loomShelf":
			# Two stiles, a backing and five shelves. Seat all boards
			# inside the uprights instead of exposing coplanar edges.
			var frame:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			for j in range(2*24,8*24):
				frame[j].x=clampf(frame[j].x,-.76,.76)
				if j>=3*24:frame[j].z=maxf(frame[j].z,-.17)
			arr[Mesh.ARRAY_VERTEX]=frame
		if kind=="tea":
			# Fit the five shelves between the stiles, behind their front edges.
			# The full-height backing also stops at the inside of each stile.
			var timber: PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			# Eight boards, each with four vertices per face. The bake checks
			# the source order (shelves, two stiles, back) and extents.
			for j in 8*24:
				if j>=5*24 and j<7*24:continue
				var v=timber[j]
				v.x=clampf(v.x,-.57,.57)
				if j<5*24:v.z=clampf(v.z,-.18,.143)
				timber[j]=v
			arr[Mesh.ARRAY_VERTEX]=timber
		var idx=arr[Mesh.ARRAY_INDEX]
		var kept=PackedInt32Array()
		for i in range(0,idx.size(),3):
			var k=idx[i]
			var p=arr[Mesh.ARRAY_VERTEX][k]
			if kind=="basket":
				var points=arr[Mesh.ARRAY_VERTEX]
				var top=maxf(p.y,maxf(points[idx[i+1]].y,points[idx[i+2]].y))
				p.y=top
			if _keep(kind,p,roundi(arr[Mesh.ARRAY_TEX_UV2][k].x)):
				kept.append(idx[i])
				kept.append(idx[i+1])
				kept.append(idx[i+2])
		assert(not kept.is_empty())
		arr[Mesh.ARRAY_INDEX]=kept
		base.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,[],{},source.surface_get_format(s))
		base.surface_set_material(s,source.surface_get_material(s))
	base.custom_aabb=source.get_aabb()
	retained[key]=base
	return base

# Gather the fabric at the rail and carry its folds through both the
# stitched band and a turned lower hem. Scale remains set by the window.
func _gather():
	if curtain:return curtain
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profile=[0.,.012,.036,.13,.38,.71,.79,.8,.81,.94,.98,.996,1.]
	var steps=profile.size()
	for i in 81:
		var u=i/80.
		for y in profile:
			var phase=8.*PI*u+.38*y*sin(7.*u)+.23*sin(u*10.)
			var lift=.008*y*y*(1.+sin(phase))
			var depth=(.013*sin(phase)+.002*sin(2.*phase))*(.8+.2*y)+.005*y+.024*smoothstep(0.,.10,y)
			if y in [.012,.8,.996]:depth+=.003
			st.set_uv(Vector2(u,y))
			st.add_vertex(Vector3((u-.5)*(.9+.1*y),-y+lift,depth))
	for i in 80:
		for j in steps-1:
			var k=i*steps+j
			for off in [0,steps,1,1,steps,steps+1]:st.add_index(k+off)
	st.generate_normals()
	curtain=st.commit()
	return curtain

# The headboard passes under several windows. Stop both halves of the
# curtain at the same height, just above the post caps or the worktop.
func _hem(house: Node3D, rail: Node3D):
	var drop=rail.get_child(1).scale.y
	for part in house.get_children():
		if not part.has_meta("station_source"):continue
		var key:String=part.get_meta("station_source")
		var rim:AABB
		if key.begins_with("双人床_"):
			rim=AABB(Vector3(-.79,0,-1.04),Vector3(1.58,1.145,.155))
		elif key=="工作台_iron@叶":
			rim=AABB(Vector3(-.9,0,-.42),Vector3(1.8,1.10,.73))
		else:continue
		if part.position.y>rail.position.y:continue
		for i in range(1,rail.get_child_count()):
			var cloth=rail.get_child(i)
			var extent=(part.transform.affine_inverse()*rail.transform*cloth.transform)*cloth.mesh.get_aabb()
			if rim.grow(.028).intersects(extent):
				drop=minf(drop,rail.position.y-part.position.y-rim.end.y-.034)
	if drop>.1:
		for i in range(1,rail.get_child_count()):rail.get_child(i).scale.y=drop

# Local millimetres measured against the installed wall lining, never
# against map coordinates. Each record refers to a fixture in the plan;
# skip it if the source list changes. Only the selected shop is affected.
const CLEARANCES={
	"17655":[[0,"柜台_copper",-76,36],[1,"坐垫地台_A",-34,34]],
	"17654":[[0,"柜台_bread",-76,36],[1,"大烤炉_C",43,36],[2,"面包斜架_C",36,36]],
	"17653":[[0,"柜台_fruit",0,36],[1,"菜箱斜架_B",0,36],[2,"木箱_B",-33,0],[3,"木箱_B",33,0]],
	"17652":[[0,"柜台_iron",0,36],[1,"工作台_herb",0,36],[2,"工具墙_A",0,34],[3,"货架_iron",0,36],[4,"木长凳_A",-34,34]],
	"17651":[[0,"柜台_flower",0,36],[2,"花桶台阶_C",-36,91],[3,"花桶台阶_C",0,91],[4,"工作台_books",0,36],[9,"柴堆_C",0,246]],
	"17657":[[0,"柜台_cloth",48,0],[8,"柴堆_C",0,246]],
	"17656":[[0,"柜台_fruit",76,36],[1,"菜箱斜架_B",36,36],[2,"菜箱斜架_B",0,36],[3,"菜箱斜架_B",0,36],[4,"木箱_B",0,38],[9,"柴堆_B",0,246]],
	"17448":[[0,"面摊吧台_A",56,36],[2,"蒸笼台_A",46,36],[3,"货架_home",0,36]],
	"17449":[[0,"柜台_cloth",0,36],[2,"工作台_home",36,36],[4,"货架_cloth",36,36],[5,"木长凳_B",0,34],[10,"碗柜_B",57,0],[11,"瓷砖炉小_B",29,0]],
	"17450":[[4,"工作台_herb",-12,0]],
	"17451":[[7,"马桶_A",-27,0]],
	"17452":[[0,"柜台_fruit",76,36],[1,"菜箱斜架_B",36,36],[2,"菜箱斜架_B",0,36],[3,"菜箱斜架_B",-36,36],[4,"木箱_B",25,38]]
}

static func fit_lining(id:String, rows:Array):
	for shift in CLEARANCES.get(id,[]):
		if shift[0]>=rows.size():continue
		var row:Array=rows[shift[0]]
		if row[0]!=shift[1]+"@叶" or row[2]!=0.:continue
		var offset=Basis(Vector3.UP,row[4])*Vector3(shift[2],0,shift[3])*.001
		row[1]+=offset.x
		row[3]+=offset.z

# Both side rails originally extended through the posts and shared their
# outside face. Trim the rails to the mortises in this shop's loom only.
func _weaver_frame(source: ArrayMesh) -> ArrayMesh:
	if retained.has("weaverFrame"):return retained["weaverFrame"]
	if source.get_surface_count()!=1 or source.surface_get_array_len(0)!=1020:return source
	var arr=_arrays(source,0)
	var wood:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
	for j in 192:
		if j%96>=48:wood[j].z=clampf(wood[j].z,-.505,.265)
	arr[Mesh.ARRAY_VERTEX]=wood
	var result=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,[],{},source.surface_get_format(0))
	result.surface_set_material(0,source.surface_get_material(0))
	retained["weaverFrame"]=result
	return result

func polish(house: Node3D, id: String):
	if id not in STREET:return
	var seen_crate=false
	var rack_index=0
	for node in house.get_children():
		if node is Node3D and node.position.y>3. and node.get_child_count()>=2 and node.get_child(0) is MeshInstance3D and node.get_child(0).mesh is CylinderMesh:
			for i in range(1,node.get_child_count()):
				var cloth=node.get_child(i)
				if cloth.material_override is ShaderMaterial and cloth.material_override.get_shader_parameter("mode")==4:
					cloth.mesh=_gather()
					cloth.material_override.set_shader_parameter("sewn",true)
			_hem(house,node)
		if GOODS.has(id) and node is MeshInstance3D and is_zero_approx(node.position.y) and node.mesh is ArrayMesh and node.mesh.get_surface_count()>0:
			if id=="17449" and node.get_meta("station_source","")=="织布机_B@叶":
				node.mesh=_weaver_frame(node.mesh)
				continue
			var product=GOODS[id].get(node.mesh.surface_get_array_len(0),"")
			if product=="cabinet" and node.get_meta("station_source","")!="药柜墙_A@叶":continue
			if product=="oven" and node.get_meta("station_source","")!="大烤炉_C@叶":continue
			if product!="" and not node.has_node("Goods_"+product):
				var uv=_arrays(node.mesh,0)[Mesh.ARRAY_TEX_UV2]
				if uv and roundi(uv[0].x) in KEEP[product]:
					if product=="tea":
						# The survey references bare walls. Allow for both 29.5 mm
						# dado caps and the finished floor in this corner.
						node.position+=node.transform.basis*Vector3(.037,.002,.037)
					if product=="crateA":
						if seen_crate:product="crateB"
						seen_crate=true
						# Clear the projecting wall lining behind the two boxes.
						if id=="17653":node.position+=node.transform.basis.z*.045
						node.mesh=_piece(product)
						node.material_override=_finish("goods")
						continue
					node.mesh=_base(product,product,node.mesh)
					var goods=MeshInstance3D.new()
					goods.name="Goods_"+product
					if product in ["produce52","produce56"]:
						goods.mesh=_piece(product+str(rack_index))
						rack_index+=1
					else:goods.mesh=_piece(product)
					goods.material_override=_finish("goods")
					node.add_child(goods)
		if not node.has_meta("station_source") or node.position.y<3.:continue
		var key:String=node.get_meta("station_source")
		var kind=""
		if key.begins_with("挂衣钩和鞋_"):kind="coats"
		elif key.begins_with("瓷砖炉_"):kind="stove"
		elif key=="秋千椅_C@叶":kind="swing"
		elif key.begins_with("双人床_"):kind="quilt"
		elif key=="工作台_iron@叶":kind="bench"
		elif key=="猫窝_B@叶":kind="basket"
		elif key=="花草台_A@叶":kind="plants"
		elif key in ["花架_A@叶","花架_B@叶"]:kind="shelf"
		else:continue
		node.mesh=_base(key,kind,node.mesh)
		var detail=MeshInstance3D.new()
		detail.name="Station_"+kind
		detail.mesh=_piece(kind)
		detail.material_override=_finish(kind+key.get_slice("_",1).left(1))
		node.add_child(detail)
	# Apply after goods, the loom and the upper-storey furniture switch meshes.
	for node in house.get_children():
		if node is MeshInstance3D and node.has_meta("station_source"):
			_board_finish(node)


func _board_finish(node:MeshInstance3D):
	if not node.mesh:return
	for index in node.mesh.get_surface_count():
		var base=node.get_active_material(index)
		if not base is ShaderMaterial or not base.shader:continue
		if not board_paints.has(base):
			# Both the solid shader and its transparent variant have this flag.
			# Skip the dedicated goods shader and other replacement surfaces.
			var supported=false
			for entry in base.shader.get_shader_uniform_list():
				if entry.name=="station_boards":
					supported=true
					break
			if not supported:continue
			if base.get_shader_parameter("station_boards"):continue
			var finish=base.duplicate(false)
			finish.set_shader_parameter("station_boards",true)
			board_paints[base]=finish
		if node.material_override:
			node.material_override=board_paints[base]
			break
		node.set_surface_override_material(index,board_paints[base])

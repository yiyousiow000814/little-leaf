extends RefCounted
## Instances of the exact town generators. Only the glass gets a clock shader.
## The old building and traffic packets continue to own their posts and caps.
const LIBRARY := "res://terrain/places/lamp_meshes.bin"
const CELL := 96.0
const REACH := 181.0 # quality: ok light transition at 150m and unchanged contact across settings
const VILLAGES := ["wheat","luoyu","qiaotou","dongcha","huwei","dukou","nanmai"]
const REGION := {
	"breeze":"热带岛屿","kiln":"红岩村","snow":"雪山村庄","tea":"茶坡","moss":"茶坡",
	"lantern":"南灯村","coconut":"椰影岛","cherry":"樱花小镇","maple":"枫林城",
	"crane":"白鹤城","oldcity":"旧城区","canopy":"森林小镇"
}

var host: Node3D
var templates := {}
var cells := {}
var live := {}
var street_models := {}
# #740 street asset transition, independent of the light pool and collider.
const CLOSE := 25.0
const LEAVE := 27.0
var paint: ShaderMaterial
var glass: ShaderMaterial

static func recipe(row: Array) -> String:
	var slug: String = row[6]
	if slug=="shell":return "eave" if float(row[8])-float(row[1])<2.3 else "island"
	match int(row[3]):
		1:
			if slug in ["maple","crane","onsen"]:return "bank"
			if slug in VILLAGES:return "dock"
			return "pendant"
		2:return "gaslamp/雪山村庄" if slug=="snow" else "gaslamp/旧城区"
		3:return "glowlamp/云端城市"
	if slug in VILLAGES or slug=="outland":return "village"
	if slug in ["leaf","oasis","coast"]:return slug
	return "lamp/"+REGION.get(slug,"星川")

static func section(data: PackedByteArray,p: int,n: int) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = data.slice(p,p+36*n).to_vector3_array()
	a[Mesh.ARRAY_NORMAL] = data.slice(p+36*n,p+72*n).to_vector3_array()
	a[Mesh.ARRAY_COLOR] = data.slice(p+72*n,p+120*n).to_color_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	return mesh

func read_library():
	var f := FileAccess.open(LIBRARY,FileAccess.READ)
	var count := f.get_32()
	var length := f.get_32()
	var index: Dictionary = JSON.parse_string(f.get_buffer(count).get_string_from_utf8())
	var data := f.get_buffer(f.get_length()-f.get_position()).decompress(length,FileAccess.COMPRESSION_DEFLATE)
	f.close()
	var pos := 0
	for key in index:
		var spec: Array = index[key]
		var parts := []
		for slot in 2:
			var n := int(spec[slot])
			parts.append(section(data,pos,n) if n else null)
			pos+=n*120
		templates[key] = parts
	assert(pos==data.size())

func build(parent,rows: Dictionary):
	host=parent
	glass=parent.lens_mat
	paint=preload("res://town/shell_paint.gd").make(Color(.565,.565,.575),.87)
	read_library()
	var missing := {}
	for id in rows.get("missing",[]):missing[int(id)]=true
	var variants: Dictionary=rows.get("variants",{})
	var wall: Dictionary=rows.get("wall",{})
	var wear: Dictionary=rows.get("wear",{})
	var i := 0
	for row in rows["new"]+rows["old"]:
		var id := int(row[10])
		var mount: Array=wall.get(str(id),[])
		var full: bool = not mount.is_empty() or i<rows["new"].size() or missing.has(id)
		var state: String = wear.get(str(id),"")
		var style: Array=host.styles.get(id,[]) if host.get("styles")!=null else []
		if not style.is_empty():full=true
		# A broken, unlit legacy lantern keeps the original empty/dark glass.
		if full or state!="out":
			var cell:=Vector2i(floori(row[0]/CELL),floori(row[2]/CELL))
			if not cells.has(cell):cells[cell]=[]
			var strength:=0. if state=="out" else (.55 if state.begins_with("weak") else 1.)
			if id in [156,157,158,159,233]:strength*=.36
			var model: String=variants.get(str(id),recipe(row))
			if not mount.is_empty():model="wall:"+model
			if mount.size()==6:model+=":"+str(id)
			cells[cell].append([row,model,full,Color(float((i*31)%101)/100.,strength,0.),mount,style,i])
		i+=1

static func contact(body: StaticBody3D,key: String,frame: Transform3D,scale: float):
	var collision := CollisionShape3D.new()
	var pillar := CylinderShape3D.new()
	var radial:=.105
	if key=="pendant":radial=.049
	elif key=="dock":radial=.07
	elif key=="bank":radial=.114
	elif key=="leaf" or key=="oasis":radial=.14
	if key=="petal":radial=.21
	if key=="oasis_wind":
		# B20 sandstone base measures 0.46 m wide and 0.50 m high.
		for band in [Vector3(0.,.20,.23),Vector3(.20,.50,.185)]:
			var lower:=CollisionShape3D.new()
			var foot:=CylinderShape3D.new()
			foot.radius=band.z
			foot.height=band.y-band.x
			lower.shape=foot
			lower.transform=frame.translated_local(Vector3.UP*((band.x+band.y)*.5))
			body.add_child(lower)
		radial=.072
	if key=="bud":
		# Hexagonal base of radius .245, narrow stem above the first 40 cm.
		var base:=CollisionShape3D.new()
		var foot:=CylinderShape3D.new()
		foot.radius=.245
		foot.height=.40
		base.shape=foot
		base.position=frame*Vector3.UP*.20
		body.add_child(base)
		radial=.177
	if key=="leaf_blade":
		# The two leaves open along local Z. Bound the actual silhouette in
		# three height bands so a pedestrian can pass beside the thin edge.
		for band in [Vector4(.2,1.,.168,.336),Vector4(1.,1.8,.192,.518),Vector4(1.8,2.2,.208,.606)]:
			var band_node:=CollisionShape3D.new()
			var box:=BoxShape3D.new()
			box.size=Vector3(band.z,band.y-band.x,band.w)
			band_node.shape=box
			band_node.transform=frame.translated_local(Vector3.UP*((band.x+band.y)*.5))
			body.add_child(band_node)
		radial=.17
	pillar.radius=radial*scale
	pillar.height=1.70 if key=="oasis_wind" else (.2 if key=="leaf_blade" else 2.1*scale)
	collision.shape=pillar
	collision.position=frame*Vector3(-.317 if key=="pendant" else 0.,1.35 if key=="oasis_wind" else (.1 if key=="leaf_blade" else 1.),0.)
	body.add_child(collision)

func create(cell: Vector2i):
	var root := Node3D.new()
	root.position=Vector3(cell.x*CELL,0.,cell.y*CELL)
	var batches := {}
	var body: StaticBody3D
	for record in cells[cell]:
		var row: Array=record[0]
		var key: String=record[1]
		var full: bool=record[2]
		# The old exporters ignored the map scale except for the lanterns.
		var scale:=float(row[5]) if full or key in ["bank","pendant"] else 1.
		var mount: Array = record[4]
		var style: Array=record[5]
		if not style.is_empty():
			# The art is in metres. Do not inherit any old post scale, tilt,
			# glass, or additional light position from the traffic packet.
			var position:Vector3 = host.feet[int(record[6])]
			if not mount.is_empty():position=Vector3(mount[0],mount[1],mount[2])
			var pose: Transform3D=host.models.pose(position-root.position,style[1])
			var fixture: MultiMeshInstance3D=host.models.batch(root,style[0],[pose],[record[3]],true)
			if not street_models.has(cell):street_models[cell]=[]
			street_models[cell].append([position,fixture,style[0],false])
			if not mount.is_empty():continue
			if not body:
				body=StaticBody3D.new()
				body.collision_layer=16
				body.collision_mask=0
				root.add_child(body)
			var shape:="petal" if style[0].begins_with("小叶镇_大街_") else ("leaf_blade" if style[0].begins_with("星川_步行街_") else "post")
			if style[0].begins_with("灯河港_街上_"):shape="bud"
			if preload("res://terrain/places/b20_selection.gd").is_v3(style[0]):shape="oasis_wind"
			contact(body,shape,pose,1.)
			continue
		var angle := float(row[4]) if mount.is_empty() else float(mount[3])
		var axes:=Basis(Vector3.UP,-angle).scaled(Vector3.ONE*scale)
		var foot:=Vector3(row[0],row[1],row[2])-root.position
		var center:=Vector3(row[7],row[8],row[9])-root.position
		if full:
			var frame:=Transform3D(axes,foot)
			if mount.is_empty():
				if not body:
					body=StaticBody3D.new()
					body.collision_layer=16
					body.collision_mask=0
					root.add_child(body)
				contact(body,key,frame,scale)
			else:
				# No post, invisible obstacle or duplicate old head at wall sites.
				frame.origin=Vector3(mount[0],mount[1],mount[2])-root.position
			var post: Mesh=templates[key][0]
			if not batches.has(post):batches[post]=[]
			batches[post].append([frame])
		else:
			# Adhere to the existing mesh, including maintenance crew adjustments.
			# Stand the luminous side skin ~7 mm proud; tuck its top under the cap
			# so that no triangle is coplanar with the opaque legacy pane.
			var normal:=center-foot-Vector3.UP*.19
			if key.begins_with("lamp/") or key=="coast" or key.begins_with("gaslamp/"):
				# Round-off between the decimetre survey and the cm mesh can
				# account for sqrt(2)*.05 m. Only tilt beyond that bound.
				if normal.y>2. and Vector2(normal.x,normal.z).length()>.071:
					# The tilted coastal lamp is built in the local
					# bearing of the shore rather than the map symbol.
					if key=="coast":axes=Basis(Vector3.UP,-atan2(normal.z,normal.x))
					axes=Basis(Quaternion(Vector3.UP,normal.normalized()))*axes
					if key=="coast":center-=axes.y*.007 # lean pivot is +.088 instead of +.081
			var stretch:=Vector3(1.036,.973,1.036)
			if key in ["pendant","workshop"] or key.begins_with("glowlamp/"):stretch.y=1.026
			axes=axes*Basis.from_scale(stretch)
		var lens: Mesh=templates[key][1]
		if not batches.has(lens):batches[lens]=[]
		batches[lens].append([Transform3D(axes,center),record[3]])
	for mesh in batches:
		var poses: Array=batches[mesh]
		var lit: bool=poses[0].size()==2
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_custom_data=lit
		mm.mesh=mesh
		mm.instance_count=poses.size()
		for i in poses.size():
			mm.set_instance_transform(i,poses[i][0])
			if lit:mm.set_instance_custom_data(i,poses[i][1])
		var node:=MultiMeshInstance3D.new()
		node.multimesh=mm
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.material_override=glass if lit else paint
		root.add_child(node)
	host.add_child(root)
	live[cell]=root

func tick(eye: Vector3):
	var p:=Vector2(eye.x,eye.z)
	var here:=Vector2i((p/CELL).floor())
	for key in live.keys():
		var low:=Vector2(key)*CELL
		if p.distance_squared_to(p.clamp(low,low+Vector2.ONE*CELL))>pow(REACH+25.,2):
			live[key].queue_free()
			live.erase(key)
			street_models.erase(key)
	for x in range(here.x-2,here.x+3):
		for y in range(here.y-2,here.y+3):
			var cell:=Vector2i(x,y)
			if not cells.has(cell) or live.has(cell):continue
			var low:=Vector2(cell)*CELL
			if p.distance_squared_to(p.clamp(low,low+Vector2.ONE*CELL))<=REACH*REACH:create(cell)


# Keep the same instance, halo, and physics shape while crossing the seam.
func refine(eye: Vector3):
	for cell in street_models:
		for entry in street_models[cell]:
			var limit:float=LEAVE if entry[3] else CLOSE
			var detailed:=eye.distance_squared_to(entry[0]) < limit*limit
			if detailed==entry[3]:continue
			entry[1].multimesh.mesh=host.models.mesh(entry[2],not detailed)
			entry[3]=detailed

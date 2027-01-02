extends RefCounted
## New models share the car shader. Keep each old traffic page in place:
## masking just the recorded faces preserves bus shelters, lamps and ploughs.
const MASK="town/snowgate/town_traffic00.bin"
const COLOURS={"car":"648fa7","car2":"c86943","car_y":"dba23e","car_g":"527862","car_v":"9a6483","car_b":"486d94","car_w":"e7dfca","car_r":"bc493b"}
var rows=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/snowgate_cars.json"))
var ranges={}
var cache={}
var node:Node3D
func _init():
	var styles=preload("res://terrain/places/lamp_styles.gd").active_ids()
	var removed={}
	if styles.has(13168):
		for file in ["lamp_shifts","lamp_shifts_styles"]:
			var changes=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/"+file+".json"))[MASK]
			for offset in changes:
				removed.get_or_add(int(offset),[]).append_array(changes[offset][1])
	for row in rows:
		for span in row[7]:
			var key=int(span[0])
			if not ranges.has(key):ranges[key]=[]
			var delta:=0
			for cut in removed.get(key,[]):
				if cut[0]+cut[1]<=span[1]:delta+=int(cut[1])
			ranges[key].append([int(span[1])-delta,int(span[2])-delta])
	for key in ranges:ranges[key].sort_custom(func(a,b):return a[0]<b[0])

func trim(key:int,geo:Array):
	if not ranges.has(key):return
	for j in 3:
		var stride:=48 if j==2 else 36
		var a:PackedByteArray=geo[j]
		var b=PackedByteArray()
		var at:=0
		for span in ranges[key]:
			b.append_array(a.slice(at,span[0]*stride))
			at=span[1]*stride
		b.append_array(a.slice(at))
		geo[j]=b

func model(kind:String,summer:=false)->ArrayMesh:
	var key=kind+("_summer" if summer else "")
	if cache.has(key):return cache[key]
	var source="b_pass" if kind=="van" else ("g_dun" if kind=="car2" else "car_dun")
	var f=FileAccess.open("res://terrain/leafcar/"+source+".bin",FileAccess.READ)
	var length=f.get_32()
	var bytes=f.get_buffer(f.get_length()-4).decompress(length,FileAccess.COMPRESSION_DEFLATE)
	var count=bytes.decode_u32(0)
	var arr=[]
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX]=bytes.slice(8,8+count*12).to_vector3_array()
	arr[Mesh.ARRAY_NORMAL]=bytes.slice(8+count*12,8+count*24).to_vector3_array()
	var colors=bytes.slice(8+count*24,8+count*40).to_color_array()
	var uv=bytes.slice(8+count*40,8+count*48).to_vector2_array()
	var tint=Color(COLOURS.get(kind,"a94837")).srgb_to_linear()
	for i in count:
		if uv[i].y>.5:
			colors[i]=tint
			uv[i].y=0.
	arr[Mesh.ARRAY_COLOR]=colors
	arr[Mesh.ARRAY_TEX_UV]=uv
	arr[Mesh.ARRAY_INDEX]=bytes.slice(8+count*48).to_int32_array()
	# Silver winter chain is a separate authored component on car_dun.
	if summer and source in ["car_dun","g_dun"]:
		var chain = [23597,14730,17891] if source=="car_dun" else [17395,12852,14829]
		assert(count==chain[0])
		var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
		var dry:=PackedInt32Array()
		for i in range(0,ids.size(),3):
			if ids[i]>=chain[1] and ids[i]<chain[2]:continue
			dry.append(ids[i])
			dry.append(ids[i+1])
			dry.append(ids[i+2])
		arr[Mesh.ARRAY_INDEX]=dry
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	var finish=ShaderMaterial.new()
	finish.shader=preload("res://terrain/leafcar/finish.gdshader")
	finish.set_shader_parameter("mud_a",0.)
	mesh.surface_set_material(0,finish)
	cache[key]=mesh
	return mesh

func focus(parent:Node3D,eye:Vector3):
	var distance=eye.distance_to(eye.clamp(Vector3(6580,10,1120),Vector3(7000,55,1340)))
	if node:
		if distance>465.:
			node.queue_free()
			node=null
		return
	if distance>425.:return
	node=Node3D.new()
	node.name="SnowgateParking"
	parent.add_child(node)
	preload("res://terrain/places/snow_court.gd").mount(node)
	add_cars(node,rows,false,parent.fleet)

func add_cars(parent:Node3D,vehicles:Array,summer:=false,fleet=null):
	for row in vehicles:
		var car:MeshInstance3D
		var up=Vector3(-row[5],1.,-row[6]).normalized()
		var orient=Basis(Quaternion(Vector3.UP,up))*Basis(Vector3.UP,-PI*.5-row[4])
		var pose=Transform3D(orient,Vector3(row[1],row[2]-.003,row[3]))
		if fleet and not summer and row[0] in ["car2","van"]:
			var code="g_dun" if row[0]=="car2" else "b_pass"
			car=fleet.mount(parent,code,pose,absi(hash(pose.origin))%10000)
		else:
			car=MeshInstance3D.new()
			car.mesh=model(row[0],summer)
			car.transform=pose
			parent.add_child(car)
		# Parked buses need the same walkable aisle and sliding doors as street buses.
		if car.has_meta("passenger_seats"):
			car.add_to_group("snowgate_shuttles")
			continue
		var body=StaticBody3D.new()
		body.collision_layer=16
		body.collision_mask=0
		var shape=CollisionShape3D.new()
		shape.shape=BoxShape3D.new()
		shape.shape.size=car.mesh.get_aabb().size*Vector3(.9,.95,.96)
		shape.position=car.mesh.get_aabb().get_center()
		body.add_child(shape)
		car.add_child(body)

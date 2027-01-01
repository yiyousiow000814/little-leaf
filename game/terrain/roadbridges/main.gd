extends "res://terrain/stream_quality.gd"
## Country-scale road structures. No scene lighting, origin shift or camera ownership.
const BASE := "res://terrain/roadbridges/"
var chunks:Array=[]
var loaded:Dictionary={}
var west_stone=ShaderMaterial.new()
var material=StandardMaterial3D.new()
var highway:=ShaderMaterial.new()
var cache:Dictionary={}
var pattern=PackedInt32Array()

func _ready():
	west_stone.shader=preload("res://terrain/roadbridges/west22.gdshader")
	highway.shader=preload("res://terrain/tunnels/highway.gdshader")
	material.vertex_color_use_as_albedo=true
	material.vertex_color_is_srgb=true
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	material.roughness=.92
	var index=JSON.parse_string(FileAccess.get_file_as_string(BASE+"index.json"))
	index.append_array(JSON.parse_string(FileAccess.get_file_as_string(BASE+"west22.json")))
	for row in index:
		var low=Vector3(row[5],row[6],row[7])
		var high=Vector3(row[8],row[9],row[10])
		chunks.append([row,low,high])

func _stream(eye:Vector3):
	var air=flight_radius()
	for i in chunks.size():
		var chunk=chunks[i]
		var offset=eye.clamp(chunk[1],chunk[2])-eye
		var delta=0. if air>0. and Vector2(offset.x,offset.z).length()<air else offset.length_squared()
		# Keep complete bridge groups; a single camera can see both banks.
		var radius=horizon_scale * (3400. if not chunk[0][0].begins_with("路") else 1350.)
		if not loaded.has(i):
			if delta>radius*radius:continue
			var instance=decode(chunk[0])
			if not instance:continue
			add_child(instance)
			loaded[i]=instance
		elif delta>(radius+220.*horizon_scale)*(radius+220.*horizon_scale):
			loaded[i].queue_free()
			loaded.erase(i)
			continue
		var current=loaded[i]
		if delta<165.*165. and not current.has_meta("collision"):
			current.create_trimesh_collision()
			if current.get_child(-1) is StaticBody3D:
				current.set_meta("collision",current.get_child(-1))
				current.get_child(-1).get_child(0).shape.backface_collision=true
		elif delta>245.*245. and current.has_meta("collision"):
			current.get_meta("collision").queue_free()
			current.remove_meta("collision")

func decode(row):
	var shard=int(row[1])
	if not cache.has(shard):
		cache[shard]=FileAccess.open(BASE+"spans%02d.bin"%shard,FileAccess.READ)
	var f=cache[shard]
	f.seek(int(row[2]))
	var b=f.get_buffer(int(row[3])).decompress(int(row[4]),FileAccess.COMPRESSION_DEFLATE)
	if b.size()!=int(row[4]):
		push_error("Road geometry size mismatch "+row[0])
		return null
	var n=b.decode_u32(0)*4
	var data=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=b.slice(4,4+12*n).to_vector3_array()
	data[Mesh.ARRAY_NORMAL]=b.slice(4+12*n,4+24*n).to_vector3_array()
	data[Mesh.ARRAY_COLOR]=b.slice(4+24*n).to_color_array()
	var start=pattern.size()/6*4
	if n>start:pattern.resize(n*3/2)
	for j in range(start,n,4):
		var k=j*3/2
		pattern[k]=j
		pattern[k+1]=j+1
		pattern[k+2]=j+2
		pattern[k+3]=j
		pattern[k+4]=j+2
		pattern[k+5]=j+3
	data[Mesh.ARRAY_INDEX]=pattern.slice(0,n*3/2)
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	var item=MeshInstance3D.new()
	item.mesh=mesh
	item.name=row[0]
	item.material_override=west_stone if shard==822 else (highway if row[0].begins_with("S") else material)
	# B41 access spans. Use the adjoining road surface for the deck,
	# preserving both the original concrete and the handrails.
	if row[0] in ["路29","路30"]:
		var joined:=ShaderMaterial.new()
		joined.shader=preload("res://terrain/roadbridges/ring.gdshader")
		item.material_override=joined
	item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	if row[0]=="白帆大桥":
		var marker=MeshInstance3D.new()
		marker.mesh=SphereMesh.new()
		marker.mesh.radius=1.17
		marker.mesh.height=2.31
		marker.position=Vector3(25440.82,137.,8004.32)
		var red=StandardMaterial3D.new()
		red.albedo_color=Color("f12023")
		red.emission_enabled=true
		red.emission=Color("ff2012")
		red.emission_energy_multiplier=3.6
		marker.material_override=red
		item.add_child(marker)
	return item

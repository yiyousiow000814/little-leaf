extends "res://terrain/stream_quality.gd"
## Only the two coves named in #740. Collision uses the same triangles as
## the rendered face, including its overhang, shelf and timber barrier.
const COVES:={
	"oyster":Vector3(16275,0,5679),
	"aurora":Vector3(9693,0,1101)
}
var active:={}
var foam:=ShaderMaterial.new()
var stone:=ShaderMaterial.new()
var timber:=StandardMaterial3D.new()

func _process(_delta):
	if active.is_empty():return
	var ground=get_parent().mats[0]
	for param in ["world_density","world_tint","world_mist","lightdir"]:
		var value=ground.get_shader_parameter(param)
		if value!=null and stone.get_shader_parameter(param)!=value:
			stone.set_shader_parameter(param,value)
			foam.set_shader_parameter(param,value)

func _ready():
	stone.shader=preload("res://terrain/cliffs/stone.gdshader")
	foam.shader=preload("res://terrain/cliffs/foam.gdshader")
	timber.vertex_color_use_as_albedo=true
	timber.vertex_color_is_srgb=true
	timber.roughness=.84

func _read(f:FileAccess,mat:Material,solid:bool,parent:Node3D):
	var size:=f.get_32()
	var bytes:=f.get_buffer(f.get_32())
	if not size:return
	var data:=bytes.decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var n:=size/28
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=data.slice(0,n*12).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL]=data.slice(n*12,n*24).to_vector3_array()
	var colors:=PackedColorArray()
	colors.resize(n)
	for i in n:
		var k:=n*24+i*4
		colors[i]=Color8(data[k],data[k+1],data[k+2],255)
	arrays[Mesh.ARRAY_COLOR]=colors
	var node:=MeshInstance3D.new()
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	node.mesh=mesh
	node.material_override=mat
	parent.add_child(node)
	if not solid:
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		return
	var body:=StaticBody3D.new()
	var shape:=CollisionShape3D.new()
	shape.shape=mesh.create_trimesh_shape()
	shape.shape.backface_collision=true
	body.collision_layer=8
	body.collision_mask=0
	body.add_child(shape)
	node.add_child(body)

func _stream(eye:Vector3):
	for key in COVES:
		var dist:=eye.distance_to(COVES[key])
		var reach:=maxf(345.,650.*horizon_scale)
		if active.has(key):
			if dist>reach+100.:
				active[key].queue_free()
				active.erase(key)
		elif dist<reach:
			var f:=FileAccess.open("res://terrain/cliffs/"+key+".bin",FileAccess.READ)
			var bank:=Node3D.new()
			bank.name=key
			bank.position=COVES[key]
			_read(f,stone,true,bank)
			_read(f,timber,true,bank)
			_read(f,foam,false,bank)
			add_child(bank)
			active[key]=bank

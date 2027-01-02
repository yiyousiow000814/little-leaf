extends RefCounted
## One opaque mesh per shop, including shadow passes. The original collision
## and hanging sign remain independent of camera distance.
const FOLD = preload("res://town/station/shaders/trim_fold.gdshader")
const PATH := "res://town/station/profiles.bin"
const FULL := 20.
const SMALL := 30.
var blocks := {}
var items := []
var scale_now := 0.

func _init():
	var file := FileAccess.open(PATH,FileAccess.READ)
	if not file:return
	while file.get_position()<file.get_length():
		var key := str(file.get_32())
		var count := file.get_32()
		var size := file.get_32()
		blocks[key]=[size,file.get_buffer(count)]

func attach(wall:MeshInstance3D,id:String,shared:Dictionary):
	if not blocks.has(id):return
	var block:Array=blocks[id]
	blocks.erase(id)
	var src:PackedByteArray=block[1].decompress(block[0],FileAccess.COMPRESSION_DEFLATE)
	var original:=wall.mesh
	var n:=src.decode_u32(0)
	if n!=original.surface_get_array_len(0) or src.decode_u32(4)!=original.surface_get_array_index_len(0):
		push_warning("Rebuild the station facade profile for "+id)
		return
	var count:=src.decode_u32(8)
	var indices:=src.decode_u32(12)
	var h:=(n+1023)>>10
	var first:=56+h*4096
	var bytes:=count*12
	var surface:={
		"format":src.decode_u64(32),"primitive":Mesh.PRIMITIVE_TRIANGLES,
		"aabb":original.get_aabb(),"vertex_count":count,
		"uv_scale":Vector4(src.decode_float(40),src.decode_float(44),src.decode_float(48),src.decode_float(52)),
		"index_count":indices,"vertex_data":src.slice(first,first+bytes),
		"attribute_data":src.slice(first+bytes,first+2*bytes),
		"index_data":src.slice(first+2*bytes)}
	var coarse:=ArrayMesh.new()
	coarse.set("_surfaces",[surface])
	var full_mat:ShaderMaterial=wall.material_override
	var small_mat:ShaderMaterial=full_mat.duplicate()
	small_mat.set_shader_parameter("pendant",Vector4i(src.decode_u32(16),src.decode_u32(20),src.decode_u32(24),src.decode_u32(28)))
	shared["coarse"+id]=small_mat
	var morph:=ShaderMaterial.new()
	morph.shader=FOLD
	for key in ["rock","wood","hook_x","pendant"]:
		morph.set_shader_parameter(key,full_mat.get_shader_parameter(key))
	var image:=Image.create_from_data(1024,h,false,Image.FORMAT_RGBA8,src.slice(56,first))
	morph.set_shader_parameter("collapse",ImageTexture.create_from_image(image))
	shared["fold"+id]=morph
	items.append([wall,original,coarse,full_mat,morph,small_mat,0])

func tick(eye:Vector3, quality, delta:=1.):
	var wanted:float=quality.reach("scenery",1.)
	if scale_now==0.:scale_now=wanted
	scale_now=move_toward(scale_now,wanted,delta*1.45)
	var scale:=scale_now
	for entry in items:
		var wall:MeshInstance3D=entry[0]
		if not wall.is_visible_in_tree():continue
		# Nearest point of the entire shop, not a centroid above the street.
		var b:AABB=entry[1].get_aabb()
		var local:=wall.to_local(eye)
		var d:=local.distance_to(local.clamp(b.position,b.end))
		var state:=0 if d<=FULL*scale else (2 if d>=SMALL*scale else 1)
		if state!=entry[6]:
			entry[6]=state
			wall.mesh=entry[2] if state==2 else entry[1]
			wall.material_override=entry[state+3]
		if state==1:
			entry[4].set_shader_parameter("fold",smoothstep(FULL*scale,SMALL*scale,d))

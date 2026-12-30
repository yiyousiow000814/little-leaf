extends RefCounted
## Shared, unscaled street lights from #740, content indexed by style and detail.
## Controls only the fixtures and halo. The world owns the nearest real lights.
const DATA := "res://terrain/petals/models.bin"
const LEAF_HIGH := "小叶镇_大街_高"
const LEAF_LOW := "小叶镇_大街_低"
const STAR_HIGH := "星川_步行街_高"
const STAR_LOW := "星川_步行街_低"
const SURFACE := preload("res://terrain/petals/stuff.gdshader")
const EMITTER := preload("res://terrain/petals/light.gdshader")
const GLASS := preload("res://terrain/petals/glow2.gdshader")
const HALO := preload("res://terrain/petals/halo.gdshader")
var _fixtures := {}
var _materials := {}
var _sources := {}
var _quads := {}

func _init():
	var file := FileAccess.open(DATA,FileAccess.READ)
	var n := file.get_32()
	var size := file.get_32()
	var manifest: Dictionary = JSON.parse_string(file.get_buffer(n).get_string_from_utf8())
	var data := file.get_buffer(file.get_length()-file.get_position()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	file.close()
	var p := 0
	for style in manifest:
		_sources[style]=manifest[style].lights
		_fixtures[style]=[]
		for lod in ["near","far"]:
			var target := ArrayMesh.new()
			for part in manifest[style][lod]:
				var count := int(part[1])
				var faces := int(part[2])
				var a := []
				a.resize(Mesh.ARRAY_MAX)
				a[Mesh.ARRAY_VERTEX]=data.slice(p,p+count*12).to_vector3_array()
				p+=count*12
				a[Mesh.ARRAY_NORMAL]=data.slice(p,p+count*12).to_vector3_array()
				p+=count*12
				a[Mesh.ARRAY_COLOR]=data.slice(p,p+count*16).to_color_array()
				p+=count*16
				a[Mesh.ARRAY_TEX_UV]=data.slice(p,p+count*8).to_vector2_array()
				p+=count*8
				a[Mesh.ARRAY_INDEX]=data.slice(p,p+faces*12).to_int32_array()
				p+=faces*12
				var index := target.get_surface_count()
				target.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
				target.surface_set_name(index,part[0])
				target.surface_set_material(index,_material(part[0]))
			_fixtures[style].append(target)
	assert(p==size)
	for style in [LEAF_HIGH,LEAF_LOW]:
		# Only the halo changes size here. Body and emitter positions in the
		# raised GLBs are already final, including the dimensions of the base.
		var quad := QuadMesh.new()
		var material := _material("halo:"+style)
		material.set_shader_parameter("size",Vector2.ONE*2.2*float(manifest[style].lift[3]))
		quad.material=material
		_quads[style]=quad

func _material(key:String) -> ShaderMaterial:
	if _materials.has(key):return _materials[key]
	var mat := ShaderMaterial.new()
	mat.resource_name=key
	var params := {}
	match key:
		"铁","石","金属":
			mat.shader=SURFACE
			match key:
				"铁":params={kind=1,base=Color("2c5a40"),dark=Color("142c24"),wash=Color("ffe08c"),sky=Color("8fa8e8")}
				"石":params={kind=5,base=Color("a39f9c"),dark=Color("6d6a72"),wash=Color("ffb870"),sky=Color("8f98d8")}
				"金属":params={kind=6,base=Color("b9b2a8"),dark=Color("6c6c78"),wash=Color("ffe6c4"),sky=Color("8fa8e8")}
		"光_芯","光_白":
			mat.shader=EMITTER
			params={hue=Color("ffe9bf"),power=1.9} if key=="光_芯" else {hue=Color("ffe9c6"),power=1.75}
		"光_叶":
			mat.shader=GLASS
			var noise := FastNoiseLite.new()
			noise.frequency=.03
			var image := noise.get_seamless_image(128,128)
			image.generate_mipmaps()
			params={fibre=ImageTexture.create_from_image(image),power=1.}
		"halo:"+LEAF_HIGH,"halo:"+LEAF_LOW:
			mat.shader=HALO
			params={hue=Color("ffd890"),power=.22,size=Vector2.ONE}
		_:assert(false,"Missing material "+key)
	for k in params:mat.set_shader_parameter(k,params[k])
	_materials[key]=mat
	return mat

func set_lit(v:float):
	for mat in _materials.values():mat.set_shader_parameter("manual_lit",clampf(v,0.,1.))

func set_evening(evening:float):
	for mat in _materials.values():
		mat.set_shader_parameter("manual_lit",-1.)
		mat.set_shader_parameter("evening",evening)

func lights(style:String) -> Array:
	return _sources[style]

func mesh(style:String,far_lod:bool=false) -> ArrayMesh:
	return _fixtures[style][int(far_lod)]

static func pose(origin:Vector3,face:float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP,atan2(cos(face),sin(face))),origin)

func _instances(parent:Node3D,model:Mesh,transforms:Array,custom:Array) -> MultiMeshInstance3D:
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	mm.mesh=model
	mm.instance_count=transforms.size()
	for i in transforms.size():
		mm.set_instance_transform(i,transforms[i])
		mm.set_instance_custom_data(i,custom[i] if not custom.is_empty() else Color(.5,1.,0.))
	node.multimesh=mm
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node

func batch(parent:Node3D,style:String,transforms:Array,custom:Array=[],far_lod:bool=false) -> MultiMeshInstance3D:
	assert(custom.is_empty() or custom.size()==transforms.size())
	var group := _instances(parent,mesh(style,far_lod),transforms,custom)
	group.layers=2
	if _quads.has(style):
		var centers := []
		for t in transforms:centers.append(t.translated_local(Vector3(0.,_sources[style][0].p[1],0.)))
		var glow := _instances(group,_quads[style],centers,custom)
		glow.extra_cull_margin=1.5
	return group

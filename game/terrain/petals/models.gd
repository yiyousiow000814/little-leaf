extends RefCounted
## Shared, unscaled street lights from #740, content indexed by style and detail.
## Controls only the fixtures and halo. The world owns the nearest real lights.
const DATA := "res://terrain/petals/models.bin"
const B20_BANK := "res://terrain/petals/b20.bin"
const B20_SELECTION=preload("res://terrain/places/b20_selection.gd")
var _b20_loaded:=false
const LEAF_HIGH := "小叶镇_大街_高"
const LEAF_LOW := "小叶镇_大街_低"
const STAR_HIGH := "星川_步行街_高"
const STAR_LOW := "星川_步行街_低"
const PORT_HIGH := "灯河港_街上_高"
const PORT_LOW := "灯河港_街上_低"
const BUD := preload("res://terrain/petals/glass.gdshader")
const SURFACE := preload("res://terrain/petals/stuff.gdshader")
const EMITTER := preload("res://terrain/petals/v3/light.gdshader")
const HELD_EMITTER := preload("res://terrain/petals/light.gdshader")
const B19_HELD_HIGH := "b19_hold:小村子_路口和村口_高"
const B19_HELD_CRANE_LOW := "b19_hold:白鹤城_大街_低"
const SPROUT := preload("res://terrain/petals/v3/sprout.gdshader")
const HALO := preload("res://terrain/petals/halo.gdshader")
var palette = preload("res://terrain/petals/district/palette.gd").new()
var _fixtures := {}
var _materials := {}
var _sources := {}
var _quads := {}
var _lifts := {}
var _centres := {}
# Compatibility needs an explicit white instance color to keep authored
# COLOR.rgb channels for B19 v3 leaf/glass formulas. Scope to actual shader users.
const B19_COLOR_SHADERS := ["res://terrain/petals/v3/sprout.gdshader", "res://terrain/petals/v3/glow2.gdshader"]
var _b19_vertex_color := {}

func _init():
	_load_bank(DATA)
	_load_bank("res://terrain/petals/village.bin")
	_load_bank("res://terrain/petals/districts.bin")

func ensure_b20():
	if _b20_loaded:return
	_load_bank(B20_BANK)
	_b20_loaded=true

func _load_bank(path:String):
	var district_bank:=path.ends_with("/districts.bin") or path==B20_BANK
	var file := FileAccess.open(path,FileAccess.READ)
	var n := file.get_32()
	var size := file.get_32()
	var manifest: Dictionary = JSON.parse_string(file.get_buffer(n).get_string_from_utf8())
	var data := file.get_buffer(file.get_length()-file.get_position()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	file.close()
	var p := 0
	for style in manifest:
		_sources[style]=manifest[style].lights
		_lifts[style]=manifest[style].lift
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
				var key:String=part[0]
				if style==B19_HELD_HIGH and key=="光_芯":key="b19_hold:光_芯"
				if style in [PORT_HIGH,PORT_LOW]:
					if key=="铁":key="铸铁"
					if key=="光_玻璃":key=style
				if district_bank:
					var token = style + ":" + key
					if not _materials.has(token):
						palette.LIFT = _lifts[style]
						var place = style.trim_prefix(B20_SELECTION.PREFIX).trim_suffix("_高").trim_suffix("_低")
						_materials[token] = palette.stuff(place,key)
					target.surface_set_material(index,_materials[token])
				else:
					target.surface_set_material(index,_material(key))
				var attached: Material = target.surface_get_material(index)
				if attached is ShaderMaterial and attached.shader.resource_path in B19_COLOR_SHADERS:
					_b19_vertex_color[style]=true
			_fixtures[style].append(target)
	assert(p==size)
	if district_bank:
		for style in manifest:
			var halo := QuadMesh.new()
			var bracket = not style.ends_with("_高") and not style.ends_with("_低")
			halo.material = _material("halo:bracket" if bracket else "halo:village")
			var pos = _sources[style][0].p
			_centres[style] = Vector3(pos[0],pos[1],pos[2])
			_quads[style] = halo
		return
	if path!=DATA:
		for style in manifest:
			var halo:=QuadMesh.new()
			halo.material=_material("halo:village")
			_centres[style]=_crown(style,Vector3(0.,2.4,0.))
			_quads[style]=halo
		return
	for style in [LEAF_HIGH,LEAF_LOW,PORT_HIGH,PORT_LOW]:
		# Only the halo changes size here. Body and emitter positions in the
		# raised GLBs are already final, including the dimensions of the base.
		var quad := QuadMesh.new()
		var material := _material("halo:"+style)
		var quay:bool=style in [PORT_HIGH,PORT_LOW]
		var width:=2.6 if quay else 2.2
		material.set_shader_parameter("size",Vector2.ONE*width*float(manifest[style].lift[3]))
		_centres[style]=_crown(style,Vector3.UP*3.72) if quay else Vector3.UP*float(_sources[style][0].p[1])
		quad.material=material
		_quads[style]=quad

# Top-only mapping from the lamp4 generator. Both the foot points of
# the four glass buds and the halo are above the stretched pole segment.
func _crown(style:String, v:Vector3) -> Vector3:
	var lift:Array=_lifts[style]
	assert(v.y>lift[1])
	var pivot:=Vector3.UP*float(lift[1])
	return pivot+Vector3.UP*float(lift[2])+(v-pivot)*float(lift[3])

func _material(key:String) -> ShaderMaterial:
	if _materials.has(key):return _materials[key]
	var mat := ShaderMaterial.new()
	mat.resource_name=key
	var params := {}
	match key:
		"铁","石","金属","铸铁","铜","木","铁钉":
			mat.shader=SURFACE
			match key:
				"木":params={kind=3,base=Color("a07a58"),dark=Color("5e4436"),wash=Color("ffa858"),sky=Color("7f8ad8")}
				"铁钉":params={kind=1,base=Color("3a383c"),dark=Color("1b1a20"),wash=Color("ffbe70"),sky=Color("8f98d8")}
				"铸铁":params={kind=1,base=Color("2f5a5c"),dark=Color("163238"),wash=Color("ffc27a"),sky=Color("7f9ce0")}
				"铜":params={kind=2,base=Color("c79a55"),dark=Color("7a5430"),wash=Color("ffc27a"),sky=Color("b7b0dc")}
				"铁":params={kind=1,base=Color("2c5a40"),dark=Color("142c24"),wash=Color("ffe08c"),sky=Color("8fa8e8")}
				"石":params={kind=5,base=Color("a39f9c"),dark=Color("6d6a72"),wash=Color("ffb870"),sky=Color("8f98d8")}
				"金属":params={kind=6,base=Color("b9b2a8"),dark=Color("6c6c78"),wash=Color("ffe6c4"),sky=Color("8fa8e8")}
		"b19_hold:光_芯":
			mat.shader=HELD_EMITTER
			params={hue=Color("ffe9bf"),power=1.9}
		"光_芯","光_白","光_背":
			mat.shader=EMITTER
			match key:
				"光_芯":params={hue=Color("ffe9bf"),power=1.9}
				"光_白":params={hue=Color("ffe9c6"),power=1.75}
				"光_背":params={hue=Color("ffe9c6"),power=1.1}
		"光_叶":
			mat.shader=SPROUT
			var noise := FastNoiseLite.new()
			noise.frequency=.03
			var image := noise.get_seamless_image(128,128)
			image.generate_mipmaps()
			params={kind=0,fibre=ImageTexture.create_from_image(image),power=1.}
		"光_滴":
			mat.shader=SPROUT
			params={kind=1,fibre=_material("光_叶").get_shader_parameter("fibre")}
		PORT_HIGH,PORT_LOW:
			mat.shader=BUD
			var buds:Array[Vector4]=[]
			for i in 4:
				var t:=TAU*(i-1)/3.+PI/6.
				var v:=Vector3(0.,3.46,0.) if i==0 else Vector3(.43*sin(t),3.20,.43*cos(t))
				var pos:=_crown(key,v)
				buds.append(Vector4(pos.x,pos.y,pos.z,(1.12 if i==0 else .86)*float(_lifts[key][3])))
			params={buds=buds,fibre=_material("光_叶").get_shader_parameter("fibre")}
		"halo:bracket":
			mat.shader=HALO
			params={hue=Color("ffbd79"),power=.15,size=Vector2(.76,.76)}
		"halo:village":
			mat.shader=HALO
			params={hue=Color("ffb868"),power=.24,size=Vector2(1.9,1.9)}
		"halo:"+PORT_HIGH,"halo:"+PORT_LOW:
			mat.shader=HALO
			params={hue=Color("ffb868"),power=.34,size=Vector2.ONE}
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

func _instances(parent:Node3D,model:Mesh,transforms:Array,custom:Array,keep_vertex_color:bool=false) -> MultiMeshInstance3D:
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	# Compatibility needs an explicit white instance color to preserve
	# the B20 mesh COLOR.r light-wash and shaft-gradient channels.
	mm.use_colors=keep_vertex_color
	mm.mesh=model
	mm.instance_count=transforms.size()
	for i in transforms.size():
		mm.set_instance_transform(i,transforms[i])
		if keep_vertex_color:mm.set_instance_color(i,Color.WHITE)
		mm.set_instance_custom_data(i,custom[i] if not custom.is_empty() else Color(.5,1.,0.))
	node.multimesh=mm
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node

func batch(parent:Node3D,style:String,transforms:Array,custom:Array=[],far_lod:bool=false) -> MultiMeshInstance3D:
	assert(custom.is_empty() or custom.size()==transforms.size())
	var group := _instances(parent,mesh(style,far_lod),transforms,custom,B20_SELECTION.is_v3(style) or _b19_vertex_color.has(style))
	group.layers=2
	if _quads.has(style):
		var centers := []
		for t in transforms:centers.append(t.translated_local(_centres[style]))
		var glow := _instances(group,_quads[style],centers,custom)
		glow.extra_cull_margin=1.5
	return group

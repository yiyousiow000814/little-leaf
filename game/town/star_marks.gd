extends Node3D
## One atlas of the original sign masks. Batch by street block for frustum culling.

const SOURCE = "res://town/star/marks.bin"
const INK = """
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D masks : filter_linear_mipmap, repeat_disable;
uniform float hour;
void fragment() {
    vec3 paint = pow(COLOR.rgb,vec3(2.2));
    bool lit = UV2.x<17.5 ? (hour>=17.5 || hour<UV2.x) : (hour>=17.5 && hour<UV2.x);
    float on = lit ? 1. : 0.;
    float energy = on*UV2.y;
    NORMAL = normalize(cross(dFdy(VERTEX),dFdx(VERTEX)));
    if (COLOR.a > .8) {
        float phase = fract(2.*UV.x - 2.*UV.y - TIME*.32);
        ALBEDO = phase < .26 ? vec3(.65,.062,.04) : (phase>.51 && phase<.76 ? vec3(.04,.16,.45) : vec3(.91));
        EMISSION = ALBEDO*energy;
    } else {
        if (texture(masks,UV).a < .45) discard;
        if (COLOR.a > .65) {
            ALBEDO = paint;
            EMISSION = paint*energy;
        } else if (COLOR.a > .4) {
            ALBEDO = mix(paint,vec3(.024,.014,.012),on);
        } else {
            ALBEDO=paint;
            EMISSION=paint*energy*(COLOR.a>.12 ? .8*smoothstep(.88,.99,UV.y*8.-7.) : 1.);
        }
    }
}
"""

var material=ShaderMaterial.new()
var quality
var scene
var lights=[]
var strips={}
var pool=[]
var last_hour=-1.
var last_camera=Vector3.INF

func tile(point: Vector3) -> Vector2i:
	return Vector2i(floori(point.x/32.), floori(point.z/32.))


func open_at(hour:float, end:float) -> bool:
	return (hour>=17.5 or hour<end) if end<17.5 else hour>=17.5 and hour<end


func _settings_changed(keys:Array):
	if "lamps" in keys:
		last_camera=Vector3.INF
		_process(0.)

func _process(_dt):
	var hour:float=scene.sky.hour
	var camera:Vector3=scene.cam.position
	material.set_shader_parameter("hour",hour)
	if int(last_hour*60.)==int(hour*60.) and last_camera.distance_squared_to(camera)<4.:return
	last_camera=camera
	last_hour=hour
	var active=[]
	for row in lights:
		row[0].visible=open_at(hour,row[1])
		if row[0].visible:active.append(row[0])
	# Only a handful of the 1,498 small strip lights are close to the viewer.
	var occupied=0
	var cell=tile(camera)
	for x in range(-1,2):
		for z in range(-1,2):
			for strip in strips.get(cell+Vector2i(x,z),[]):
				if not open_at(hour,strip[2]) or strip[0].distance_squared_to(camera)>32.*32.:continue
				if occupied==pool.size():
					var next=OmniLight3D.new()
					next.light_energy=.6
					next.omni_range=3.
					quality.lamp(next,false)
					add_child(next)
					pool.append(next)
				var light:OmniLight3D=pool[occupied]
				light.position=strip[0]
				light.light_color=strip[1]
				light.visible=true
				active.append(light)
				occupied+=1
	var allowed=ceili(active.size()*quality.amount("lamps"))
	if allowed<active.size():
		active.sort_custom(func(a,b):return a.global_position.distance_squared_to(camera)<b.global_position.distance_squared_to(camera))
		for i in range(allowed,active.size()):active[i].visible=false
	for i in range(occupied,pool.size()):
		pool[i].visible=false


func _ready():
	var town=get_parent()
	scene=town.get_parent() if town.name=="places" else town
	quality=get_node("/root/Quality")
	quality.changed.connect(_settings_changed)
	var fp=FileAccess.open(SOURCE,FileAccess.READ)
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://town/star/marks.json"))
	var atlas=Image.create_empty(2048,2048,false,Image.FORMAT_RGBA8)
	for i in manifest.icons.size():
		var img=Image.new()
		var result=img.load_png_from_buffer(fp.get_buffer(fp.get_32()))
		if result!=OK:
			push_error("Invalid shop icon "+str(manifest.icons[i]))
			return
		img.convert(Image.FORMAT_RGBA8)
		atlas.blit_rect(img,Rect2i(0,0,256,256),Vector2i(i%8,i>>3)*256)
	atlas.fill_rect(Rect2i(1792,1792,256,256),Color.WHITE)
	atlas.generate_mipmaps()
	var food_street=town.name=="places" and scene.get_node_or_null("night")!=null
	for row in manifest.lights:
		var point=Vector3(row[0],row[1],row[2])
		if food_street and preload("res://terrain/night/star_trim.gd").former_light(point):continue
		if not row[5]:
			var cell=tile(point)
			if not strips.has(cell):strips[cell]=[]
			strips[cell].append([point,Color(row[3]),row[4]])
			continue
		var light=OmniLight3D.new()
		light.position=point
		light.light_color=Color(row[3])
		light.light_energy=3.
		light.omni_range=8.
		quality.lamp(light,false)
		light.visible=false
		add_child(light)
		lights.append([light,row[4]])
	material.shader=Shader.new()
	material.shader.code=INK
	material.set_shader_parameter("masks",ImageTexture.create_from_image(atlas))
	for i in int(manifest.chunks):
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=town.block(fp).to_vector3_array()
		a[Mesh.ARRAY_TEX_UV]=town.block(fp).to_vector2_array()
		a[Mesh.ARRAY_COLOR]=town.block(fp).to_color_array()
		a[Mesh.ARRAY_TEX_UV2]=town.block(fp).to_vector2_array()
		if food_street:preload("res://terrain/night/star_trim.gd").prints(i,a)
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		var panel=MeshInstance3D.new()
		panel.mesh=mesh
		panel.material_override=material
		quality.distance(panel,"scenery",0.,155.,18.)
		panel.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(panel)
	assert(fp.get_position()==fp.get_length())
	add_child(preload("res://town/star_plaza.gd").new())

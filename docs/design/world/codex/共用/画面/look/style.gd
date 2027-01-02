extends RefCounted
## One table drives the whole picture. Colours are sRGB, hours are game hours.
const KEYS := {
	# top, mid, rim, cloud lit, cloud shade, sun glow, sunlight, energy, ambient, energy, fog, density, exposure, stars, bloom
	5.0:  ["10204f","2c4580","8a7fa8","9c93bd","4d5590","3a2a38","aac4ff",.35,"5b78d8",.62,"5d6ba6",.0011,1.0,.7,.55],
	7.0:  ["2c69c0","86b6e2","ffdcb4","fff0dc","a8b2dc","b06a3a","ffcf96",1.9,"8494ea",.66,"f0d3bd",.0011,.86,0.,.45],
	9.0:  ["1555bd","4f9fe8","bfe4f7","fffaf0","8fb0ea","57452c","ffe9c4",2.75,"8a9ff2",.74,"b2d9f6",.00085,.80,0.,.34],
	14.0: ["1250b8","4798e6","c0e6f8","fffdf6","92b4ec","4c4030","fff0d2",2.85,"8aa2f2",.74,"b0daf7",.0008,.80,0.,.34],
	16.4: ["2558b0","7faadf","ffe2b8","fff2dc","a7aedb","a0683a","ffd29a",2.6,"7f8cec",.64,"f2d9c4",.0010,.82,0.,.45],
	17.7: ["34489c","a887b8","ffb880","ffd2a4","8a74b4","ff7a3c","ff9d5c",2.3,"8884dc",.66,"e8a99a",.0013,.86,0.,.75],
	18.8: ["18276e","4d4f9f","d98a90","a97fa8","434a8c","5a2a30","8fb0ff",.42,"5f74e0",.66,"6d6aa8",.0014,1.0,.35,.85],
	20.0: ["0b1a4d","1f3a80","4d68a8","5a70ae","263a74","1c2038","9dbcff",.50,"4f6fe0",.58,"405a9c",.0013,1.05,1.,.85],
	24.0: ["081440","182f70","3a5494","5f76b6","253a75","161a30","9dbcff",.50,"4a69da",.54,"344d8c",.0013,1.05,1.,.85],
}
## Each place multiplies the same table, so its own air holds from dawn to night.
## top, mid, rim, cloud lit, cloud shade, sun glow, sunlight, ambient, fog colour,
## then sun energy, ambient energy, fog density, exposure, cloud amount,
## and how far the blue of the shade is calmed towards grey,
## and how far sky and haze lose their colour (sea fog).
const PLACES := {
	"cherry":  [[1.15,1.10,1.0],[1.12,1.05,1.0],[1.12,.97,.97],[1.,.965,.97],[1.16,.98,1.0],[1.1,.9,1.],[1.02,.97,.94],[1.14,.98,1.0],[1.18,.97,.98],.74,1.22,1.5,1.0,.95,.42,0.],
	"snow":    [[.70,.88,.98],[.80,.96,1.05],[.92,.99,1.05],[1.,1.,1.02],[.92,1.0,1.08],[1.,.95,.9],[1.04,.97,.86],[.80,.97,1.08],[.88,.98,1.06],.84,.90,1.25,.88,.8,.42,0.],
	"fogport": [[1.9,1.35,.80],[1.6,1.16,.86],[1.06,1.0,.93],[.96,.97,.95],[1.16,1.06,.88],[.8,.8,.8],[1.02,.97,.88],[1.04,1.10,.90],[1.12,1.02,.90],.72,1.10,5.0,1.0,.55,.45,.42],
	"oldcity": [[1.05,1.02,.95],[1.08,1.03,.95],[1.08,1.0,.88],[1.03,.99,.93],[1.08,.98,.96],[1.3,1.,.8],[1.06,.96,.80],[1.06,.94,.98],[1.12,1.0,.88],1.06,1.02,1.4,.97,1.0,.45,0.],
	"maple":   [[.85,.86,1.0],[.92,.96,1.02],[1.08,.98,.88],[1.02,.98,.92],[1.0,.95,1.02],[1.2,.95,.8],[1.05,.95,.78],[.92,.94,1.04],[1.1,.97,.88],1.0,.98,1.2,.98,.85,.28,0.],
}
var place := ""
var row: Array

func at(hour: float) -> Array:
	var ks := KEYS.keys()
	hour = maxf(hour,ks[0])
	var i := 0
	while i < ks.size()-2 and ks[i+1] <= hour: i += 1
	var t := smoothstep(0.,1.,clampf((hour-ks[i])/(ks[i+1]-ks[i]),0.,1.))
	var out := []
	for k in KEYS[ks[i]].size():
		var a = KEYS[ks[i]][k]; var b = KEYS[ks[i+1]][k]
		out.append(Color(a).lerp(Color(b),t) if a is String else lerpf(a,b,t))
	if PLACES.has(place):
		var f: Array = PLACES[place]
		var cols := [0,1,2,3,4,5,6,8,10]
		for i2 in 9:
			var c: Color = out[cols[i2]]
			var m: Array = f[i2]
			out[cols[i2]] = Color(minf(1.,c.r*m[0]),minf(1.,c.g*m[1]),minf(1.,c.b*m[2]))
		var amb: Color = out[8]
		var grey := amb.get_luminance()*1.12
		out[8] = amb.lerp(Color(grey,grey,grey),f[14])
		for j in [0,1,2,3,4,10]:
			var h: Color = out[j]
			var v := h.get_luminance()
			out[j] = h.lerp(Color(v*.97,v*1.04,v*1.07),f[15])
		out[7] *= f[9]; out[9] *= f[10]; out[11] *= f[11]; out[12] *= f[12]
	return out

## Same shaders, small text changes, so the game keeps one source of truth.
var panes: Array[ShaderMaterial] = []
func glass() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://look/glass.gdshader")
	panes.append(m)
	return m

func adapt(key: String, m: Material):
	if not m is ShaderMaterial: return
	var path: String = m.shader.resource_path
	var code: String = m.shader.code
	if path.ends_with("painted.gdshader"):
		code = code.replace(" ROUGHNESS=1.;\n",""" ROUGHNESS=1.;
 if(finish==0||finish==1||finish==8){
  float up=smoothstep(0.,8.,height_above_sill);
  ALBEDO*=mix(vec3(.90,.88,1.0),vec3(1.05,1.02,.95),up);
  float blot=smoothstep(.44,.62,texture(grain,uv*vec2(1.,.55)/41.).r*.7+.3*texture(grain,uv/9.).r);
  ALBEDO*=mix(vec3(.90,.89,.95),vec3(1.05,1.04,1.0),blot);
  EMISSION+=ALBEDO*vec3(1.,.70,.42)*bounce*(1.-smoothstep(0.,5.5,height_above_sill));
 }
 if(finish==7)ALBEDO*=vec3(1.06,.96,.86);
 if(finish==5||finish==6)EMISSION+=ALBEDO*.42*bounce/.16; // silk lets the sun through
""").replace("uniform float glow;","uniform float glow;\nuniform float bounce=.0;")
	elif path.ends_with("road.gdshader"):
		code = code.replace("color*=1.+.135*band-.247*joint*atten;","""
  vec2 id=floor(t);float k=fract(sin(dot(mod(id,193.),vec2(12.98,78.23)))*4375.5);
  color*=vec3(1.0,.955,.875);
  color*=1.+(.17*(k-.5)+.13*band)*mix(.35,1.,atten)-.34*joint*atten;
  color=mix(color,color*vec3(1.05,.93,.82),step(.80,k)*.6);
  color=mix(color,color*vec3(.86,.92,1.02),step(k,.14)*.5);
  color*=1.-.13*smoothstep(.52,.66,texture(grain,uv/61.).r);""")
		code = code.replace(" ALBEDO=pow("," if(mode==0)color*=vec3(.80,.79,.80);\n ALBEDO=pow(")
	elif path.ends_with("town/ground.gdshader"):
		code = code.replace(" ALBEDO=pow("," c=mix(c,c*vec3(1.0,1.02,.70),smoothstep(.0,.1,c.g-c.b));\n c*=1.-.16*smoothstep(.45,.62,texture(grain,p/33.).r)*smoothstep(.0,.1,c.g-c.b);\n ALBEDO=pow(")
	elif path.ends_with("green.gdshader"):
		code = code.replace(" ALBEDO="," c*=vec3(1.02,1.0,.72);\n ALBEDO=")
	else: return
	var sh := Shader.new()
	sh.code = code
	m.shader = sh

func apply(world, leaves: Array):
	var sky = world.sky
	var k := at(sky.hour)
	row = k
	var phase: float = (sky.hour-6.)*PI/12.
	# East is +x on the map. The present rig has the sun rise at -x.
	var v := Vector3(cos(phase)*.86,sin(phase)*.84,sin(phase)*.44+cos(phase)*.30).normalized()
	var night: bool = v.y < -.02
	var l := -v if night else v
	if night: l = Vector3(.55,.62,.35).normalized()
	sky.sun.visible = true
	sky.moon.visible = false
	sky.sun.look_at(sky.sun.global_position-l,Vector3.UP)
	sky.sun.light_color = k[6]
	sky.sun.light_energy = k[7]
	for m in sky.receivers: m.set_shader_parameter("sun_dir",v)
	var s: ShaderMaterial = sky.sky_mat
	for i in 6: s.set_shader_parameter(["top_col","mid_col","rim_col","lit_col","shade_col","glow_col"][i],k[i])
	s.set_shader_parameter("stars",k[13])
	s.set_shader_parameter("amount",PLACES[place][13] if PLACES.has(place) else 1.)
	var e: Environment = sky.env
	e.ambient_light_color = k[8]
	e.ambient_light_energy = k[9]
	e.fog_light_color = k[10]
	e.fog_light_energy = 1.
	e.fog_sun_scatter = .12
	# From a hill or the air the same haze would hide the town.
	e.fog_density = k[11]*lerpf(1.,.22,smoothstep(25.,150.,world.clearance()))
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = k[12]
	e.glow_enabled = true
	e.glow_intensity = k[14]
	e.glow_strength = 1.05
	e.glow_hdr_threshold = .95
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	e.ssao_radius = 1.2
	e.ssao_intensity = 1.7
	e.adjustment_enabled = true
	e.adjustment_saturation = 1.10
	e.adjustment_contrast = 1.03
	var evening: float = 1.-smoothstep(-.10,.10,v.y)
	for m in panes: m.set_shader_parameter("evening",evening)
	for leaf in leaves:
		leaf.set_shader_parameter("amb",k[8])
		leaf.set_shader_parameter("amb_e",k[9])
	for key in world.mats:
		var m = world.mats[key]
		if m is ShaderMaterial: m.set_shader_parameter("bounce",.16*k[7]/2.8)

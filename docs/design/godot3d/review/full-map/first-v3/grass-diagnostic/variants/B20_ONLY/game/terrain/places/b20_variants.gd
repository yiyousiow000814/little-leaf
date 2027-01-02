extends RefCounted
## Build narrow receiver variants from the actual existing shader. A source
## marker may change independently in a later world/station revision; do not
## replace any material if the exact original operation can no longer be found.
const INCLUDE := "\n#include \"res://terrain/places/b20_receiver.gdshaderinc\"\n"
const SAMPLES := "\n b20_view0=b20_sample(B20_PLACE,b20_origin0,b20_axis0,mat3(VIEW_MATRIX));\n b20_view1=b20_sample(B20_PLACE,b20_origin1,b20_axis1,mat3(VIEW_MATRIX));"
const STATION := "res://terrain/stations/coat.gdshader"
const LAND := "res://terrain/land.gdshader"

static func station(base:Shader,native:bool)->Shader:
	if base.resource_path!=STATION:return null
	# On RD the original shader already receives the native point projector.
	# Keep that path unchanged. GLES alone needs the exact angular mask.
	if native:return null
	var code:=base.code
	var at:="at = VERTEX;"
	var light:="DIFFUSE_LIGHT += (LIGHT_IS_DIRECTIONAL ? sun_over : vec3(1.)) * sun_part(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, 0.);"
	var grain:="a *= mix(vec3(1.), hex_lin(texture(grain_tex, UV).rgb), grained);"
	if not code.contains(at) or not code.contains(light) or not code.contains(grain) or not code.contains("void vertex() {") or not code.contains("void fragment() {"):return null
	# The zero grain weight must not evaluate an absent sampler on GLES.
	# Exactly equivalent for all original grain amounts, only in this variant.
	if not code.contains("if (grained != 0.) "+grain):code=code.replace(grain,"if (grained != 0.) "+grain)
	code=code.replace("void vertex() {",INCLUDE+"\nvarying vec3 b20_station_place;\nvoid vertex() {")
	code=code.replace(at,at+"\n b20_station_place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;")
	code=code.replace("void fragment() {","void fragment() {"+SAMPLES.replace("B20_PLACE","b20_station_place"))
	code=code.replace(light,light.replace("DIFFUSE_LIGHT += ","DIFFUSE_LIGHT += b20_light_gain(b20_light_slot(LIGHT,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL)) * "))
	var sh:=Shader.new()
	sh.code=code
	return sh

static func land(base:Shader,native:bool)->Shader:
	if base.resource_path!=LAND:return null
	var code:=base.code
	# Diagnostic only: inject exact B public lines inside the localized B20 shader.
	if not code.contains("shader_type spatial;\nrender_mode cull_disabled, fog_disabled,ambient_light_disabled,specular_disabled;\n"):return null
	code=code.replace("shader_type spatial;\nrender_mode cull_disabled, fog_disabled,ambient_light_disabled,specular_disabled;\n","shader_type spatial;\nrender_mode cull_disabled, fog_disabled,ambient_light_disabled,specular_disabled;\nvarying vec3 lamp_day;\n")
	if not code.contains(" vec3 value=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));\n"):return null
	code=code.replace(" vec3 value=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));\n"," vec3 value=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));\n lamp_day = layer==0 ? value : vec3(0.);\n")
	if not code.contains(" if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*(world_density<0. || (chart_active && layer==0)?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));\n"):return null
	code=code.replace(" if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*(world_density<0. || (chart_active && layer==0)?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));\n"," if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*(world_density<0. || (chart_active && layer==0)?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));\n else SPECULAR_LIGHT += lamp_day*LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)/PI;\n")
	var source:="vec3 value=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));"
	var direct:="ALBEDO=value*direct;"
	var light:="if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*(world_density<0. || (chart_active && layer==0)?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));"
	var ordinary:="else SPECULAR_LIGHT += lamp_day*LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)/PI;"
	var local_source:=light+"\n "+ordinary
	if not code.contains(source) or not code.contains(direct) or not code.contains(local_source) or not code.contains("void fragment(){"):return null
	# This is installed only on mats[0] (bed). Specialize the pre-existing
	# layer uniform to the same fixed value so the GLES compiler can omit
	# water-only samplers from this ground pass, not change its appearance.
	var layer:="uniform int layer = 0;"
	if not code.contains(layer):return null
	code=code.replace(layer,"const int layer = 0;")
	var pre:=("\n#define B20_NATIVE\n" if native else "")+INCLUDE+"\nvarying vec3 b20_directional;\nvarying vec3 b20_ground_gain;\nvarying vec3 b20_ground_normal;\n"
	code=code.replace("void fragment(){",pre+"void fragment(){"+SAMPLES.replace("B20_PLACE","p"))
	code=code.replace(source,source+"\n vec3 b20_base=max(value,vec3(.001));")
	code=code.replace(direct,"""// Keep the exact original albedo and directional term as the normal
 // path, including every daytime pixel and all non-B20 ground. Godot
 // multiplies DIFFUSE_LIGHT by albedo after light(); scale only the new
 // B20 term back to the physically intended substrate reflectance.
 vec3 b20_old=value*direct;
 ALBEDO=b20_old;
 b20_directional=vec3(1.);
 b20_ground_gain=vec3(0.);
 if(dot(b20_view0.xyz,b20_view0.xyz)>.5 || dot(b20_view1.xyz,b20_view1.xyz)>.5) {
   vec3 b20_old_lin=OUTPUT_IS_SRGB?b20_linear(b20_old):b20_old;
   vec3 b20_base_lin=OUTPUT_IS_SRGB?b20_linear(b20_base):b20_base;
   vec3 b20_replace=vec3(lessThanEqual(b20_old_lin,vec3(.00001)));
   ALBEDO=mix(b20_old,b20_base,b20_replace);
   b20_directional=mix(vec3(1.),b20_old_lin/max(b20_base_lin,vec3(.000001)),b20_replace);
   b20_ground_gain=mix(b20_base_lin/max(b20_old_lin,vec3(.00001)),vec3(1.),b20_replace);
 }
 b20_ground_normal=normalize(mat3(VIEW_MATRIX)*(facet.y<0.?-facet:facet));""")
	# Replace both original authored clauses atomically. A matching B20
	# emitter keeps its projector-correct diffuse term; every other local
	# emitter receives exactly the authored ordinary ground-light term.
	code=code.replace(local_source,light.replace("DIFFUSE_LIGHT+=","DIFFUSE_LIGHT+=b20_directional*")+"""
 else if(layer==0){
   int b20_slot=b20_light_slot(LIGHT,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL);
   if(b20_slot>=0) DIFFUSE_LIGHT+=b20_ground_gain*LIGHT_COLOR*ATTENUATION*(max(dot(b20_ground_normal,LIGHT),0.)/PI*b20_light_gain(b20_slot));
   """+ordinary+"""
 }""")
	# GLES allocates uniform sampler slots even for dead water and
	# geographically unreachable branches. Keep the actual original land
	# math, specialize only the proven four Oasis pages, and leave RD alone.
	if not native:
		if not oasis_specialization_source_matches(base):return null
		code=specialize_gles_oasis(code)
		if code.is_empty():return null
	var sh:=Shader.new()
	sh.code=code
	return sh

static func retaining_material(material:ShaderMaterial,shader:Shader):
	var values:Dictionary={}
	for prop in material.shader.get_shader_uniform_list():
		var value=material.get_shader_parameter(prop.name)
		if value!=null:values[prop.name]=value
	material.shader=shader
	for prop in shader.get_shader_uniform_list():
		if values.has(prop.name):material.set_shader_parameter(prop.name,values[prop.name])

# Exact source guard; re-audit if the specialized source changes.
# Changes to any source whose unreachable behavior is specialized require re-audit.
static func oasis_specialization_source_matches(base:Shader)->bool:
	if base==null or base.code.sha256_text()!="4a8b3da96e743ac0412e8026ea0437885cf25fde64d226a00f0c3264b2309f27":return false
	var checked:Dictionary={
		"res://terrain/cover/ground_paint.gdshaderinc":"6bea4d593950769a87fe3e43041c44d67cdfb8dfd2cbcb8498a79340d70de99c",
		"res://terrain/reflection/waves.gdshaderinc":"7f9620875023e9fa9d0557ee6d01b8b83ccae1c54ddb900f67385b0250f65dfe",
		"res://terrain/places/kasa_snow.gdshaderinc":"974a86b55b1a570662b010b9f1c311b3e637256ee25343424aa3435b1db7c2b3",
		"res://terrain/canyon.gdshaderinc":"d35d2ec01a6ff17b7df9c9fc868b81ad10e99a34a06ad311431798c091c5ee8d",
		"res://terrain/surface.gdshaderinc":"e8efba62e517b3b117f8f3cb010858062bc3c52a1695b6a473a6b4be3906cd9e"
	}
	for path in checked:
		var inc=load(path)
		if not inc is ShaderInclude or inc.code.sha256_text()!=checked[path]:return false
	return true

# Only the four certified Oasis pages can use this specialization. All
# current water, road, Cape, Kasa and canyon branches are unreachable there.
static func oasis_land_scope(area:Rect2,mat:ShaderMaterial)->bool:
	if mat.get_shader_parameter("connected")!=true or mat.get_shader_parameter("layer")!=0 or mat.get_shader_parameter("fine_page")!=true or area.size!=Vector2(768.,768.):return false
	if area.position not in [Vector2(13059.,6915.),Vector2(13059.,7683.),Vector2(13827.,6915.),Vector2(13827.,7683.)]:return false
	return true

static func oasis_canyon_edge_clear(mat:ShaderMaterial)->bool:
	var map=mat.get_shader_parameter("canyon_map")
	if not map is Texture2D:return false
	var im:Image=map.get_image()
	if im==null or im.get_size()!=Vector2i(1572,660):return false
	for y in [658,659]:
		for x in range(1572):
			if im.get_pixel(x,y).r!=0.:return false
	return true

static func specialize_gles_oasis(code:String)->String:
	var swaps:Dictionary={
		"uniform bool connected=false;":"const bool connected=true;",
		"uniform bool dong_road=false;":"const bool dong_road=false;",
		"uniform bool ring_road=false;":"const bool ring_road=false;",
		"uniform sampler2D runoff : filter_linear, repeat_disable;":"#define runoff ground",
		"uniform sampler2D inland : filter_linear,repeat_disable;":"#define inland ground",
		"uniform sampler2D ocean_tint : filter_linear,repeat_disable;":"#define ocean_tint ground",
		"uniform sampler2D dong_mask:filter_linear,repeat_disable;":"#define dong_mask ground",
		"uniform sampler2D ring_mask:filter_linear,repeat_disable;":"#define ring_mask ground",
		"#include \"res://terrain/reflection/waves.gdshaderinc\"":"const float quay_weight=0.;\nvec3 reflect_shore(vec3 sea, vec2 screen, float height, float depth, float distance_m, float horizon, float rolling, float sparkle){return sea;}",
		"#include \"res://terrain/places/kasa_snow.gdshaderinc\"":"vec2 kasa_sample(vec2 pos){return vec2(0.);}\nvec3 kasa_finish(vec3 base,vec2 pos,vec3 illum,vec3 normal0,float cloud,float fine,float detail){return base;}",
		"vec4 gorge_map=textureLod(canyon_map,(st-vec2(13950.,6240.)+.5)/vec2(1572.,660.),0.);":"vec4 gorge_map=vec4(0.);",
		"#include \"res://terrain/canyon.gdshaderinc\"":"#define valley ground\n#define canyon_rim ground\nvec3 gorge(vec3 v,vec3 face,vec3 base,vec4 mask0,float dist,bool outcrop){return base;}"
	}
	var cover=load("res://terrain/cover/ground_paint.gdshaderinc")
	if not cover is ShaderInclude:return ""
	var cover_code:String=cover.code
	var cape_flag:="uniform bool cape_yards=false;"
	var cape_sampler:="uniform sampler2D cape_grass : filter_linear,repeat_disable,hint_default_black;"
	if not cover_code.contains(cape_flag) or not cover_code.contains(cape_sampler):return ""
	swaps["#include \"res://terrain/cover/ground_paint.gdshaderinc\""]=cover_code.replace(cape_flag,"const bool cape_yards=false;").replace(cape_sampler,"#define cape_grass cover_kind")
	for marker in swaps:
		if not code.contains(marker):return ""
		code=code.replace(marker,swaps[marker])
	return code

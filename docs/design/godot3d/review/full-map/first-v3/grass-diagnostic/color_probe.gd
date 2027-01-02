extends SceneTree
const COMMON: String = """
shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled,fog_disabled;
uniform vec3 c = vec3(.42,.60,.30);
varying vec3 lamp_day;
vec3 iec(vec3 q){return mix(q/12.92,pow((max(q,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),q));}
void fragment(){
 vec3 value=OUTPUT_IS_SRGB?c:iec(c);
 ALBEDO=value;
 EMISSION=vec3(0.);
 ASSIGN
}
void light(){
 if(LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += vec3(ATTENUATION)*.25;
 else {LOCAL}
}
"""
const TERM="lamp_day*LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)/PI"
var vp:SubViewport
var local:OmniLight3D
var daylight:DirectionalLight3D
var mat:ShaderMaterial
func _initialize():call_deferred("run")
func build_shader(mode:int)->Shader:
 var s=Shader.new()
 var assign="lamp_day=value;"
 if mode==3: assign="lamp_day=OUTPUT_IS_SRGB?iec(value):value;"
 var expr: String=""
 if mode==1:expr="DIFFUSE_LIGHT += LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)/PI;"
 if mode==2 or mode==3:expr="SPECULAR_LIGHT += "+TERM+";"
 s.code=COMMON.replace("ASSIGN",assign).replace("LOCAL",expr)
 return s
func measure()->Array:
 for i in 4:
  await process_frame
  await RenderingServer.frame_post_draw
 var img:Image=vp.get_texture().get_image()
 var result:Array=[]
 for xy in [Vector2i(64,64),Vector2i(59,64),Vector2i(69,64),Vector2i(64,59),Vector2i(64,69)]:
  var p=img.get_pixelv(xy)
  result.append([roundi(p.r*255.),roundi(p.g*255.),roundi(p.b*255.)])
 return result
func run():
 vp=SubViewport.new()
 vp.size=Vector2i(128,128)
 vp.own_world_3d=true
 vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 root.add_child(vp)
 var plane:=MeshInstance3D.new();var mesh:=PlaneMesh.new();mesh.size=Vector2(4,4);plane.mesh=mesh
 mat=ShaderMaterial.new();plane.material_override=mat
 vp.add_child(plane)
 var camera:=Camera3D.new();camera.position=Vector3(0,3,3);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=3.0
 vp.add_child(camera);camera.look_at(Vector3.ZERO,Vector3.UP);camera.current=true
 local=OmniLight3D.new();local.position=Vector3(0,2,0);local.light_color=Color("#ffcf89");local.light_energy=2.05;local.omni_range=6.9;local.omni_attenuation=1.25
 vp.add_child(local)
 daylight=DirectionalLight3D.new();daylight.rotation_degrees.x=-45.;daylight.light_energy=1.;daylight.light_color=Color.WHITE
 vp.add_child(daylight)
 print("RENDERER ",RenderingServer.get_current_rendering_method(), " DEVICE ",RenderingServer.get_video_adapter_name())
 var results:Dictionary={}
 for state in ["night","day","local_off","day_local_off","shadow_additive","day_shadow_additive"]:
  local.visible=not state.contains("off")
  local.shadow_enabled=state.contains("shadow")
  daylight.visible=state.begins_with("day")
  var records:Array=[]
  for mode in range(4):
   mat.shader=build_shader(mode)
   records.append(await measure())
  results[state]=records
  print("PIXEL ",state," ",JSON.stringify(records))
 var f=FileAccess.open("/tmp/ll-grass-white-ab/color_samples.json",FileAccess.WRITE);f.store_string(JSON.stringify(results,"  "));f.close()
 quit()

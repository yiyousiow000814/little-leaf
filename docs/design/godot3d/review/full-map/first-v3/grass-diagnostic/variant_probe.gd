extends SceneTree
const V=preload("res://terrain/places/b20_variants.gd")
const TERM="SPECULAR_LIGHT += lamp_day*LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)/PI;"
const TAG="if(b20_slot>=0) DIFFUSE_LIGHT+=b20_ground_gain*LIGHT_COLOR*ATTENUATION"
func _initialize():call_deferred("run")
func count(s:String,t:String)->int:return (s.length()-s.replace(t,"").length())/t.length()
func run():
 var base:Shader=load(V.LAND)
 var tuft:Shader=load("res://terrain/cover/tuft.gdshader")
 var r:Dictionary={"case":OS.get_cmdline_user_args()[0],"guard":V.oasis_specialization_source_matches(base),"base":base.code.sha256_text(),"tuft":tuft.code.sha256_text(),"public_ordinary":count(base.code,TERM),"tuft_ordinary":count(tuft.code,TERM),"variants":{}}
 var ok:bool=r.guard
 for native in [false,true]:
  var g:Shader=V.land(base,native)
  if not g:ok=false;continue
  var route:String=g.code
  r.variants[str(native)]={"sha256":route.sha256_text(),"ordinary":count(route,TERM),"tagged":count(route,TAG),"uniforms":g.get_shader_uniform_list().size()}
  ok=ok and count(route,TAG)==1
 print("VARIANT ",JSON.stringify(r))
 quit(0 if ok else 1)

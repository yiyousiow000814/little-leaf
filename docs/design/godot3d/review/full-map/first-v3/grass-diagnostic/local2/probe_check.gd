extends SceneTree
func _initialize():call_deferred("run")
func run():
 var dir="/tmp/ll-grass-local2"
 var m:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("probe_manifest.json")))
 var base:Shader=load("res://terrain/land.gdshader")
 var expected:int=base.get_shader_uniform_list().size()
 var bad:=0
 for name in m.probes:
  var row:Dictionary=m.probes[name]
  var code:=FileAccess.get_file_as_string(dir.path_join("probes").path_join(row.file))
  var shader:=Shader.new();shader.code=code
  var uniforms:=shader.get_shader_uniform_list()
  var ok:bool=code.sha256_text()==row.sha256 and uniforms.size()==expected
  if not ok:bad+=1
  print("PROBE ",name," ",ok," uniforms ",uniforms.size()," SHA ",code.sha256_text())
 print("CHECKED ",m.probes.size()," failed ",bad)
 quit(0 if bad==0 else 1)

extends RefCounted
## Standalone packaged Daybook. Production trust is absent until a separate
## qualified target patch supplies this digest and enables the exact feature.
const TRUSTED_MANIFEST_SHA256 := ""
const FEATURE := "little_leaf_daybook_linux_review"
const MANIFEST := "res://data/daybook-imported-linux-review.json"
const SCENES := [
 "res://assets/characters/skins/bear/body.glb",
 "res://assets/characters/skins/fox_guest/body.glb",
 "res://assets/characters/skins/rabbit_cashier/body.glb"]
const IMPORTED_TEXTURES := [
 "res://assets/characters/wardrobe/daybook/cloth.png",
 "res://assets/characters/wardrobe/daybook/light.png"]
const SCENE_TEXTURES := [
 "res://assets/characters/skins/bear/body_Oat25-0.png",
 "res://assets/characters/skins/bear/body_Oat25-1.png",
 "res://assets/characters/skins/fox_guest/body_fox_guest.png",
 "res://assets/characters/skins/rabbit_cashier/body_rabbit_cashier.png"]
const DIRECT := [
 "res://assets/characters/actions/daybook.res",
 "res://assets/characters/actions/walk.res",
 "res://assets/characters/skins/fox_guest/daybook.res",
 "res://assets/characters/skins/fox_guest/walk.res",
 "res://assets/furniture/daybook.frames",
 "res://assets/effects/daybook/daybook-entry-t0.frames",
 "res://assets/effects/daybook/daybook-entry-t1.frames",
 "res://assets/effects/daybook/daybook-entry-t2.frames",
 "res://assets/effects/daybook/daybook-entry-t3.frames",
 "res://assets/effects/daybook/daybook-exchange.frames"]
static func import_config(path:String)->ConfigFile:
 var bytes:=FileAccess.get_file_as_bytes(path)
 if bytes.is_empty():return null
 # Godot's ZIP exporter writes a NUL terminator on imported metadata.
 if bytes[bytes.size()-1]==0:bytes.resize(bytes.size()-1)
 var meta:=ConfigFile.new()
 return meta if meta.parse(bytes.get_string_from_utf8())==OK else null
static func allow()->bool:
 if TRUSTED_MANIFEST_SHA256.length()!=64:return false
 if not OS.has_feature(FEATURE) or not OS.has_feature("linux") or not OS.has_feature("x86_64") or OS.has_feature("editor") or OS.has_feature("web"):return false
 if DisplayServer.get_name()=="headless":return false
 if FileAccess.get_sha256(MANIFEST)!=TRUSTED_MANIFEST_SHA256:return false
 var policy=JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
 if not policy is Dictionary or policy.get("schema",0)!=1 or policy.get("target","")!="linux-x86_64" or policy.get("feature","")!=FEATURE:return false
 var files=policy.get("files")
 var aliases=policy.get("aliases")
 if not files is Dictionary or not aliases is Dictionary or aliases.size()!=SCENES.size() or files.size()!=28:return false
 var expected:Dictionary={}
 for path in DIRECT:
  expected[path]=true
  if not files.has(path):return false
 for path in SCENES:
  if FileAccess.file_exists(path):return false
  var dst=aliases.get(path)
  if not dst is String or not dst.begins_with("res://.godot/imported/") or not dst.ends_with(".scn") or not files.has(dst) or not files.has(path+".import"):return false
  var remap:=import_config(path+".import")
  if remap==null or remap.get_value("remap","path","")!=dst:return false
  if not ResourceLoader.exists(path,"PackedScene"):return false
  expected[path+".import"]=true
  expected[dst]=true
 for texture in IMPORTED_TEXTURES+SCENE_TEXTURES:
  if not ResourceLoader.exists(texture,"Texture2D") or not files.has(texture+".import"):return false
  var imported:=import_config(texture+".import")
  if imported==null:return false
  var target=imported.get_value("remap","path","")
  if not target is String or not target.begins_with("res://.godot/imported/") or not target.ends_with(".ctex") or not files.has(target):return false
  expected[texture+".import"]=true
  expected[target]=true
 if expected.size()!=files.size():return false
 for path in files:
  if not path is String or not expected.has(path):return false
  var digest=files[path]
  if not digest is String or digest.length()!=64 or FileAccess.get_sha256(path)!=digest:return false
 return true

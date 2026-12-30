extends SceneTree
# Bake in the editor build. No runtime GLB parsing or imports on the game path.
const KINDS={"paint":0,"wood":1,"cloth":2,"metal":3,"rubber":4,"glass":5,"light":6}
const ROOT="res://terrain/boats/"
const PAINT=preload("res://terrain/boats/hull.gdshader")
var surfaces:={}
var images:={}
func coat(old:BaseMaterial3D):
	if surfaces.has(old):return surfaces[old]
	var kind:=int(KINDS[old.resource_name])
	var mat:=ShaderMaterial.new()
	if kind==5:
		mat.shader=preload("res://terrain/boats/glass.gdshader")
		mat.set_shader_parameter("pane",old.albedo_color)
		surfaces[old]=mat
		return mat
	mat.shader=PAINT
	mat.resource_name=old.resource_name
	mat.set_shader_parameter("kind",kind)
	mat.set_shader_parameter("glow",.8 if kind==6 else 0.)
	if old.albedo_texture:
		var tex=old.albedo_texture
		if not images.has(tex):
			var im:Image=tex.get_image()
			im.generate_mipmaps()
			images[tex]=ImageTexture.create_from_image(im)
		mat.set_shader_parameter("skin",images[tex])
	surfaces[old]=mat
	return mat

func bake(record:Dictionary,id:int)->bool:
	var src=OS.get_environment("HULLS").path_join(record["船"]+".glb")
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(src,state)!=OK:return false
	var craft=doc.generate_scene(state)
	var cabin:=id==-1
	for tier in (1 if cabin else 3):
		var frame=craft.find_child(["近","中","远"][tier],true,false)
		if not frame:return false
		var count:=0
		for m in frame.find_children("*","MeshInstance3D",true,false):
			m.owner=frame
			for i in m.mesh.get_surface_count():
				var old=m.mesh.surface_get_material(i)
				m.mesh.surface_set_material(i,coat(old))
				count+=m.mesh.surface_get_array_index_len(i)/3
		if not cabin and count!=int(record["近中远面数"][tier]):
			print("COUNT ",id," ",tier," ",count," vs ",record["近中远面数"][tier])
		var packed:=PackedScene.new()
		if packed.pack(frame)!=OK:return false
		if ResourceSaver.save(packed,ROOT+("cabin.scn" if cabin else "m%02d_%d.scn"%[id,tier]),ResourceSaver.FLAG_COMPRESS)!=OK:return false
	craft.free()
	surfaces.clear()
	images.clear()
	return true

func _initialize():
	var records=JSON.parse_string(FileAccess.get_file_as_string(ROOT+"catalog.json"))
	for i in records.size():
		if records[i]==null:continue
		if not bake(records[i],i):
			push_error("failed to bake "+str(i))
			quit(1)
			return
	if not bake({"船":"共用_小渡轮_里面"},-1):
		quit(1)
		return
	print("Baked ",records.size()-records.count(null)," boats and one cabin")
	quit()

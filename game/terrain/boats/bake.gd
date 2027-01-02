extends SceneTree
# Bake in the editor build. No runtime GLB parsing or imports on the game path.
const KINDS={"paint":0,"wood":1,"cloth":2,"metal":3,"rubber":4,"glass":5,"light":6}
const ROOT="res://terrain/boats/"
const PAINT=preload("res://terrain/boats/hull.gdshader")
const CABIN_HULL=preload("res://terrain/boats/b28_cabins_hull_back.gdshader")
const CABIN_GLASS=preload("res://terrain/boats/b28_cabins_glass_back.gdshader")
const CABIN_IDS=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22]
const ROOM_TRIS={5: 13876, 16: 101652, 20: 184388}
var surfaces:={}
var images:={}
func coat(old:BaseMaterial3D,id:int):
	if surfaces.has(old):return surfaces[old]
	var kind:=int(KINDS[old.resource_name])
	var mat:=ShaderMaterial.new()
	if kind==5:
		mat.shader=CABIN_GLASS if id in CABIN_IDS else preload("res://terrain/boats/glass.gdshader")
		mat.set_shader_parameter("pane",old.albedo_color)
		surfaces[old]=mat
		return mat
	mat.shader=CABIN_HULL if id in CABIN_IDS and kind!=2 else PAINT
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

# b64759358 also has a fixed pane crossing the starboard saloon doorway.
# Preserve the glass attached to the moving leaf and every adjacent window.
func clear_opening(m:MeshInstance3D)->bool:
	var result:=ArrayMesh.new()
	var removed:=0
	var pane:=AABB(Vector3(-9.891,6.449,3.305),Vector3(.522,.962,.010))
	for i in m.mesh.get_surface_count():
		var old=m.mesh.surface_get_material(i)
		var data=m.mesh.surface_get_arrays(i)
		if old.resource_name=="glass":
			var idx:PackedInt32Array=data[Mesh.ARRAY_INDEX]
			var xyz:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
			var keep:=PackedInt32Array()
			for j in range(0,idx.size(),3):
				if pane.has_point(xyz[idx[j]]) and pane.has_point(xyz[idx[j+1]]) and pane.has_point(xyz[idx[j+2]]):
					removed+=1
				else:
					keep.append_array(idx.slice(j,j+3))
			data[Mesh.ARRAY_INDEX]=keep
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		result.surface_set_material(i,old)
	if removed!=56:
		push_error("Review ferry saloon pane: "+str(removed))
		return false
	m.mesh=result
	return true

func bake(record:Dictionary,id:int,cabin:=false)->bool:
	var src=OS.get_environment("HULLS").path_join(record["船"]+".glb")
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(src,state)!=OK:return false
	var craft=doc.generate_scene(state)
	for tier in (1 if cabin else 3):
		var frame=craft.find_child(["近","中","远"][tier],true,false)
		if not frame:return false
		var count:=0
		for m in frame.find_children("*","MeshInstance3D",true,false):
			m.owner=frame
			if cabin and id==20 and m.name=="船身" and not clear_opening(m):return false
			for i in m.mesh.get_surface_count():
				var old=m.mesh.surface_get_material(i)
				m.mesh.surface_set_material(i,coat(old,id))
				count+=m.mesh.surface_get_array_index_len(i)/3
		if not cabin and count!=int(record["近中远面数"][tier]):
			push_error("COUNT "+str(id)+" "+str(tier)+" "+str(count)+" vs "+str(record["近中远面数"][tier]))
			craft.free()
			return false
		if cabin and count!=int(ROOM_TRIS[id]):
			push_error("ROOM COUNT "+str(id)+" "+str(count)+" vs "+str(ROOM_TRIS[id]))
			craft.free()
			return false
		var packed:=PackedScene.new()
		if packed.pack(frame)!=OK:return false
		var file:="m%02d_%d.scn"%[id,tier]
		if cabin:file="cabin.scn" if id==16 else "m%02d_room.scn"%id
		if ResourceSaver.save(packed,ROOT+file,ResourceSaver.FLAG_COMPRESS)!=OK:return false
	craft.free()
	surfaces.clear()
	images.clear()
	return true

func _initialize():
	var records=JSON.parse_string(FileAccess.get_file_as_string(ROOT+"catalog.json"))
	for key in OS.get_environment("HULL_IDS").split(",",false):
		var i:=int(key)
		if not bake(records[i],i):
			push_error("failed to bake "+key)
			quit(1)
			return
		if i in [5,16,20] and not bake({"船":records[i]["船"]+"_里面"},i,true):
			push_error("failed to bake cabin "+key)
			quit(1)
			return
		print("Baked ",records[i]["船"])
	quit()

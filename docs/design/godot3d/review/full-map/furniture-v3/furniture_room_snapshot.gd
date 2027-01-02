extends RefCounted
## External read-only snapshot of genuine full game after room is ready.
## Avoid within performance windows (scene enumeration and RID lookups).
static func xyz(v:Vector3)->Array:return [v.x,v.y,v.z]
static func tex(t:Resource)->Dictionary:
	if t==null:return {}
	var out={"instance":t.get_instance_id(),"path":t.resource_path}
	if t is Texture2D or t is TextureLayered:
		out["rid"]=t.get_rid().get_id()
		out["width"]=t.get_width();out["height"]=t.get_height()
	if t is TextureLayered:
		out["layers"]=t.get_layers();out["format"]=t.get_format();out["mipmaps"]=t.has_mipmaps()
	return out
static func light_row(l:Light3D)->Dictionary:
	return {"name":str(l.name),"xyz":xyz(l.global_position),"visible":l.is_visible_in_tree(),"color":str(l.light_color),"energy":l.light_energy,"shadow":l.shadow_enabled}
static func owner_snapshot(root:Node3D,paints:Array)->Dictionary:
	var counts={"mesh_nodes":0,"multimesh_nodes":0,"visible_mesh_nodes":0,"visible_instances":0,"potential_scene_triangles":0,"collision_shapes":0,"enabled_collision_shapes":0,"light_nodes":0}
	var mats:Dictionary={};var meshes:Dictionary={};var screens:Array=[];var lights:Array=[]
	var shaders:Array=[]
	for m in paints:
		if m is ShaderMaterial:shaders.append(m.shader)
	var nodes:Array=root.find_children("*","Node3D",true,false)
	for node in nodes:
		if str(node.name).begins_with("屏幕_"):
			screens.append({"name":str(node.name),"path":str(node.get_path()),"visible":node.is_visible_in_tree()})
		if node is CollisionShape3D:
			counts.collision_shapes+=1
			if not node.disabled:counts.enabled_collision_shapes+=1
		if node is Light3D:
			counts.light_nodes+=1;lights.append(light_row(node))
		var mesh:Mesh
		var qty:=1
		if node is MeshInstance3D:
			counts.mesh_nodes+=1;mesh=node.mesh
		elif node is MultiMeshInstance3D:
			counts.multimesh_nodes+=1
			if not node.multimesh:continue
			mesh=node.multimesh.mesh
			qty=node.multimesh.visible_instance_count if node.multimesh.visible_instance_count>=0 else node.multimesh.instance_count
		else:continue
		if not mesh:continue
		var visible:bool=node.is_visible_in_tree()
		if visible:
			counts.visible_mesh_nodes+=1
			counts.visible_instances+=qty
		meshes[mesh.get_rid().get_id()]=true
		for i in mesh.get_surface_count():
			var n:int=mesh.surface_get_array_index_len(i)
			if n<=0:n=mesh.surface_get_array_len(i)
			if visible and mesh.surface_get_primitive_type(i)==Mesh.PRIMITIVE_TRIANGLES:
				counts.potential_scene_triangles+=n/3*qty
			var mat:Material=node.material_override if node.material_override else mesh.surface_get_material(i)
			if node is MeshInstance3D and not node.material_override and node.get_surface_override_material(i):mat=node.get_surface_override_material(i)
			if not mat:continue
			var id:=mat.get_instance_id()
			if mats.has(id):mats[id]["surfaces"]+=1;continue
			var row={"id":id,"resource_path":mat.resource_path,"surfaces":1}
			if mat is ShaderMaterial and mat.shader in shaders:
				# Actual regional packed furniture palette, opaque/translucent
				# and shared pipe variants. No readback of images.
				row["prints"]=tex(mat.get_shader_parameter("prints"))
				row["pbr"]=tex(mat.get_shader_parameter("pbr"))
			elif mat is StandardMaterial3D:
				if mat.albedo_texture:row["albedo"]=tex(mat.albedo_texture)
				if mat.normal_texture:row["normal"]=tex(mat.normal_texture)
			mats[id]=row
	return {"name":str(root.name),"root_xyz":xyz(root.global_position),"counts":counts,"distinct_mesh_rids":meshes.size(),"materials":mats.values(),"named_screen_nodes_if_direct":screens,"local_lights":lights}
static func capture(world,district:String,id:String)->Dictionary:
	var rooms=world.get_node("rooms")
	var local=rooms.active.get(district)
	if local==null:return {"district":district,"id":id,"ready":false,"reason":"district not active"}
	var f=local.furniture
	var result={"district":district,"id":id,"camera":xyz(world.cam.global_position),"ready":local.occupants.has(id) and not f.paints.is_empty() and not local.pending,"pending":local.pending,"loaded_region":f.region,"model_cache":f.cache.size(),"bank_handles":f.banks.size(),"cached_model_keys":f.cache.keys(),"paint_materials":f.paints.size(),"palette_resources":[],"owners":{},"point_light_pool":[],"runtime_mem_static":Performance.get_monitor(Performance.MEMORY_STATIC),"render_vram":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),"render_texture_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED),"render_buffer_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)}
	for m in f.paints:
		if m is ShaderMaterial:
			result.palette_resources.append({"material":m.get_instance_id(),"prints":tex(m.get_shader_parameter("prints")),"pbr":tex(m.get_shader_parameter("pbr"))})
	for key in local.occupants:
		result.owners[key]=owner_snapshot(local.occupants[key],f.paints)
		result.owners[key]["hinges"]=local.hinges.get(key,[]).size()
		result.owners[key]["light_anchors"]=local.layers.get(key,[]).map(func(v):return xyz(v))
	for l in local.lights:result.point_light_pool.append(light_row(l))
	return result

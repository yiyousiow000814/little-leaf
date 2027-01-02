extends RefCounted
## External read-only inspection of an already running complete game. Call
## between timing windows. Potential scene geometry is not actual render cost.
const TARGETS=["car_feng","car_he"]
const REFLECTION=16384
static func coords(v:Vector3)->Array:return [v.x,v.y,v.z]
static func pose(n:Node3D)->Dictionary:
	var t:=n.global_transform
	return {"xyz":coords(t.origin),"basis":[coords(t.basis.x),coords(t.basis.y),coords(t.basis.z)]}
static func has_property(o:Object,k:String)->bool:
	for p in o.get_property_list():
		if p.name==k:return true
	return false
static func mesh_stats(n:Node3D)->Dictionary:
	var rows:Array=n.find_children("*","MeshInstance3D",true,false)
	if n is MeshInstance3D:rows.push_front(n)
	var result={"primary_mesh_nodes":0,"primary_visible_nodes":0,"primary_potential_triangles":0,"reflect_mesh_nodes":0,"reflect_visible_nodes":0,"reflect_potential_triangles":0}
	for m in rows:
		if not m.mesh:continue
		var key:="reflect" if (m.layers&REFLECTION)!=0 else "primary"
		result[key+"_mesh_nodes"]+=1
		if not m.is_visible_in_tree():continue
		result[key+"_visible_nodes"]+=1
		for i in m.mesh.get_surface_count():
			var c:int=m.mesh.surface_get_array_index_len(i)
			if c<=0:c=m.mesh.surface_get_array_len(i)
			# Mesh triangle budget only, no automatic ArrayMesh LOD/frustum accounting.
			result[key+"_potential_triangles"]+=c/3
	return result
static func vehicles(world)->Array:
	var result:Array=[]
	var places=world.get_node("places")
	for n in places.find_children("*","Node3D",true,false):
		if not n.has_meta("fleet_model") or not TARGETS.has(n.get_meta("fleet_model")) or n.is_queued_for_deletion():continue
		var row={"path":str(n.get_path()),"fleet_model":n.get_meta("fleet_model"),"pose":pose(n),"camera_distance":n.global_position.distance_to(world.cam.global_position),"geometry":mesh_stats(n)}
		# Stock is the regional MeshInstance (automatic mesh LOD); never claim
		# its chosen hardware LOD from the stored array. Candidate is explicit.
		if has_property(n,"tier"):
			row["explicit_tier"]=n.get("tier")
			row["registration"]=n.get("registration")
			row["occupied"]=n.get("occupied")
			row["openings"]=str(n.get("openings"))
			row["goal"]=str(n.get("goal"))
		else:row["explicit_tier"]="stock_auto_not_observable"
		result.append(row)
	return result
static func boats(world)->Array:
	var out:Array=[]
	var owner=world.get_node("boats")
	for id in owner.afloat:
		var slot=owner.afloat[id]
		var r:Dictionary=slot.info
		var n:Node3D=slot.root
		var row={"id":id,"kind":r.kind,"model":r.model,"mooring":coords(r.point),"root":pose(n),"dist_to_mooring":world.cam.global_position.distance_to(r.point),"dry":r.dry,"near":r.nearby,"middle":r.middle,"limit":r.limit,"lod":slot.lod,"mirror":slot.mirror,"geometry":mesh_stats(n),"cabin_owner":slot.has("cabin")}
		if slot.has("cabin"):
			row["full_room"]=is_instance_valid(slot.cabin.cabin)
			row["proxy_visible"]=slot.cabin.proxy.is_visible_in_tree()
			row["door_states"]=slot.cabin.doors.map(func(x):return {"group":x.group,"phase":x.phase,"open":x.open})
		out.append(row)
	return out
static func capture(world)->Dictionary:
	var b=world.get_node("boats")
	var places=world.get_node("places")
	var driver=world.driver
	var d={"camera":coords(world.cam.global_position),"hour":world.sky.hour,"rain":world.sky.rain,"world_boat_count":b.fleet.size(),"active_boat_count":b.afloat.size(),"quality_water":world.get_node("/root/Quality").number("water","size"),"cars":vehicles(world),"ships":boats(world),"wanted":places.wanted.size(),"active":places.active.size()}
	if driver:
		d["driver_phase"]=driver.phase;d["driver_speed"]=driver.speed;d["driver_distance"]=driver.distance
		d["driver_camera_distance"]=world.cam.global_position.distance_to(driver.car.global_position+Vector3.UP*1.02) if is_instance_valid(driver.car) else null
	return d

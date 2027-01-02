extends SceneTree
var r
var slope
var sample
var cap:=CapsuleShape3D.new()
var query:=PhysicsShapeQueryParameters3D.new()
var ray:=PhysicsRayQueryParameters3D.new()
var results:={}
func _initialize():
	call_deferred("run")
func vs(v: Vector3)->Array:
	return [v.x,v.y,v.z]
func ticks():
	await process_frame
	await physics_frame
	await physics_frame
func probe(center:Vector3,normal:Vector3)->Dictionary:
	# Exact production wall capsule dimensions, center height, masks.
	# Fixed local approach line; no DEM fallback, no claims of in-game routes.
	var st:=root.world_3d.direct_space_state
	var rows:=[]
	var blocked:=0
	var gap:=0
	var last_y:float=center.y
	var max_step:=0.
	for i in range(33):
		var p:=center+normal*(-.8+.05*i)
		ray.from=p+Vector3.UP*.295
		ray.to=p-Vector3.UP*.62
		var hit:=st.intersect_ray(ray)
		var support:Variant=null
		if not hit.is_empty() and absf(hit.normal.y)>.48:
			support=hit.position.y
			max_step=maxf(max_step,absf(support-last_y))
			last_y=support
		else:gap+=1
		var q:=p
		if support!=null:q.y=support
		query.transform=Transform3D(Basis.IDENTITY,q+Vector3.UP*.966)
		var hits:=st.intersect_shape(query,12)
		var objs:=[]
		for hit2 in hits:
			var b=hit2.collider
			var idx:int=hit2.shape
			var oid:int=b.shape_find_owner(idx)
			var sh=b.shape_owner_get_owner(oid)
			objs.append(str(sh.get_path()) if sh is Node else str(b.get_path()))
		if not objs.is_empty():blocked+=1
		rows.append({"offset":-.8+.05*i,"support_y":support,"blockers":objs})
	query.transform=Transform3D(Basis.IDENTITY,center+Vector3.UP*.966)
	var mid:=st.intersect_shape(query,12)
	return {"sample_count":33,"blocked":blocked,"unsupported":gap,"max_step_m":max_step,"mid_blocked":not mid.is_empty(),"samples":rows}

func run():
	cap.radius=.185
	cap.height=1.27
	query.shape=cap
	query.collision_mask=1|8|16
	ray.collision_mask=1|8
	ray.hit_back_faces=true
	slope=load("res://slope_homes/slope_homes.tscn").instantiate()
	slope.position=Vector3(7302.87,63.50,8640.87)
	slope.rotation_degrees.y=154.58
	root.add_child(slope)
	sample=load("res://house_11082/house_11082.tscn").instantiate()
	sample.position=Vector3(7287.26,64.2,8528.13)
	sample.rotation_degrees.y=231.34
	root.add_child(sample)
	sample.get_node("Outside/gate_latch").reparent(sample.get_node("Outside/gate_G2_right"))
	for h in [slope,sample]:
		for b in h.find_children("*","CollisionObject3D",true,false):
			b.collision_layer=8
			b.collision_mask=0
	r=load("res://rooms/place_rooms.gd").new()
	r.put(slope,sample)
	await ticks()
	var portal_ids=[]
	for name in r.OUTER:
		if name.ends_with("库房_右"):continue
		var o: Array=r.OUTER[name]
		var out=sample if o[0]=="11082" else slope
		var key: String=o[1] if o[0]=="11082" else name
		var leaf=out._leaf[key]
		var c=leaf.find_children("*","CollisionShape3D",true,false)[0]
		var center:Vector3=c.global_position
		center.y=leaf.global_position.y
		if o[1]=="M3":
			var leaf2=out._leaf["11051_库房_右"]
			var c2=leaf2.find_children("*","CollisionShape3D",true,false)[0]
			center=(c.global_position+c2.global_position)*.5
			center.y=leaf.global_position.y
		var normal:Vector3=leaf.global_basis.z.normalized()
		normal.y=0
		var rec={"center":vs(center),"normal":vs(normal),"portal":o[1],"closed":probe(center,normal)}
		r.set_open(name,true,.04)
		if o[1]=="M3":r.set_open("11051_库房_右",true,.04)
		await create_timer(.10).timeout
		await ticks()
		rec.open=probe(center,normal)
		results[name]=rec
		print("OUTER ",name," closed_blocked=",rec.closed.blocked," open_blocked=",rec.open.blocked," closed_mid=",rec.closed.mid_blocked," open_mid=",rec.open.mid_blocked," open_unsupported=",rec.open.unsupported," max_step=",rec.open.max_step_m)
		r.set_open(name,false,.04)
		if o[1]=="M3":r.set_open("11051_库房_右",false,.04)
		await create_timer(.10).timeout
		await ticks()
	for h in r.inside:
		var owner=r.inside[h]
		for d in owner.plan.doors:
			var a: Array=owner.plan.doors[d].hole
			var height: float=owner.plan.rooms[owner.plan.doors[d].rooms[0]][4]
			var center:Vector3=owner.to_global(Vector3(a[0],height,-a[1]))
			var normal:Vector3=(owner.global_basis.x if a[3] else owner.global_basis.z).normalized()
			var rec={"center":vs(center),"normal":vs(normal),"closed":probe(center,normal)}
			r.set_door(h,d,true,0.)
			await ticks()
			rec.open=probe(center,normal)
			results[h+"/"+d]=rec
			print("INNER ",h,"/",d," closed_blocked=",rec.closed.blocked," open_blocked=",rec.open.blocked," closed_mid=",rec.closed.mid_blocked," open_mid=",rec.open.mid_blocked," open_unsupported=",rec.open.unsupported," max_step=",rec.open.max_step_m)
			r.set_door(h,d,false,0.)
			await ticks()
	# Inspect original source inclined board: no invented staircase.
	var k1=r.inside["11051"]._room("K1")
	var stair=k1.get_node("墙地碰撞/楼梯斜板")
	var local_t:Transform3D=stair.transform
	var aabb:Vector3=stair.shape.size if stair.shape is BoxShape3D else Vector3.ZERO
	results["stair"]={"world_center":vs(stair.global_position),"local_basis":[vs(local_t.basis.x),vs(local_t.basis.y),vs(local_t.basis.z)],"size":vs(aabb),"slope_deg":rad_to_deg(acos(clampf(absf(stair.global_basis.y.normalized().y),0.,1.)))}
	print("STAIR ",results.stair)
	var f=FileAccess.open("res://../collision-result.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(results,"\t"))
	quit(0)

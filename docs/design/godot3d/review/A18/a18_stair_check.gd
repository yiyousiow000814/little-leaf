extends SceneTree
var cap:=CapsuleShape3D.new()
var query:=PhysicsShapeQueryParameters3D.new()
var ray:=PhysicsRayQueryParameters3D.new()
func _initialize():call_deferred("run")
func vs(v:Vector3)->Array:return [v.x,v.y,v.z]
func scan(start:Vector3,end:Vector3)->Dictionary:
	# No map-height fallback. Preserve the current player's ground support,
	# collision and max step tests in this one local static path.
	var state:=root.world_3d.direct_space_state
	var steps:=ceili(Vector2(end.x-start.x,end.z-start.z).length()/.05)
	var rows:=[]
	var prev:=start.y
	for i in range(steps+1):
		var p:=start.lerp(end,float(i)/steps)
		p.y=prev
		ray.from=p+Vector3.UP*.295
		ray.to=p-Vector3.UP*.62
		var hit:=state.intersect_ray(ray)
		if hit.is_empty() or absf(hit.normal.y)<=.48:
			rows.append({"p":vs(p),"support":false})
			return {"pass":false,"rows":rows,"reason":"support"}
		var y:float=hit.position.y
		p.y=y
		query.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*.966)
		var blockers:=state.intersect_shape(query,12)
		var b:=[]
		for h in blockers:
			var body=h.collider
			var own=body.shape_owner_get_owner(body.shape_find_owner(h.shape))
			b.append(str(own.get_path()) if own is Node else str(body.get_path()))
		var step:=absf(y-prev)
		rows.append({"p":vs(p),"support":true,"step":step,"blockers":b,"normal":vs(hit.normal)})
		if step>.297 or not b.is_empty():
			return {"pass":false,"reason":"step" if step>.297 else "blocker","rows":rows}
		prev=y
	return {"pass":true,"rows":rows}
func run():
	cap.radius=.185;cap.height=1.27
	query.shape=cap;query.collision_mask=1|8|16
	ray.collision_mask=1|8;ray.hit_back_faces=true
	var s=load("res://slope_homes/slope_homes.tscn").instantiate()
	s.position=Vector3(7302.87,63.50,8640.87);s.rotation_degrees.y=154.58
	root.add_child(s)
	for b in s.find_children("*","CollisionObject3D",true,false):
		b.collision_layer=8;b.collision_mask=0
	var r=load("res://rooms/place_rooms.gd").new()
	r.put(s,null)
	await physics_frame;await physics_frame
	var stair=r.inside["11051"]._room("K1").get_node("墙地碰撞/楼梯斜板")
	var a:Vector3=stair.global_transform*Vector3(-stair.shape.size.x/2.,stair.shape.size.y/2.,0.)
	var b:Vector3=stair.global_transform*Vector3(stair.shape.size.x/2.,stair.shape.size.y/2.,0.)
	var low:=a if a.y<b.y else b
	var high:=a if a.y>b.y else b
	var d:=high-low;d.y=0;d=d.normalized()
	# Actual source board extends onto both floors; probe 0.25 m beyond both ends.
	var from:=low-d*.25;from.y=65.245
	var to:=high+d*.25;to.y=68.0
	var asc:=scan(from,to)
	var desc:=scan(to,from)
	var res={"board_low":vs(low),"board_high":vs(high),"start_down":vs(to),"start_up":vs(from),"asc":asc,"desc":desc}
	print("STAIR BOARD ",vs(low)," ",vs(high))
	print("UP ",asc.pass," ",asc.rows.size()," last=",asc.rows.back())
	print("DOWN ",desc.pass," ",desc.rows.size()," last=",desc.rows.back())
	var f=FileAccess.open("res://../stair-result.json",FileAccess.WRITE);f.store_string(JSON.stringify(res,"\t"))
	quit(0)

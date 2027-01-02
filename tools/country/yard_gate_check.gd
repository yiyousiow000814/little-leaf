extends SceneTree
## A12 v5 and v6. Run in a temporary GPU project with the original A12, A16 and A15 join scenes.
## Check the opening only, not the entire path from the parking space.
func _initialize():run.call_deferred()
func run():
	var h=Node3D.new()
	root.add_child(h)
	var rg=[]
	for path in ["整平/麦丘村/整平","maiqiu_houses/street/pavement","maiqiu_houses/yard/yard_11090_join"]:
		var n=load("res://"+path+".tscn").instantiate()
		h.add_child(n)
		rg.append(n)
		print(n.name," ",n.find_children("*","MeshInstance3D",true,false).size()," ",n.find_children("*","StaticBody3D",true,false).size())
	await physics_frame
	await physics_frame
	var r=PhysicsRayQueryParameters3D.new()
	var db=h.get_world_3d().direct_space_state
	var yard=rg[0]
	var v6=yard.gates.size()==54
	var locked=[] if v6 else [0,1,6,7,42,49,60,61]
	var errors=0
	var ng=0
	var bad=[]
	for k in yard.gates:
		var g=yard.gates[k]
		for leaf in g.leaves:
			ng+=1
			for m in leaf[0].find_children("*","MeshInstance3D",true,false)+[leaf[0]]:
				if m is MeshInstance3D and (m.global_transform*m.get_aabb().get_center()).distance_to(g.at)>4.:bad.append([k,m.name])
			if (leaf[0].global_position.distance_to(g.at)>4.) or (leaf[2]==0. and k not in locked):bad.append(k)
		if yard.near_gate(g.at)!=k:bad.append(["near",k])
	print("A12 total ",yard.gates.size()," leaves ",ng," failures ",bad)
	if not bad.is_empty() or ng!=(94 if v6 else 110) or yard.gates.size()!=(54 if v6 else 62):errors+=1
	for opened in [false,true]:
		for k in yard.gates:
			if k not in locked:yard.set_open(k,opened,0.)
		await physics_frame
		await physics_frame
		var fail=[]
		for k in yard.gates:
			var g=yard.gates[k]
			var across=g.leaves[0][0].global_position-g.at
			var dir=across.cross(Vector3.UP).normalized()
			var shape=CapsuleShape3D.new()
			shape.radius=.27
			shape.height=1.65
			var q=PhysicsShapeQueryParameters3D.new()
			q.shape=shape
			var hit=[]
			for i in range(-7,8):
				var base=g.at+dir*i*.1
				r.from=base+Vector3.UP*.46
				r.to=base-Vector3.UP*1.5
				var floor_hit=db.intersect_ray(r)
				if floor_hit and floor_hit.normal.y>.65:base=floor_hit.position
				q.transform=Transform3D(Basis.IDENTITY,base+Vector3.UP*.985)
				hit=db.intersect_shape(q,12)
				if hit.size()>0:break
			if (not hit.is_empty())!=(not opened or k in locked):fail.append([k,hit[0].collider.get_path() if hit else "-"])
		print("A12 open ",opened," capsule mismatch ",fail)
		errors+=fail.size()
	quit(1 if errors else 0)

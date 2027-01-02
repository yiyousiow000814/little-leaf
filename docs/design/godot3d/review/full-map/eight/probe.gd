extends SceneTree
var world
var walk
var yard
var dst
func _initialize():run.call_deferred()
func names(h):
	if h.is_empty():return "none"
	return str(h.collider.get_path())+"#"+str(h.get("face_index",-1))
func surfaces(at,old_y):
	var space=world.get_world_3d().direct_space_state
	var ray=PhysicsRayQueryParameters3D.create(Vector3(at.x,old_y+.295,at.z),Vector3(at.x,old_y-.62,at.z),9)
	ray.hit_back_faces=true
	return space.intersect_ray(ray)
func traces(id,gate,dir):
	var side=dir.cross(Vector3.UP)
	var space=world.get_world_3d().direct_space_state
	var f=FileAccess.open(dst+"/"+str(id)+".jsonl",FileAccess.WRITE)
	for u in [-.3,0.,.3]:
		for k in range(-32,56):
			var v=gate.at+dir*(k*.04)+side*u
			var ray=PhysicsRayQueryParameters3D.create(v+Vector3.UP*1.5,v-Vector3.UP*1.5,9)
			ray.hit_back_faces=true
			var all=[]
			var excluded:Array[RID]=[]
			for i in 16:
				ray.exclude=excluded
				var h=space.intersect_ray(ray)
				if not h:break
				all.append([names(h),h.position.y,h.normal.y])
				excluded.append(h.rid)
			f.store_line(JSON.stringify([u,k,v.x,v.z,all]))
	f.close()
func impact(id,pos):
	var space=world.get_world_3d().direct_space_state
	var hits=space.intersect_shape(walk.probe,16)
	for hit in hits:
		var n=hit.collider
		print("BODY ",id," ",n.get_path()," ",hit.shape," parent ",n.get_parent().name)
		var owner=n.shape_find_owner(hit.shape)
		var shape=n.shape_owner_get_shape(owner,0)
		if not shape is ConcavePolygonShape3D:continue
		var arr=shape.get_faces()
		var tr=n.global_transform*n.shape_owner_get_transform(owner)
		var clone=StaticBody3D.new()
		clone.collision_layer=1<<29
		clone.collision_mask=0
		var indices=[]
		var owner2=clone.create_shape_owner(clone)
		for i in range(0,arr.size(),3):
			var a=tr*arr[i]
			var b=tr*arr[i+1]
			var c=tr*arr[i+2]
			if not AABB(a,Vector3.ZERO).expand(b).expand(c).grow(.187).intersects(AABB(pos+Vector3(-.001,.516,-.001),Vector3(.002,.9,.002))):continue
			var triangle=ConcavePolygonShape3D.new()
			triangle.backface_collision=shape.backface_collision
			triangle.set_faces(PackedVector3Array([a,b,c]))
			clone.shape_owner_add_shape(owner2,triangle)
			indices.append(i/3)
		root.add_child(clone)
		await physics_frame
		var check=PhysicsShapeQueryParameters3D.new()
		check.collision_mask=1<<29
		check.shape=walk.probe.shape
		check.transform=walk.probe.transform
		var found=0
		for sample in space.intersect_shape(check,128):
			if sample.collider!=clone:continue
			var tri=indices[sample.shape]
			var coords=[]
			for j in 3:
				var v=tr*arr[tri*3+j]
				coords.append([v.x,v.y,v.z])
			print("TRI ",JSON.stringify([tri,coords]))
			found+=1
		print("FACES ",arr.size()/3," hit ",found)
		clone.free()
func run():
	var pack=OS.get_cmdline_user_args()[0]
	dst=pack.get_base_dir()
	if not ProjectSettings.load_resource_pack(pack,true):quit(2);return
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	world.cam.position=Vector3(7405.52,73.2,8587.52)
	world.update_lod(true)
	for j in 25:await physics_frame
	yard=world.get_node("entries/wheat/Stone11090/整平_麦丘村")
	walk=world.walk
	for id in yard.gates:yard.set_open(id,true,0.)
	for id in [10,59,5,42,53,56,60,61]:
		var gate=yard.gates[id]
		var dir=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
		world.cam.position=gate.at+Vector3.UP*walk.EYE
		world.update_lod(true)
		var places=world.get_node("places")
		var stable=0
		for i in 420:
			await process_frame
			world.update_lod()
			var ready=true
			for key in places.wanted:
				if not places.active.has(key):ready=false;break
			if ready:stable+=1
			else:stable=0
			if stable>=18:break
		print("GATE ",id," ",gate.at," ",dir," settled ",stable)
		for side in [1,-1]:
			var start=gate.at-dir*side*.68
			walk.enter(start+Vector3.UP*walk.EYE)
			for i in 26:
				await physics_frame
				walk.move(1./60,Vector3.ZERO)
			walk.refresh()
			await physics_frame
			walk.foot=start
			walk.foot.y=walk.ground(start)
			if side==1:traces(id,gate,dir)
			var done=0
			for j in range(1,35):
				var dest=start+dir*side*.04*j
				var step=dest-walk.foot
				step.y=0.
				if walk.advance(step):done+=1;continue
				var v=walk.foot+step
				var hit=surfaces(v,walk.foot.y)
				var from_hit=surfaces(walk.foot,walk.foot.y)
				v.y=walk.ground(v)
				print("POINT ",JSON.stringify([id,side,[walk.foot.x,walk.foot.y,walk.foot.z],[v.x,v.y,v.z]]))
				print("STOP ",id," ",side," ",j," ",v," rise ",v.y-walk.foot.y," ",names(from_hit)," to ",names(hit))
				if walk.barrier(v):await impact(id,v)
				break
			print("WALK ",id," ",side," ",done)
			walk.leave()
		for j in [-1,1,0]:
			if j==0:
				world.cam.look_at_from_position(gate.at+dir*1.78+Vector3.UP*5.5,gate.at)
			elif j==-1 and id in [10,60]:
				world.cam.look_at_from_position(gate.at-dir*1.14+Vector3.UP*2.18,gate.at)
			else:
				world.cam.look_at_from_position(gate.at+dir*j*3.45+Vector3.UP*2.31,gate.at+Vector3.UP*.21)
			world.update_lod(true)
			world.atmosphere(1.)
			for i in 15:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(dst+"/g"+str(id)+"_"+str(j)+".jpg",.96)
	world.queue_free()
	for i in 4:await process_frame
	quit()

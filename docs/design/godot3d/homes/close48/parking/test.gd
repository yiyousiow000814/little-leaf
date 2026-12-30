extends SceneTree
const Sites=preload("res://terrain/places/park48.gd")
var world
var bad:=0
func _initialize():run.call_deferred()

func contact(pt:Vector3):
	var cast:=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*.19,pt-Vector3.UP*.35,1|8)
	var result=world.get_world_3d().direct_space_state.intersect_ray(cast)
	var floor_y:float=world.height_at(pt.x,pt.z)
	return maxf(floor_y,result.position.y) if result else floor_y

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	var places=world.get_node("places")
	var stream=world.get_node("crossings")
	for i in Sites.BAYS.size():
		var r:Array=Sites.BAYS[i]
		var center:=Sites.frame(r)
		var eye:=center.origin
		world.walk.enter(eye+Vector3.UP*1.51)
		world.walk.foot=eye
		for t in 720:
			await process_frame
			if t>12 and not places.waiting_at(eye) and places.uploading.is_empty() and places.results.is_empty() and places.work.is_empty():break
		world.walk.refresh()
		for t in 3:await physics_frame
		if not places.park48.live.has(i):
			print("MISSING ",i)
			bad+=1
			continue
		var holder=places.park48.live[i]
		var car:MeshInstance3D=holder.get_node("Parked")
		var pose:=car.global_transform
		var count:=0
		var peak:=0.
		var checks:=[]
		var sample:=PackedVector3Array()
		for pt in car.mesh.get_faces():
			if pt.y>.001:continue
			if sample.has(pt):continue
			sample.append(pt)
			var point:Vector3=pose*pt
			var err:float=point.y-contact(point)
			peak=maxf(peak,absf(err))
			checks.append(snappedf(err*1000,.01))
		# Query the real trim, mirrors and body. Exclude intentional tyre contact.
		var hitbox:=PhysicsShapeQueryParameters3D.new()
		var pts:=PackedVector3Array()
		for pt in car.mesh.get_faces():
			if pt.y>.12:pts.append(pt*r[3])
		var hull:=ConvexPolygonShape3D.new()
		hull.points=pts
		hitbox.shape=hull
		hitbox.transform=pose.orthonormalized()
		hitbox.collision_mask=1|8
		var solids:=PhysicsShapeQueryParameters3D.new()
		solids.collision_mask=16
		solids.transform=Transform3D(Basis(),pose.origin+Vector3.UP*.5)
		var ball:=SphereShape3D.new()
		ball.radius=.06
		solids.shape=ball
		var space=world.get_world_3d().direct_space_state
		var hits=space.intersect_shape(hitbox)
		var bodies=space.intersect_shape(solids)
		for hit in hits:
			print("OBSTACLE ",i," ",hit.collider.get_path())
		for tag in stream.loaded:
			for node in stream.loaded[tag].get_children():
				if not node is MultiMeshInstance3D or node.multimesh.mesh!=car.mesh:continue
				for j in node.multimesh.instance_count:
					var at:Vector3=node.multimesh.get_instance_transform(j).origin
					if at.distance_to(pose.origin)<2.2:count+=1
		if i==3:
			var walk=world.walk
			var path=[Vector2(-2.3,-.99),Vector2(-1.06,-.99),Vector2(-1.06,-1.71),Vector2(1.85,-1.71),Vector2(1.85,-2.75),Vector2(-1.,-2.75),Vector2(-1.,-3.59)]
			walk.foot=center*Vector3(-2.3,-.07,-.99)
			var back=path.duplicate()
			back.reverse()
			path.append_array(back)
			var walked:=0
			for dest in path:
				var pt:Vector3=center*Vector3(dest.x,0.,dest.y)
				var diff:Vector3=pt-walk.foot
				diff.y=0.
				var steps:=ceili(diff.length()/.04)
				var ok:=true
				for m in steps:
					if not walk.advance(diff/steps):
						ok=false
						break
					walked+=1
				print("STEP ",dest," ",ok," ",center.affine_inverse()*walk.foot)
				if not ok:
					bad+=1
					break
			print("STEPS ",walked)
		var up:=pose.basis.y.normalized()
		var slope:=Vector2(up.x,up.z).length()/up.y
		print("BAY ",i," ",pose.origin," grade ",snappedf(slope,.00001)," errors_mm ",checks," peak_mm ",snappedf(peak*1000,.01)," hits ",hits.size()," bodies ",bodies.size()," extra ",count)
		if holder.get_node_or_null("Bearing"):
			print("COURT ",i," ",holder.get_node("Bearing").mesh.get_faces().size()/3," faces")
		if peak>.005 or checks.size()!=8 or not hits.is_empty() or bodies.size()!=1 or count or slope>.05:bad+=1
		world.walk.leave()
	world.queue_free()
	for t in 6:await process_frame
	print("FAILURES ",bad)
	quit(1 if bad else 0)

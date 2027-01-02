extends SceneTree
## Test baked solids at the design stations. Include the trunk, omit furniture and NPCs.
func _initialize():
	call_deferred("run")

class Deck extends Node3D:
	# Keep the terrain fallback well below the walkway in this isolated test.
	func height_at(_x:float,_z:float):return -900.

func cross_routes(probes:Dictionary,out:String):
	var scene:=Deck.new()
	root.add_child(scene)
	var feet:=preload("res://terrain/footpath.gd").new(scene)
	var report:=FileAccess.open(out.path_join("travel.csv"),FileAccess.WRITE)
	report.store_line("route,direction,steps,first_blocked_sample,x,y,z")
	var failed:=0
	for key in probes:
		if not key.begins_with("route"):continue
		for direction in [1,-1]:
			var line:Array=probes[key]
			var step_count:=0
			var bad:=-1
			var index:=0 if direction==1 else line.size()-1
			var start:Array=line[index]
			feet.foot=Vector3(start[0],start[1],start[2])
			feet.foot.y=feet.ground(feet.foot)
			for j in range(index+direction,line.size() if direction==1 else -1,direction):
				var p:Array=line[j]
				var diff:=Vector3(p[0],feet.foot.y,p[2])-feet.foot
				var n:=maxi(1,ceili(diff.length()/.095))
				for t in range(n):
					if not feet.advance(diff/n):
						bad=j
						break
					step_count+=1
				if bad>=0:break
			# advance can slide along a collision. Verify that we really reached the end.
			var last:=line.size()-1 if direction==1 else 0
			var end_point:Array=line[last]
			if bad<0 and Vector2(feet.foot.x-end_point[0],feet.foot.z-end_point[2]).length()>.01:
				bad=last
			if bad>=0:failed+=1
			report.store_line("%s,%d,%d,%d,%.3f,%.3f,%.3f"%[key,direction,step_count,bad,feet.foot.x,feet.foot.y,feet.foot.z])
	report.close()
	scene.free()
	print("Continuous directional runs interrupted: ",failed)
	return failed

func run():
	var out:=OS.get_environment("CAFE_OUT")
	var probes=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("probes.json")))
	var village=preload("res://terrain/elder/village.gd").new()
	root.add_child(village)
	village.index_pages()
	# Build collision pages once in isolation so that the test does not depend
	# on the order in which routes happen to visit overlapping streaming cells.
	for i in village.pages.size():
		var page=village.pages[i]
		if page[3]==0:continue
		village.load_page(i)
		var shape:=ConcavePolygonShape3D.new()
		var faces:PackedVector3Array=village.live[i].mesh.get_faces()
		shape.set_faces(faces.slice(0,page[3]))
		shape.backface_collision=true
		var collision:=CollisionShape3D.new()
		collision.shape=shape
		var body:=StaticBody3D.new()
		body.add_child(collision)
		village.live[i].add_child(body)
	var bark:=StaticBody3D.new()
	bark.name="Bark"
	var trunk=preload("res://terrain/elder/main.gd").new()
	var hull:ConcavePolygonShape3D=trunk.read_mesh("trunk0").create_trimesh_shape()
	trunk.free()
	hull.backface_collision=true
	var tree_shape:=CollisionShape3D.new()
	tree_shape.shape=hull
	bark.add_child(tree_shape)
	root.add_child(bark)
	await physics_frame
	await physics_frame
	var space=village.get_world_3d().direct_space_state
	var q:=PhysicsRayQueryParameters3D.new()
	q.collision_mask=1
	var capsule:=CapsuleShape3D.new()
	capsule.height=1.27
	capsule.radius=.185
	var body_test:=PhysicsShapeQueryParameters3D.new()
	body_test.shape=capsule
	body_test.collision_mask=1
	var summary:=FileAccess.open(out.path_join("walk.csv"),FileAccess.WRITE)
	summary.store_line("section,stations,missing_floor,blocked,first_issue")
	var details:=FileAccess.open(out.path_join("points.csv"),FileAccess.WRITE)
	details.store_line("section,point,east,north,height,source")
	var bad:={}
	for key in probes:
		var miss:=0
		var blocked:=0
		var first:=""
		var sample:=-1
		for p in probes[key]:
			sample+=1
			var foot:=Vector3(p[0],p[1],p[2])
			q.from=foot+Vector3.UP*.276
			q.to=foot-Vector3.UP*.28
			var result=space.intersect_ray(q)
			if result.is_empty() or absf(result.normal.y)<.48:
				miss+=1
				details.store_line("%s,%s,%s,%s,%s,missing"%[key,sample,p[0],p[2],p[1]])
			else:
				body_test.transform=Transform3D(Basis.IDENTITY,result.position+Vector3.UP*.966)
				var contacts=space.intersect_shape(body_test,16)
				if contacts.is_empty():continue
				blocked+=1
				for hit in contacts:
					var source="bark" if hit.collider==bark else str(hit.collider.get_parent().name)
					details.store_line("%s,%s,%s,%s,%s,%s"%[key,sample,p[0],p[2],p[1],source])
				if first.is_empty():first="tree " if contacts[0].collider==bark else str(contacts[0].collider.get_parent().name)+" "
			if "(" not in first:first+=str(foot).replace(","," ")
		if miss+blocked>0:bad[key]=[miss,blocked]
		summary.store_line("%s,%s,%s,%s,%s"%[key,probes[key].size(),miss,blocked,first])
	summary.close()
	details.close()
	print("Probed ",probes.size()," sections, flagged ",bad.size())
	var interrupted=0
	if OS.get_cmdline_user_args().has("--travel"):interrupted=cross_routes(probes,out)
	bark.queue_free()
	village.queue_free()
	await process_frame
	quit(1 if interrupted or not bad.is_empty() else 0)

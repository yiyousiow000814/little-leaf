extends SceneTree
var world
var walker
var failures:=0
var n:=0
func _initialize():run.call_deferred()

func frame():
	world.update_lod()
	await process_frame

func step_curve(points:Array):
	var s:Vector3=points[0]
	walker.foot=s
	walker.refresh()
	await physics_frame
	await physics_frame
	var peak:=0.
	var steps:=0
	for j in range(1,points.size()):
		var d:Vector3=points[j]-points[j-1]
		d.y=0
		var count=ceili(d.length()/.089)
		for i in range(1,count+1):
			if steps%20==0:
				walker.refresh()
				await physics_frame
			var desired=points[j-1]+d*float(i)/count
			var vec=desired-walker.foot
			vec.y=0.
			var before=walker.foot
			if not walker.advance(vec):
				print("FAILED ",s," -> ",points[-1]," at ",walker.foot," next ",walker.ground(before+vec))
				failures+=1
				return
			peak=maxf(peak,absf(walker.foot.y-before.y))
			steps+=1
	if absf(walker.foot.y-points[-1].y)>.042:
		failures+=1
		print("LEVEL ",walker.foot," expected ",points[-1])
	print("walk ",s," -> ",walker.foot," peak ",peak," count ",steps)
	n+=1

func focus(p:Vector3):
	world.cam.position=p
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 900:
		await frame()
		if i%15!=14:continue
		places.focus(p)
		if i>=29 and places.active.size()>=places.wanted.size():break
	await physics_frame

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	walker=preload("res://terrain/footpath.gd").new(world)
	await focus(Vector3(26290,29,12069))
	for off in [0.,-.42,.42]:
		var x=26283.794+off
		var z=26296.194+off
		var start=Vector3(x,21.64+.095*off,12060.95)
		var end=Vector3(z,21.64-.095*off,12060.95)
		var path=[start,Vector3(x,26.87,12073.2),Vector3(z,26.87,12073.2),end]
		await step_curve(path)
		path.reverse()
		await step_curve(path)
	var hall=[Vector3(26282.8,21.5244,12030.13),Vector3(26285.97,21.91,12030.13),Vector3(26285.97,21.94,12060.95),Vector3(26283.794,21.63,12060.95),Vector3(26283.794,26.87,12073.2),Vector3(26296.194,26.87,12073.2),Vector3(26296.194,21.63,12060.95),Vector3(26292.12,21.945,12060.95)]
	await step_curve(hall)
	hall.reverse()
	await step_curve(hall)
	walker.foot=Vector3(26290,26.87,12073.2)
	walker.refresh()
	await physics_frame
	await physics_frame
	for x in [26289.0,26290.0,26291.0]:
		var probe=PhysicsRayQueryParameters3D.create(Vector3(x,24.,12073.2),Vector3(x,32.,12073.2),8)
		probe.hit_back_faces=true
		var hit=world.get_world_3d().direct_space_state.intersect_ray(probe)
		print("soffit ",x," ",hit.get("position"))
		if hit.is_empty() or absf(hit.position.y-26.62)>.005:failures+=1
	walker.leave()
	world.queue_free()
	for i in 6:await process_frame
	print("completed ",n," failures ",failures)
	quit(1 if failures else 0)

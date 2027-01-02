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
	await focus(Vector3(9333,68,7123))
	var tests=[
		[Vector3(9317,66.37,7108),Vector3(9322.70,65.08,7108)],
		[Vector3(9317,66.37,7159),Vector3(9323.10,65.08,7159)],
		[Vector3(9317,66.37,7126),Vector3(9319.1,66.37,7126),Vector3(9319.1,65.08,7144),Vector3(9322.95,65.08,7144)],
		[Vector3(9334,65.27,7093),Vector3(9327.25,65.08,7093)],
		[Vector3(9334,65.27,7093),Vector3(9339.40,65.42,7093)],
		[Vector3(9334,65.28,7141),Vector3(9339.24,65.42,7141)],
		[Vector3(9334,65.28,7141),Vector3(9327.44,65.08,7141)],
		[Vector3(9356.8,65.67,7133),Vector3(9354.22,65.42,7133)],
		[Vector3(9333.4,70.52,7173.1),Vector3(9333.4,65.24,7189),Vector3(9339.38,65.41,7189)],
	]
	for path in tests:
		await step_curve(path)
		path.reverse()
		await step_curve(path)
	walker.leave()
	world.queue_free()
	for i in 6:await process_frame
	print("completed ",n," failures ",failures)
	quit(1 if failures else 0)

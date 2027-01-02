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

	# Grid in the existing station kerb's reference frame. h0 is the
	# station-side deck, h1 is the running edge. Steer clear of roof posts.
	var routes=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	for row in routes:
		print("station ",row[0])
		var start=Vector3(row[1],row[2],row[3])
		var end=Vector3(row[4],row[5],row[6])
		await focus(start+3.*Vector3.UP)
		await step_curve([start,end])
		await step_curve([end,start])
	walker.leave()
	world.queue_free()
	for i in 6:await process_frame
	print("completed ",n," failures ",failures)
	quit(1 if failures else 0)

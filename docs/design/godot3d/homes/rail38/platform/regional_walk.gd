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
	var file=FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.READ)
	file.get_csv_line()
	var groups={}
	while not file.eof_reached():
		var r=file.get_csv_line()
		if r.size()<8 or int(r[1])>28:continue
		var s=r[0]
		var id=r[1]+"-"+r[2]
		var pos=Vector3(float(r[3]),float(r[5]),float(r[4]))
		var dir=(Vector3(float(r[6]),float(r[8]),float(r[7]))-pos).normalized()
		if not groups.has(s):groups[s]={}
		if not groups[s].has(id):groups[s][id]=[]
		groups[s][id].append([pos,dir])
	var filter=OS.get_cmdline_user_args().slice(1)
	for s in groups:
		var targets=groups[s]
		if filter.size() and not targets.keys()[0].split("-")[0] in filter:continue
		var a:Vector3=Vector3.ZERO
		for r in targets.values():a+=r[int(r.size()/2)][0]
		await focus(a/targets.size()+Vector3.UP*3.)
		for id in targets:
			var rows=targets[id]
			print("edge ",id," ",s)
			for rel in [.2,.5,.8]:
				var row=rows[roundi((rows.size()-1)*rel)]
				var pos:Vector3=row[0]
				var inward:Vector3=row[1]
				var start=pos+inward*1.32
				var end=pos+inward*.22
				walker.foot=start
				walker.refresh()
				await physics_frame
				await physics_frame
				var near=pos+inward*.03
				var ground=walker.ground(near)
				if absf(ground-pos.y)>.024:
					failures+=1
					print("COLLISION ",near," height ",ground)
				start.y=walker.ground(start)
				await step_curve([start,end])
				await step_curve([end,start])
	walker.leave()
	world.queue_free()
	for i in 6:await process_frame
	print("completed ",n," failures ",failures)
	quit(1 if failures else 0)

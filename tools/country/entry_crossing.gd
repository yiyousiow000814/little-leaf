extends SceneTree
## Straight-line physical screen only. A failure can require a turn or a step.
func _initialize():
	probe.call_deferred()

func probe():
	var args=OS.get_cmdline_user_args()
	var folder=args[0]
	var tasks=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("queue.json")))
	var retry=args.has("--retry")
	if retry:
		var prior=FileAccess.open(folder.path_join("crossing.csv"),FileAccess.READ)
		var pending={}
		while not prior.eof_reached():
			var row=prior.get_csv_line()
			if row.size()==18 and row[-1] in ["查阻挡或转弯","载入待核"]:pending[row[1]]=true
		tasks=tasks.filter(func(t):return pending.has(t[1]))
	var dest=FileAccess.open(folder.path_join("retry.csv" if retry else "crossing.csv"),FileAccess.WRITE)
	dest.store_csv_line(["地区","编号","退距","台阶","用途","离图门位米","目标门槛米","当前门底米","区域","中心X","中心Z","宽度","周边载入","正向直穿","逆向直穿","最大单步米","碰撞物","结果"])
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var places=world.get_node("places")
	var count=0
	var last=""
	var begin=Time.get_ticks_msec()
	for task in tasks:
		if not retry and args.size()>1 and count>=int(args[1]):break
		var out=PackedStringArray()
		for j in 7:out.append("" if task[j]==null else str(int(task[j])) if j in [2,3] else str(task[j]))
		var a=task[7]
		count+=1
		if not a:
			out.resize(17)
			out.append("缺入口")
			dest.store_csv_line(out)
			continue
		if last!=task[0] or count%100==0:
			print(count," ",task[0]," ",Time.get_ticks_msec()-begin,"ms")
			dest.flush()
			last=task[0]
		var o=Vector3(a[1],a[3],a[2])
		var axis=Vector3(a[4],0,a[5]).normalized()
		var into=axis.cross(Vector3.UP)
		world.cam.position=o+Vector3.UP*1.51
		world.walk.foot=o
		world.update_lod(retry)
		var budget=1200 if retry else 120
		for j in budget:
			for tick in 3:places._process(0.)
			if (not retry or j>=55) and places.active.size()>=places.wanted.size():break
			await process_frame
		world.walk.refresh()
		if retry:
			for j in 5:await physics_frame
		await physics_frame
		await physics_frame
		var ready=places.active.size()>=places.wanted.size()
		for v in [a[3],a[0],a[1],a[2],a[6],int(ready)]:out.append(str(v))
		var peak=0.
		var passed=0
		for sign_dir in [1,-1]:
			var start=o-into*.92*sign_dir
			world.walk.foot=start
			world.walk.foot.y=world.walk.ground(start)
			var ok=not world.walk.barrier(world.walk.foot) and absf(world.walk.foot.y-o.y)<.56
			for step in range(1,33):
				if not ok:break
				var delta=start+into*(1.84*sign_dir*step/32.)-world.walk.foot
				delta.y=0.
				var prev=world.walk.foot.y
				ok=world.walk.advance(delta)
				peak=maxf(peak,absf(world.walk.foot.y-prev))
			if ok:passed+=1
			out.append(str(int(ok)))
		out.append(str(snappedf(peak,.001)))
		out.append(str(world.walk.attached.size()))
		var status="直穿通过" if passed==2 else "查阻挡或转弯"
		if world.walk.attached.is_empty() or not ready:status="载入待核"
		out.append(status)
		dest.store_csv_line(out)
	dest.close()
	print("DONE ",count," ",Time.get_ticks_msec()-begin)
	world.queue_free()
	await process_frame
	quit()

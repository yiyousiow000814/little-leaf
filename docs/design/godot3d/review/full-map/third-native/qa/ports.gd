extends SceneTree
var w
var dst
var mode
var kit
var folder
var args
func _initialize():run.call_deferred()
func waitn(n):
	for i in n:await process_frame
func prepare():
	args=OS.get_cmdline_user_args()
	folder=args[0]
	mode=args[1]
	kit=args[2]
	dst=folder+"/"+mode+"-"+kit
	DirAccess.make_dir_recursive_absolute(dst)
	if mode not in ["stock","joint"]:quit(2);return
	seed(765)
	w=load("res://terrain/world.tscn").instantiate()
	root.add_child(w)
	w.set_process(false)
	w.manual=true
	w.cam.near=.045
	w.cam.fov=65
	w.sky.rate=0.
	w.sky.hour=14.
	w.sky.rain=0.
	w.sky.target_rain=0.
func view(a,b,h=14.):
	w.cam.look_at_from_position(a,b)
	w.sky.hour=h
	w.update_lod(true)
	w.sky.advance(0.)
	var p=w.get_node("places")
	var stable=0
	for i in 450:
		await process_frame
		w.update_lod()
		w.atmosphere(1.)
		if i%12==0:p.focus(w.cam.position)
		var ready=true
		for key in p.wanted:
			if not p.active.has(key):ready=false;break
		if ready:stable+=1
		else:stable=0
		if stable>=10:break
	if stable<10:print("TIMEOUT ",a)
func snap(id):
	await waitn(5)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(dst+"/"+id+".jpg",.96)
func end():
	w.queue_free()
	await waitn(5)
	quit()
var report
func save_rec(row):
	report.store_line(JSON.stringify(row))
	report.flush()
func run():
	prepare()
	report=FileAccess.open(dst+"/ports.jsonl",FileAccess.WRITE)
	var ship=w.get_node("boats")
	var plan=JSON.parse_string(FileAccess.get_file_as_string(args[3]))
	var types={}
	for rec in plan.boat_type_sentinels:types[int(rec.id)]=int(rec.model)
	await waitn(12)
	var seen=0
	var failed=[]
	for rec in ship.fleet:
		var a=rec.point+Vector3(.32,.41,.64)*rec.length
		ship.focus(a)
		await process_frame
		var slot=ship.afloat.get(rec.id)
		if not slot:
			failed.append(rec.id)
			continue
		var root_node=slot.root
		var valid=slot.lod==0 and slot.mirror==(ship.reflections and not rec.dry) and root_node.is_inside_tree() and (slot.has("cabin")==(rec.model in [5,16,20]))
		if not valid:failed.append(rec.id)
		save_rec({"id":rec.id,"point":str(rec.point),"model":rec.model,"pose":str(root_node.global_transform),"dry":rec.dry,"mirror":slot.mirror,"lod":slot.lod,"valid":valid,"room":slot.has("cabin"),"meshes":root_node.find_children("*","MeshInstance3D",true,false).size()})
		seen+=1
	print("CENSUS ",seen," failed ",failed)
	for rec in ship.fleet:
		if not types.has(rec.id):continue
		var axis=Vector3(.52,.29,-.84).normalized().rotated(Vector3.UP,rec.yaw)
		var aim=rec.point+Vector3.UP*rec.length*.105
		for dist in [minf(rec.length*1.21,rec.nearby*.86),rec.nearby*1.2,rec.middle*1.11]:
			var eye=aim+axis*dist
			for hour in [14.,20.]:
				await view(eye,aim,hour)
				var slot=ship.afloat.get(rec.id)
				if not slot:
					print("MISSING ",rec.id)
					continue
				var name="m%02d_%d_%d"%[rec.model,slot.lod,int(hour)]
				await snap(name)
				save_rec({"shot":name,"id":rec.id,"model":rec.model,"expected":types[rec.id],"eye":str(eye),"aim":str(aim),"lod":slot.lod,"mirror":slot.mirror,"dry":rec.dry,"hour":hour,"room":slot.has("cabin")})
		print("SEEN ",rec.model," #",rec.id)
	report.close()
	await end()

extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=preload("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.hour=14.
	w.sky.rate=0.
	w.cam.look_at_from_position(Vector3(7287.,65.8,8515.),Vector3(7283.,63.2,8511.))
	w.walk.foot=w.cam.position-Vector3.UP*1.7
	w.update_lod(true)
	for i in 120:
		if i%5==0:w.update_lod()
		await process_frame
	var holder=w.get_node("entries/wheat/Stone11090")
	var t=Transform3D.IDENTITY
	var house=holder.home
	var yard=holder.yard
	var failures=0
	var caps=0
	for i in 3:caps+=yard.get_node("repeat/cap_"+str(i)).multimesh.instance_count
	var grass=yard.get_node("grass").multimesh.instance_count
	var posts=yard.get_node("repeat/post").multimesh.instance_count
	print("caps ",caps," grass ",grass," posts ",posts," leaves ",yard.gates.size())
	if caps!=814 or grass!=66774 or posts!=8 or yard.gates.size()!=4:failures+=1
	for id in ["M1","M2"]:
		if house.is_open(id):failures+=1
	w.get_node("entries").set_process(false)
	w.walk.refresh()
	var tests=[]
	for id in holder.approaches:
		var center=holder.approaches[id]-Vector3.UP*1.3
		print(id,center)
		if id.ends_with("左"):
			var offset=Vector3(.771,0.,.637)*1.25
			var a=center-offset
			var b=center+offset
			tests.append([a.x,a.z,center.y,b.x,b.z])
			tests.append([b.x,b.z,center.y,a.x,a.z])
		yard.set_open(id,true,.1)
	await create_timer(.65).timeout
	for id in yard.gates:
		var n=yard.get_node("pieces").find_child(yard.gates[id][0],true,false)
		if not yard.is_open(id) or absf(rad_to_deg(n.rotation.y-yard._base[id])-yard.gates[id][1])>.01:failures+=1
	tests.append([7279.,8509.13,63.4,7277.07,8511.44])
	tests.append([7277.07,8511.44,62.6,7279.,8509.13])
	for shift in [-.28,.28]:
		for line in tests.slice(4,6):
			tests.append([line[0]+shift*.771,line[1]+shift*.637,line[2],line[3]+shift*.771,line[4]+shift*.637])
	for line in tests:
		var a=t*Vector3(line[0],line[2],line[1])
		var b=t*Vector3(line[3],line[2],line[4])
		w.walk.foot=a
		w.walk.foot.y=w.walk.ground(a)
		var peak=0.
		for j in range(161):
			var delta=a.lerp(b,j/160.)-w.walk.foot
			delta.y=0.
			var h=w.walk.foot.y
			if not w.walk.advance(delta):
				var dst=w.walk.foot+delta
				dst.y=w.walk.ground(dst)
				print("ray ",w.get_world_3d().direct_space_state.intersect_ray(w.walk.cast))
				w.walk.barrier(dst)
				var hits=w.get_world_3d().direct_space_state.intersect_shape(w.walk.probe,2)
				print("FAIL ",line," at ",t.affine_inverse()*dst," from ",h," to ",dst.y," ",hits.map(func(hit):return hit.collider.get_path()))
				failures+=1
				break
			peak=maxf(peak,absf(w.walk.foot.y-h))
		print("END ",t.affine_inverse()*w.walk.foot," peak ",peak)
	print("failures ",failures)
	w.queue_free()
	await process_frame
	quit(failures)

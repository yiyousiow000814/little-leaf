extends SceneTree
const DIR:="res://terrain/power/waste/"
const Site=preload("res://terrain/power/waste/site.gd")
var failures:=0

func _initialize():
	test.call_deferred()

func expect(ok:bool,label:String):
	if ok:return
	failures+=1
	push_error(label)

func test():
	var w=load("res://terrain/world.tscn").instantiate()
	root.add_child(w)
	w.set_process(false)
	var yard=w.get_node("utilities/waste")
	var eye:=Vector3(13680.,70.,6560.)
	w.cam.position=eye
	w.update_lod(true)
	yard.tick(eye,0.)
	for f in 50:await process_frame
	await physics_frame
	print("waste site: ",yard.site.modified," ",yard.site.adjusted)
	var root3=yard.active
	for name in yard.SHAPES:expect(root3.has_node("yard_"+name),"missing model "+name)
	expect(root3.get_node("Walk").get_child_count()>=250,"walkway and walls")
	print("walls, surfaces and objects ",root3.get_node("Walk").get_child_count()," rails ",root3.get_node("Guardrails").multimesh.instance_count)
	expect(yard.site.modified==55225,"terrain count")
	var data:=FileAccess.get_file_as_bytes(DIR+"height.f32").to_float32_array()
	var worst:=0.
	var mismatch:=0
	for k in data.size():
		if not is_nan(data[k]):
			var live:float=w.height_at(13455+k%500,6370+floori(k/500.))
			if absf(live-data[k])>.001:
				mismatch+=1
				if absf(live-data[k])>worst:print("new worst: ",13455+k%500," ",6370+floori(k/500.)," live ",live," expected ",data[k])
			worst=maxf(worst,absf(live-data[k]))
	print("maximum finished height error ",worst," bad ",mismatch)
	expect(worst<.001,"terrain mismatch")
	var outland=w.get_node("outland")
	for key in ["13460","13462","13463","13464","13465"]:
		var untouched=outland.active[key]
		expect(is_zero_approx(untouched.position.y),"unrelated shell shift "+key)
	var shell=outland.active["13461"]
	expect(is_equal_approx(shell.position.y,-8.),"house not seated")
	expect(not w.get_node("outland_ground").rows.has("13461"),"old apron")
	expect(is_equal_approx(shell.get_child(0).global_position.y,70.5),"lift gate")
	for row in outland.rooms.rooms.index:
		if str(row[0])=="13461":expect(is_equal_approx(row[2],70.5),"room")
	expect(yard.site.adjusted.size()==5,"all five legacy plot masks")
	for p in [Vector3(13664.,70.07,6584.53),Vector3(13604.12,68.77,6614.29)]:
		var q:=PhysicsRayQueryParameters3D.create(p,p-Vector3.UP*2.5,8)
		var hit=w.get_world_3d().direct_space_state.intersect_ray(q)
		print("eye ",p," floor ",hit.get("position"))
		expect(not hit.is_empty() and absf(p.y-hit.position.y-1.7)<.004,"floor")
	travel(w,root3.get_node("yard_road"))
	var quality=root.get_node("Quality")
	quality.use_preset("low",false)
	yard.tick(Vector3(13592.,344.,6850.),4.)
	for k in yard.detail:expect(not k.visible,"low detail at distance")
	quality.use_preset("medium",false)
	yard.tick(Vector3(13592.,344.,6850.),5.)
	for k in yard.detail:expect(k.visible,"medium detail")
	yard.tick(Vector3.ZERO,6.)
	expect(not yard.active,"release site")
	yard.tick(eye,7.)
	expect(yard.active!=null and yard.site.modified==55225,"reload with no double offset")
	w.free()
	print("waste failures ",failures)
	quit(1 if failures else 0)

func travel(world,node):
	var a:Array=node.mesh.surface_get_arrays(0)
	var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var last:=Vector3.ZERO
	var last_m:=INF
	var count:=0
	var buried:=0
	var worst:=0.
	var blocked:=0
	var misses:=0
	var fails:=0
	var max_grade:=0.
	var grade_at:=Vector2.ZERO
	var above:=0
	var lowest:=0.
	var exposed:=0
	var edge:=0.
	var spans:={}
	var shoulders:=0
	for k in p.size():
		if absf(uv[k].y)>=2.7:
			shoulders+=1
			var pos:Vector3=node.to_global(p[k])
			var gap:float=pos.y-world.height_at(pos.x,pos.z)
			if gap>.25:above+=1
			if gap<-.01:exposed+=1
			lowest=minf(lowest,gap)
			edge=maxf(edge,gap)
		if absf(uv[k].y)>.001:continue
		var to:Vector3=node.to_global(p[k])
		var d:=last.distance_to(to)
		var n:=ceili(d/.22) if d<2.3 and uv[k].x>last_m else 1
		var horizontal:=Vector2(to.x-last.x,to.z-last.z).length()
		if n>1 and absf(last.y-to.y)/horizontal>max_grade:
			max_grade=absf(last.y-to.y)/horizontal
			grade_at=Site.local(to)
		if n==1:
			world.walk.foot=to
			world.walk.foot.y=world.walk.ground(to)
		for j in n:
			var at:=to.lerp(last,float(n-1-j)/n)
			var step:Vector3=at-world.walk.foot
			step.y=0.
			if not world.walk.advance(step):
				if fails<6:print("advance fails: ",Site.local(at)," from ",world.walk.foot)
				fails+=1
				world.walk.foot=at
			var ground:float=world.height_at(at.x,at.z)
			var delta:=ground-at.y
			worst=maxf(worst,delta)
			if delta>.01:
				buried+=1
				if buried<=4:print("covered ",at," ",Site.local(at)," by ",delta)
			if world.walk.barrier(at):
				blocked+=1
				var cell:=Site.local(at).snapped(Vector2(5.,5.))
				spans[cell]=spans.get(cell,0)+1
				if blocked<=4:print("blocked ",at," ",Site.local(at))
			var floor_y:float=world.walk.ground(at)
			if absf(floor_y-at.y)>.28:
				misses+=1
				if misses<=4:print("missed ",at," ",Site.local(at)," y ",floor_y)
			count+=1
		last=to
		last_m=uv[k].x
	print("blocked spans ",spans," step failures ",fails," max_grade ",max_grade," at ",grade_at)
	print("edge gap above count ",above," worst ",edge," exposed ",exposed," worst ",lowest)
	expect(max_grade<.11,"road grade")
	expect(shoulders==1222 and exposed==0,"shoulders through terrain")
	expect(node.get_node("Shoulders").mesh.surface_get_array_len(0)>7000 and edge<1.36,"shoulder supports")
	expect(count==6029 and fails+blocked+misses+buried==0,"road discontinuity")
	print("samples ",count," covered ",buried," worst ",worst," blocked ",blocked," misses ",misses)

extends SceneTree
## Exact author Rig/Petals + production Quality and atlas. No production world or rendering.
const Rig=preload("res://terrain/worldlight.gd")
const P=preload("res://terrain/sakura_stop/petals.gd")
var failures:Array=[]
var traces:Array=[]
var baseline:Array=[]
func need(ok:bool, what:String)->void:
	if not ok:failures.append(what)
func marks(r)->Array:
	var result:Array=[]
	for shader in r.DAY_SWITCHED:
		result.append(shader.code.begins_with(r.DAY_MARK))
	return result
func state(r, tag:String)->Dictionary:
	var m=marks(r)
	return {"tag":tag,"frame":Engine.get_process_frames(),"lit":r.day_lit,"shut":r.day_shut,"busy":r.day_busy,"marks":m}
func check_codes(r)->void:
	for i in r.DAY_SWITCHED.size():
		var expected:String=(r.DAY_MARK if i<r.day_lit else "")+baseline[i]
		need(r.DAY_SWITCHED[i].code==expected,"shader code mismatch at "+str(i)+" lit "+str(r.day_lit))
func call_(r,on:bool,tag:String)->void:
	var ret:bool=r.day_switch(on)
	traces.append(state(r,tag))
	need(ret==(r.day_lit==5),"return mismatch "+tag)
	check_codes(r)
func dispose(r)->void:
	r._exit_tree()
	check_codes(r)
	need(r.day_lit==0,"exit leaves lit shaders")
	r.sun.free();r.moon.free();r.drops.free();r.free()
func _initialize()->void:go.call_deferred()
func go()->void:
	var q=root.get_node_or_null("Quality")
	if q==null:
		q=load("res://quality/quality.gd").new()
		q.name="Quality";root.add_child(q)
	var r=Rig.new()
	for shader in r.DAY_SWITCHED:
		baseline.append(shader.code)
		need(not shader.code.is_empty(),"headless shader code empty")
		need(not shader.code.begins_with(r.DAY_MARK),"initial code already marked")
	need(baseline.size()==5,"not five resources")
	# Simulate one call per process frame, then two invocations in one frame.
	for i in 5:
		call_(r,true,"on-"+str(i+1))
		need(r.day_lit==i+1,"startup order")
		await process_frame
	for i in 30:
		call_(r,false,"short-off-"+str(i+1))
		need(r.day_lit==5,"shader removed before 31st call")
		await process_frame
	call_(r,true,"short-reentry");need(r.day_lit==5 and r.day_shut==0 and not r.day_busy,"short reentry churn")
	for i in 30:
		call_(r,false,"off-"+str(i+1));await process_frame
	var f:=Engine.get_process_frames()
	call_(r,false,"double-off-31");call_(r,false,"double-off-32")
	need(Engine.get_process_frames()==f and r.day_lit==3,"two calls not two changes in same frame")
	await process_frame
	call_(r,true,"double-on-1");call_(r,true,"double-on-2")
	need(r.day_lit==5 and not r.day_busy,"partial reentry did not restore")
	for i in 35:
		call_(r,false,"full-off-"+str(i+1))
		need(r.day_lit==(5 if i<30 else 34-i),"full-off count")
		await process_frame
	need(not r.day_busy and r.day_shut==31,"off latch")
	for i in 5:call_(r,true,"full-reentry-"+str(i+1))
	need(r.day_lit==5,"full reentry")
	dispose(r)
	# Exact current atlas (57 regions), actual author's day_colour function.
	var fp:=FileAccess.open("res://terrain/places/index.bin",FileAccess.READ)
	var n:=fp.get_32();var packed:=fp.get_32()
	var idx=JSON.parse_string(fp.get_buffer(packed).decompress(n,FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
	fp.close()
	var zones:Dictionary={}
	for key in idx[1]:
		var a=idx[1][key]
		zones[key]=Rect2(a[0][0],a[0][1],a[1][0],a[1][1])
	need(zones.size()==57,"atlas region count")
	var gates:Array=[]
	var seven=["fogport","dukou","huwei","qiaotou","dongcha","crane","cherry"]
	for key in seven+["maple","leaf","wheat"]:
		for trip in [[14.,0.],[20.,0.],[7.75,0.],[14.,.175],[14.,.35]]:
			r=Rig.new()
			r.day_regions=zones;r.wheat_region=zones.wheat;r.leaf_region=zones.leaf
			var point:Vector2=zones[key].get_center()
			var town:float=1.-smoothstep(0.,125.,r.palette.signed_gap(point,zones.leaf))
			r.last_eye=Vector3(point.x,0.,point.y);r.hour=trip[0];r.rain=trip[1];r.dusk=.2
			for i in 5:r.day_colour(town)
			var enabled:bool=seven.has(key) and trip[0]<18. and trip[1]<.35
			need(r.day_lit==(5 if enabled else 0),"actual day gate mismatch "+str(key)+" "+str(trip))
			check_codes(r)
			gates.append({"region":key,"hour":trip[0],"rain":trip[1],"lit":r.day_lit,"expected":5 if enabled else 0})
			dispose(r)
	# Production quality and exact source petal unit with synthetic sample positions (not station inventory).
	q.choose("plants",2,false)
	var owner=Node3D.new();root.add_child(owner)
	var p=P.new(q,740)
	p.settle(owner,[Vector3(1,0,0),Vector3(2,0,0),Vector3(26,0,0)])
	p.drift(owner,AABB(Vector3(0,0,0),Vector3(24,6,8)),4)
	var petals:Array=[]
	var ground:=[10.,15.,20.,28.]
	var air:=[14.,21.,28.,39.2]
	for step in 4:
		q.choose("plants",step,false)
		await process_frame
		var counts:=[0,0]
		for m in owner.get_children():
			var multi:MultiMesh=m.multimesh
			var mat:ShaderMaterial=multi.mesh.surface_get_material(0)
			var flying:bool=float(mat.get_shader_parameter("fall"))>.5
			var k:=int(flying)
			counts[k]+=multi.instance_count
			var end:float=air[step] if flying else ground[step]
			var want:float=end-(7.1 if flying else 3.55)
			var faces:int=multi.mesh.surface_get_array_index_len(0)
			if faces<=0:faces=multi.mesh.surface_get_array_len(0)
			need(faces==36 and is_equal_approx(m.visibility_range_end,end),"petal triangles/range")
			need(is_equal_approx(float(mat.get_shader_parameter("reach")),want),"petal shader fade")
			need(m.has_meta("quality_range") and m.get_meta("quality_range")[0]=="plants" and m.cast_shadow==0 and is_equal_approx(m.extra_cull_margin,6.),"petal quality/geometry metadata")
			petals.append({"step":step,"flying":flying,"instances":multi.instance_count,"end_m":m.visibility_range_end,"fade_end_m":mat.get_shader_parameter("reach"),"triangles":faces/3})
		need(counts==[3,4],"petal instance census altered by selector")
	# Do not persist user settings; this is a disposable fixture.
	q.choose("plants",2,false)
	owner.free();p=null
	var result={"headless_only":true,"switch_calls":traces,"gates":gates,"petal_synthetic":petals,"failures":failures,"actual_atlas_regions":zones.size(),"baseline_shader_sha256":baseline.map(func(s):return s.sha256_text())}
	print("V3 UNIT ",JSON.stringify({"switch_calls":traces.size(),"gate_cases":gates.size(),"petal_rows":petals.size(),"failures":failures}))
	var result_path:=OS.get_cmdline_user_args()[0]
	FileAccess.open(result_path,FileAccess.WRITE).store_string(JSON.stringify(result,"  "))
	quit(0 if failures.is_empty() else 1)

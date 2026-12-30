extends SceneTree
## Godot --headless --path game --script <absolute path to this file>
const Lamps = preload("res://terrain/places/world_lamps.gd")
var rig
var failed := 0

func _initialize():
	call_deferred("run")

func require(ok: bool, context: String):
	if not ok:
		failed+=1
		push_error(context)

func fixture(rows: Dictionary):
	if rig:rig.free()
	rig=Lamps.new()
	root.add_child(rig)
	rig.setup(rows)

func enabled() -> int:
	var n := 0
	for light in rig.pool:
		require(not light.shadow_enabled,"Unexpected lamp shadow")
		if light.visible:n+=1
	return n

func run():
	var q=root.get_node("Quality")
	q.use_preset("high",false)
	# Test the two eight-metre blends in isolation.
	fixture({"new":[[0,0,0,0,0,1,"",0,4,0,"0"]],"old":[]})
	for d in [0.,37.,41.,45.,141.,146.,150.,180.]:
		rig.update(Vector3(d,4.,0.),18.8)
		var wanted := 1.-smoothstep(37.,45.,d)
		require(is_equal_approx(rig.pool[0].light_energy/rig.POWER,wanted),"45 m crossover")
		require(rig.visible_ground==int(d>37. and d<150.),"Ground placement")
		require(is_equal_approx(rig.ground_strength,(1.-wanted)*(1.-smoothstep(142.,150.,d))),"Warm pool crossover")
		print("range_m=",d," beam=",rig.pool[0].light_energy/rig.POWER," ground_count=",rig.visible_ground," ground_weight=",rig.ground_strength)
	# A dense synthetic street exercises all budget limits in a stationary view.
	var dense := []
	for i in 20:dense.append([i,1,0,0,0,1,"",i,4,0,float(i)])
	fixture({"new":dense,"old":[],"wear":{"0":"out","1":"weakA","2":"weakB"}})
	rig.update(Vector3.ZERO,22.)
	for level in ["low","medium","high","best"]:
		q.use_preset(level,false)
		var cap: int={"low":6,"medium":9,"high":12,"best":12}[level]
		var beams:=enabled()
		var near: Array=rig.nearby.keys()
		require(beams==cap and near==range(1,cap+1),"Nearest budget "+level)
		print(level," nearest=",near," actual=",beams," ground_count=",rig.visible_ground)
	require(absf(rig.level(1)-.55)<.0001 and rig.level(0)==0.,"Old lamp state")
	rig.update(Vector3.ZERO,18.)
	require(rig.level(4)!=rig.level(5),"Staggered dusk")
	print("18:00 neighbours=",rig.level(4),",",rig.level(5))
	rig.update(Vector3.ZERO,12.)
	require(enabled()==0 and not rig.dots.visible and rig.visible_ground==0,"Midday")
	rig.update(Vector3.ZERO,5.)
	require(enabled()==12,"Before dawn")
	rig.update(Vector3(1000.,0.,0.),22.)
	require(enabled()==0 and rig.visible_ground==0,"Leave street")
	if FileAccess.file_exists(Lamps.DATA):
		var data: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Lamps.DATA))
		fixture(data)
		var skipped: Array = data.get("skip",[])
		require(rig.points.size()==data["new"].size()+data["old"].size()-skipped.size(),"Skipped lamp count")
		require(data["new"].size()==2710,"New lamp count")
		var seen := {}
		var total := 0
		var peak := 0
		for i in rig.points.size():
			var p: Vector3=rig.points[i]
			var foot: Vector3 = rig.feet[i]
			var key:=Vector2i(roundi(foot.x*10.),roundi(foot.z*10.))
			require(not seen.has(key),"Duplicated lamp "+str(key))
			seen[key]=i
			rig.update(p,18.8)
			if rig.strengths[i]>0.:
				require(rig.nearby.has(i),"Unreachable lamp "+str(key))
				require(rig.nearby.size()<=12 and enabled()<=12,"Street budget at "+str(key))
				total+=1
			else:
				require(not rig.nearby.has(i),"Faulty bulb energized")
			peak=maxi(peak,rig.nearby.size())
		for xz in [[89834,70905],[89655,70936],[89465,70957],[89276,70980],[89087,71003],[88897,71032],[88521,71095],[88334,71124],[88407,71111],[89361,71171]]:
			var id: int=seen.get(Vector2i(xz[0],xz[1]),-1)
			require(id>=0 and rig.strengths[id]>0,"Station lamp missing "+str(xz))
		var old_count := 0
		var new_count := 0
		for row in data["new"]:
			if not row[10] in skipped:new_count+=1
		for row in data["old"]:
			if not row[10] in skipped:old_count+=1
		print("new=",new_count,"/",data["new"].size()," old=",old_count,"/",data["old"].size()," deferred=",skipped)
		print("installed=",rig.points.size()," working=",total," out=",rig.points.size()-total," max_near=",peak)
	else:
		require(false,"Survey not installed")
	rig.free()
	print("Failures=",failed)
	quit(0 if failed==0 else 1)

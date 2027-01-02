extends SceneTree
const Lamps=preload("res://terrain/places/world_lamps.gd")
const Styles=preload("res://terrain/places/lamp_styles.gd")
const MODELS=preload("res://terrain/petals/models.gd")
const COUNT={"小叶镇_大街_高":54,"小叶镇_大街_低":1,"星川_步行街_低":4,"灯河港_街上_高":1,"灯河港_街上_低":17}

func _initialize():
	call_deferred("run")

func run():
	var game:=Lamps.new()
	root.add_child(game)
	game.install()
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Lamps.DATA))
	var rows:Array=(data["new"]+data["old"]).filter(func(row):return not row[10] in data.skip)
	var installed:=Styles.active_ids()
	var requested:=COUNT.duplicate()
	if "--lamp-star-preview" in OS.get_cmdline_user_args():requested["星川_步行街_低"]=25
	if "--lamp-baseline" in OS.get_cmdline_user_args():requested.clear()
	var counts:={}
	var emitters:=0
	var samples:=[]
	var cuts:=preload("res://terrain/places/lamp_shifts.gd").new()
	var removed:={}
	for file in cuts.index.values():
		for chunk in file.values():
			for span in chunk[1]:
				if span[3]!=null:continue
				var id:=int(span[2])
				removed[id]=removed.get(id,0)+int(span[1])
	for i in rows.size():
		var r:Array=rows[i]
		var id:=int(r[10])
		var base:=Vector3(r[0],r[1],r[2])
		assert(base==game.feet[i])
		if not installed.has(id):
			assert(not game.photometry.has(i))
			assert(game.points[i]==Vector3(r[7],r[8],r[9]))
			continue
		var style:String=installed[id][0]
		if id>=10000:
			var old_faces:int={"leaf":98,"star":282,"fogport":270}[r[6]]
			if id==12460:old_faces=297
			assert(removed.get(id)==old_faces)
		counts[style]=counts.get(style,0)+1
		var axis:=Vector3(cos(installed[id][1]),0.,sin(installed[id][1]))
		var mounted:=MODELS.pose(base,installed[id][1])
		assert(mounted.basis.z.is_equal_approx(axis))
		var sources:Array=game.models.lights(style)
		emitters+=sources.size()
		var eye:=base+Vector3.UP*1.7+axis*2.
		samples.append(eye)
		game.update(eye,14.)
		assert(not game.dots.visible and game.visible_ground==0)
		for light in game.pool:assert(not light.visible)
		var found:=0
		for cell in game.geometry.street_models.values():
			for patch in cell:
				if patch[0]==base:
					found+=1
					assert(patch[1].multimesh.mesh==game.models.mesh(style,false))
					assert(patch[2]==style)
					assert(patch[1].get_child_count()==int(r[6]!="star"))
		assert(found==1)
		game.update(eye,22.)
		if id==12460:assert(game.strengths[i]==0.)
		for e in sources:
			var source:=base+Vector3.UP*float(e.p[1])+axis*float(e.p[2])
			var n:=0
			for light in game.pool:
				if light.visible and light.position.distance_to(source)<.008:
					assert(is_equal_approx(light.omni_range,float(e.r)))
					assert(is_equal_approx(light.light_energy,float(e.e)*game.strengths[i]))
					assert(light.light_color.is_equal_approx(Color(e.c)))
					n+=1
			assert(n==int(id!=12460))
		game.update(eye+axis*28.,22.)
		for cell in game.geometry.street_models.values():
			for patch in cell:
				if patch[0]==base:
					assert(patch[1].multimesh.mesh==game.models.mesh(style,true))
	assert(counts==requested and game.photometry.size()==emitters)
	print(counts," slots=",emitters," unchanged=",rows.size()-installed.size())
	for quality in ["low","medium","high","best"]:
		root.get_node("Quality").use_preset(quality,false)
		var peak:=0
		for eye in samples:
			game.update(eye,22.)
			var live:=0
			for light in game.pool:
				if light.visible:live+=1
			assert(live<=game.budget)
			peak=maxi(peak,live)
		print(quality," peak=",peak," limit=",game.budget)
	game.free()
	print("PASS")
	quit()

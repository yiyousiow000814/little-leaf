extends "res://tests/diagnostics/profile_dense_cleaning.gd"
## EXT09. Same synthetic production motion path as dense cleaning.
## Run headless in a staged test project. No rendered-frame or GPU claims.
const SAMPLES=300
const SCALES=[1,2,5,10]

func run():
	var rows=[]
	# Vary one dimension at a time, with the same first five cleaners and
	# first six obstacles. Reverse the second pass to expose warm-order bias.
	var cases=[[5,6],[52,6]]
	for factor in SCALES.slice(1):
		cases.append([5*factor,6])
		cases.append([5,6*factor])
	for trial in 2:
		for counts in cases:
			var row=measure(counts[0],counts[1])
			if row.is_empty():
				printerr("Motion fixture lost staff or furniture: ",counts)
				quit(1)
				return
			row.trial=trial
			rows.append(row)
		cases.reverse()
	print("MOTION_SCALING_RESULT ",JSON.stringify({
		"engine":Engine.get_version_info().string,"cpu":OS.get_processor_name(),
		"mode":"CPU update_motion only, static sweeping poses, fixed 18x18 floor",
		"samples":SAMPLES,"rows":rows}))
	quit()

func measure(actors:int,chairs:int)->Dictionary:
	var fixture=Fixture.new()
	root.add_child(fixture)
	var model=fixture.model
	model.items.clear()
	model.dining_sets.clear()
	model.customers.clear()
	model.owned_parcels.assign(Model.PARCEL_IDS)
	model._sync_floor_bounds()
	# Distinct obstacle strip x=10..17. No chair shares a cell with a sweep.
	for i in chairs:
		var z=floori(i/4.0)
		model.items.append({"id":i+1,"kind":"chair","x":10+2*(i%4)+z%2,"z":z,"rot":0})
	model.revision+=1
	for i in actors:
		var pos=Vector2(1.5+i%8,1.5+2*floori(i/8.0))
		fixture.staff_states.append({"pos":pos,"art_action":"sweeping","art_target":pos+Vector2.DOWN*1.15,
			"art_phase":.32,"art_payload":"none","art_tool":"broom"})
	var art=Art.new()
	art.hide()
	art.game=fixture
	fixture.add_child(art)
	art.set_process(false)
	var row={"actors":actors,"chairs":chairs}
	var start=Time.get_ticks_usec()
	art.update_motion(1.0/60)
	row.first_update_us=Time.get_ticks_usec()-start
	for frame in 59:art.update_motion(1.0/60)
	for invalidate in [false,true]:
		var samples=PackedInt64Array()
		samples.resize(SAMPLES)
		var memory=OS.get_static_memory_usage()
		for frame in SAMPLES:
			if invalidate:model.revision+=1
			start=Time.get_ticks_usec()
			art.update_motion(1.0/60)
			samples[frame]=Time.get_ticks_usec()-start
		var change=OS.get_static_memory_usage()-memory
		var ordered=samples.duplicate()
		ordered.sort()
		row["revision_each_tick" if invalidate else "warm"]={
			"median_us":(ordered[149]+ordered[150])/2.0,
			"p95_us":ordered[284],"p99_us":ordered[296],
			"process_static_delta_bytes":change if memory>0 else null,"samples_us":Array(samples)}
	var valid=model.items.size()==chairs and art.stance_offsets.size()==actors
	for i in actors:
		var key="staff_%s"%i
		valid=valid and art.stance_offsets.has(key) and art.stance_offsets[key].is_finite()
	fixture.free()
	return row if valid else {}

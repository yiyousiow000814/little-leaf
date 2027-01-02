extends SceneTree

const Traces = preload("res://town/traces.gd")
const STREET = preload("res://terrain/rooms/decor/station.gd").STREET

func _initialize():
	run.call_deferred()

func run():
	var traces = Traces.new()
	var areas = 0
	var houses = 0
	var occupied = 0
	var kept = 0
	var off = 0
	var grips = 0
	var prior = 0
	var shifts = 0
	var per_kind = {}
	var omitted = {}
	var disabled = {}
	var categories = [0,0,0,0,0]
	var out_dir := ""
	var report: FileAccess
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--report-dir="):
			out_dir = arg.trim_prefix("--report-dir=")
			report = FileAccess.open(out_dir.path_join("districts.csv"),FileAccess.WRITE)
			assert(report)
			report.store_csv_line(["district","houses","rows","previously_off","new_off","of_which_grips","retained","entry","linen","cook","trade","home","retained_houses","adjusted"])
	for f in DirAccess.get_files_at(Traces.DIR):
		if not f.ends_with(".json") or f == "marks.json":
			continue
		var slug = f.get_basename()
		var records = JSON.parse_string(FileAccess.get_file_as_string(Traces.DIR+f))
		traces._load_district(slug)
		areas += 1
		houses += records.size()
		var counts = [0,0,0,0,0]
		var local_prior = 0
		var local_off = 0
		var local_grips = 0
		var local_kept = 0
		var local_occupied = 0
		var local_shifts = 0
		for id in records:
			var house = Node3D.new()
			root.add_child(house)
			traces.place(house,slug,id)
			if slug == "leaf" and id in STREET:
				local_prior += records[id].size()
				for row in records[id]:
					omitted[row[0]] = omitted.get(row[0],0)+1
				assert(not traces.plans.has(id) and house.get_child_count()==0)
				house.free()
				continue
			assert(traces.plans[id] == records[id])
			var n = 0
			var adjustments = {}
			for shift in traces.mounts.get(slug,{}).get(id,[]):
				var index = int(shift[0])
				assert(records[id][index][0]==shift[1])
				assert(not adjustments.has(index))
				adjustments[index] = shift
			for i in records[id].size():
				var item = records[id][i]
				var k = item[0]
				if not Traces.USEFUL.has(k):
					local_off += 1
					disabled[k] = disabled.get(k,0)+1
					if k.begins_with("Z/grip"):
						local_grips += 1
					assert(not traces.cache.has(k))
					continue
				var node = house.get_child(n)
				assert(node.mesh==traces.cache[k])
				var expected = Vector3(item[1],item[2],item[3])
				if adjustments.has(i):
					var correction = adjustments[i]
					expected += Vector3(-sin(item[4])*correction[2],correction[3],-cos(item[4])*correction[2])
					if correction.size()==6:
						expected += Vector3(correction[4],0,correction[5])
					local_shifts += 1
				assert(expected.distance_to(node.position)<.0001)
				assert(node.basis.is_equal_approx(Basis(Vector3.UP,item[4])))
				counts[Traces.USEFUL[k]] += 1
				per_kind[k] = per_kind.get(k,0)+1
				n += 1
			assert(house.get_child_count()==n)
			local_kept += n
			if n>0:
				local_occupied += 1
			house.free()
		kept += local_kept
		off += local_off
		occupied += local_occupied
		grips += local_grips
		prior += local_prior
		shifts += local_shifts
		for i in counts.size():
			categories[i] += counts[i]
		if report:
			report.store_csv_line(PackedStringArray([slug,records.size(),local_prior+local_off+local_kept,
				local_prior,local_off,local_grips,local_kept]+counts+[local_occupied,local_shifts]))
	assert(areas==56 and houses==13065 and occupied==3572)
	assert(prior==33 and kept==3885 and off==22975 and grips==122)
	assert(categories==[1140,609,697,994,445])
	assert(not traces.has_method("on_leaves"))
	assert(traces.cache.size()==Traces.USEFUL.size() and traces.cache.size()==150)
	for k in Traces.USEFUL:
		assert(traces.cache.has(k) and not k.begins_with("Z/"))
	for k in ["N/brolly","M/floor_umbrella","A/linen","W/gloves","Y/handles","Y/bamboo","Y/borrowed","M/storage_sweets"]:
		assert(per_kind[k]>0)
	for k in ["W/hand","F/prints","F/worn","F/shavings","F/puddle","Z/grip_flour","M/floor_sugar","M/floor_polish"]:
		assert(not traces.cache.has(k))
	if report:
		report.close()
		var types = FileAccess.open(out_dir.path_join("types.csv"),FileAccess.WRITE)
		assert(types)
		types.store_csv_line(["kind","previously_off","new_off","retained","category"])
		var names = traces.spans.keys()
		names.sort()
		for k in names:
			var label = ""
			if Traces.USEFUL.has(k):
				label = ["entry","linen","cook","trade","home"][Traces.USEFUL[k]]
			types.store_csv_line(PackedStringArray([k,omitted.get(k,0),disabled.get(k,0),per_kind.get(k,0),label]))
		types.close()
	print("Trace check: ",areas," areas, ",houses," homes, ",occupied," with working additions, ",prior," previously disabled, ",off," newly disabled incl. ",grips," grips")
	print("Kept: ",kept," ",categories,", ",shifts," adjustments, ",traces.cache.size()," of ",traces.spans.size()," meshes")
	quit()

extends SceneTree
## Invoke the official near-page assembler on every indexed lamp source.
## Intercept the migration in situ to verify untouched neighbours and exact
## rigid movement, including split pages and the two cross-town lamp pairs.
var bad := 0

class Probe:
	var moves
	var index := {}
	var failures := 0
	var ids := {}
	var removed := {}
	var seen := {}
	var changed := 0
	var deleted := 0
	var clones := {}
	var samples := {}
	var dump: FileAccess

	func check(flag, message):
		if not flag:
			failures += 1
			if failures <= 3: push_error(str(message))

	func apply(path, at, geometry):
		var batch = moves.index[path][at]
		seen[path+"#"+str(at)] = true
		var before: Array = geometry.duplicate(true)
		if before[0].size()!=int(batch[0])*36:
			print("OFFSET ",path," ",at," ",int(batch[0]),"->",before[0].size()/36)
			var tmp=FileAccess.open(OS.get_environment("LAMP_SAMPLE")+str(at),FileAccess.WRITE)
			tmp.store_buffer(geometry[0])
			tmp.close()
		moves.apply(path,at,geometry)
		var read := 0
		var write := 0
		for row in batch[1]:
			var i := int(row[2])
			var first := int(row[0])
			var length := int(row[1])
			for c in 3:
				var stride := 48 if c==2 else 36
				check(before[c].slice(read*stride,first*stride)==geometry[c].slice(write*stride,(write+first-read)*stride),[path,at,i,"adjacent"])
			write += first-read
			read = first+length
			var ref: PackedVector3Array = before[0].slice(first*36,read*36).to_vector3_array()
			if not ref.is_empty():
				var box=AABB(ref[0],Vector3.ZERO)
				for p in ref: box=box.expand(p)
				if i in samples: box=box.merge(samples[i])
				samples[i]=box
			if row[3]==null:
				if i<0: clones[-i] = true
				else: removed[i] = true
				deleted += length
				continue
			ids[i] = true
			changed += length
			for c in [1,2]:
				var stride := 48 if c==2 else 36
				check(before[c].slice(first*stride,read*stride)==geometry[c].slice(write*stride,(write+length)*stride),[path,at,i,"attributes"])
			var old: PackedVector3Array = before[0].slice(first*36,read*36).to_vector3_array()
			var now: PackedVector3Array = geometry[0].slice(write*36,(write+length)*36).to_vector3_array()
			check(old.size()==now.size(),[path,at,i,"size"])
			for j in mini(old.size(),now.size()):
				if now[j] != old[j]+row[3]:
					check(false,[path,at,i,"position",now[j],old[j],row[3]])
					break
			if "town_traffic" in path or ("junctions.bin" in path and at in [1178942,1252804,1673863,1765530,1981898,2587098]):
				dump.store_32(i)
				dump.store_32(length)
				dump.store_buffer(now.to_byte_array())
			write += length
		for c in 3:
			var stride := 48 if c==2 else 36
			check(before[c].slice(read*stride)==geometry[c].slice(write*stride),[path,at,"tail"])

func _initialize():
	call_deferred("run")

func run():
	var places = preload("res://terrain/places/main.gd").new()
	places.set_process(false)
	root.add_child(places)
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	var probe=Probe.new()
	probe.moves=places.lamp_shifts
	probe.index=probe.moves.index
	probe.dump=FileAccess.open(OS.get_environment("LAMP_SAMPLE"),FileAccess.WRITE)
	places.lamp_shifts=probe
	var files={}
	for cell in places.cells:
		if cell[1]==3: continue
		atlas.seek(cell[2]+cell[3])
		var records=atlas.get_buffer(16*cell[4]).to_int32_array()
		var batch=PackedInt32Array()
		for k in range(0,records.size(),4):
			if probe.moves.index.get(places.paths[records[k]][0],{}).has(records[k+1]):
				batch.append_array(records.slice(k,k+4))
		if not batch.is_empty():
			places.detailed(batch,files)
	probe.dump.close()
	var report=FileAccess.open(OS.get_environment("LAMP_SAMPLE")+".csv",FileAccess.WRITE)
	for i in probe.samples:
		var b=probe.samples[i]
		report.store_csv_line(PackedStringArray([str(i),str(b.position.x),str(b.position.y),str(b.position.z),str(b.end.x),str(b.end.y),str(b.end.z)]))
	report.close()
	for path in probe.moves.index:
		for offset in probe.moves.index[path]:
			if not probe.seen.has(path+"#"+str(offset)): print("ABSENT ",path," ",offset)
			probe.check(probe.seen.has(path+"#"+str(offset)), [path,offset,"missing"])
	var archive = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/world_lamps.json"))
	var holds := 0
	for id in archive.skip:
		probe.check(not probe.ids.has(int(id)),[id,"held pole still visible"])
		if probe.removed.has(int(id)): holds+=1
	probe.check(probe.ids.size()+probe.removed.size()==1262 and probe.clones.size()==28 and probe.removed.size()==14+holds,"wrong ID counts")
	print("MIGRATION pages=",probe.seen.size()," moved=",probe.ids.size()," deleted=",probe.removed.size()," translated_faces=",probe.changed," removed_faces=",probe.deleted," failed=",probe.failures)
	places.queue_free()
	quit(0 if probe.failures==0 else 1)

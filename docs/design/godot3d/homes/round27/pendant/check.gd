extends SceneTree
## Check the actual streaming transform on every district fixture packet.
func _initialize():
	var edits=preload("res://terrain/places/lamp_shifts.gd").new()
	var previous=preload("res://terrain/places/wear.gd").new()
	var passages=preload("res://terrain/places/entries.gd").new()
	passages.load_bank("res://terrain/places/passage.bin")
	var bores=preload("res://terrain/tunnels/district.gd").new()
	var sources:=0
	var batches:=0
	var ids:={}
	var spans:=0
	var removed:=0
	var shifted:=0
	var static_faces:=0
	for path in edits.index:
		if not (path.begins_with("town/") and "/fixtures" in path):continue
		var file=FileAccess.open("res://"+path,FileAccess.READ)
		sources+=1
		for offset in edits.index[path]:
			batches+=1
			assert(not previous.city_copy(path, offset))
			file.seek(offset)
			var raw:=[]
			for i in 3:
				var bytes=file.get_32()
				raw.append(file.get_buffer(file.get_32()).decompress(bytes,FileAccess.COMPRESSION_DEFLATE))
				assert(raw[-1].size()==bytes)
			var base=previous.patch(path,offset,raw)
			bores.filter(path,offset,base)
			assert(not base[0].is_empty())
			if passages.banks.has(path):
				base=passages.patch(path,offset,base,{},0)
			var moved=base.duplicate(true)
			edits.apply(path,offset,moved)
			var op=edits.index[path][offset]
			var src:=0
			var dst:=0
			for entry in op[1]+[[op[0],0,0,null]]:
				var at:=int(entry[0])
				var count:=int(entry[1])
				assert(src<=at)
				var skip:=at-src
				static_faces+=skip
				for k in 3:
					var stride:=48 if k==2 else 36
					assert(base[k].slice(src*stride,at*stride)==moved[k].slice(dst*stride,(dst+skip)*stride))
				dst+=skip
				src=at+count
				if count==0:break
				ids[absi(int(entry[2]))]=true
				spans+=1
				if entry[3]==null:
					removed+=count
					continue
				var delta:Vector3=entry[3]
				for i in range(count*3):
					var a:Vector3=base[0].slice(at*36+i*12,at*36+i*12+12).to_vector3_array()[0]
					var b:Vector3=moved[0].slice(dst*36+i*12,dst*36+i*12+12).to_vector3_array()[0]
					assert(a!=b and b==a+delta)
				for k in [1,2]:
					var stride:=48 if k==2 else 36
					assert(base[k].slice(at*stride,src*stride)==moved[k].slice(dst*stride,(dst+count)*stride))
				dst+=count
				shifted+=count
			assert(moved[0].size()==36*dst and moved[1].size()==36*dst and moved[2].size()==48*dst)
	print("LANTERN packets=",batches," files=",sources," ids=",ids.size()," spans=",spans," shifted=",shifted," removed=",removed," untouched=",static_faces)
	assert(ids.size()==317 and spans==488 and shifted==48529 and removed==4950)
	quit()

extends SceneTree
## Verify the game patch itself against the archive, including the opaque
## glass beneath the night overlay. Does not touch the shared map index.
const VILLAGES := ["wheat","luoyu","qiaotou","dongcha","huwei","dukou","nanmai","shell"]
const LAMPS := "res://terrain/places/world_lamps.json"

func block(fp:FileAccess)->PackedByteArray:
	var n:=fp.get_32()
	return fp.get_buffer(fp.get_32()).decompress(n,FileAccess.COMPRESSION_DEFLATE)

func _initialize():
	run.call_deferred()

func same(ref:Array, raw:Array, start:int, end:int, shift:int, first_channel:int=0)->bool:
	for c in range(first_channel,3):
		var stride:=16 if c==2 else 12
		if ref[c].slice(start*stride,end*stride)!=raw[c].slice((start-shift)*stride,(end-shift)*stride):
			return false
	return true

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=2:
		quit(2)
		return
	var patch=load("res://terrain/places/lamp_shifts.gd").new()
	var passages:=preload("res://terrain/places/entries.gd").new()
	passages.load_bank("res://terrain/places/passage.bin")
	var moved:=args[0]+"/Lamps/moved.json"
	var old:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(moved))
	var spans:Array=JSON.parse_string(FileAccess.get_file_as_string(args[0]+"/village27.json"))
	var survey:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(LAMPS))
	var batches:={}
	var rows:={}
	var log:={}
	var posts:={}
	var failed:=false
	var live:={}
	var world_lamps=preload("res://terrain/places/world_lamps.gd").new()
	var active:Dictionary=world_lamps.setup(survey)
	var installed:={}
	for r in active.new+active.old:
		installed[int(r[10])]=true
	for p in world_lamps.feet:
		var mark:=Vector2(p.x,p.z)
		live[mark]=int(live.get(mark,0))+1
	for r in survey.new+survey.old:
		if r[6] not in VILLAGES:continue
		var id:=int(r[10])
		var mark:=Vector2(r[0],r[2])
		if id>10000 and not old.has(str(id)):continue
		var expected:=id!=10016
		var registered:bool=world_lamps.points.has(Vector3(r[7],r[8],r[9]))
		if installed.has(id)!=expected or registered!=expected or live.get(mark,0)!=int(expected):
			push_error("Unexpected lamp registration %d"%id)
			failed=true
		rows[id]=r
		if id<=10000:
			var recipe:=preload("res://terrain/places/lamp_meshes.gd").recipe(r)
			var h:=3.01 if r[6]=="shell" else 3.4395
			if recipe!=("island" if r[6]=="shell" else "village") or absf(r[8]-r[1]-h*r[5])>.001:
				push_error("Wrong lamp height %d"%id)
				failed=true
	world_lamps.free()
	for span in spans:
		var key:="%s/%d"%[span[0],int(span[1])]
		if not batches.has(key):batches[key]=[]
		batches[key].append(span)
	for key in batches:
		var first:Array=batches[key][0]
		var path:String=first[0]
		var offset:=int(first[1])
		# The Huwei street cooker put the near props in a replacement page.
		if path=="wheat/huwei/village.bin" and offset==12354623:
			path="terrain/places/junctions.bin"
			offset=2921245
		var fp:=FileAccess.open("res://"+path,FileAccess.READ)
		fp.seek(offset)
		var raw:=[block(fp),block(fp),block(fp)]
		fp.close()
		if passages.banks.has(path):
			raw=passages.patch(path,offset,raw,{},0)
		var reference:=[raw[0].duplicate(),raw[1].duplicate(),raw[2].duplicate()]
		var before:PackedVector3Array=reference[0].to_vector3_array()
		patch.apply(path,offset,raw)
		var after:PackedVector3Array=raw[0].to_vector3_array()
		var removed:=0
		for span in batches[key]:
			if int(span[5])==10016:removed+=int(span[4])*3
		if before.size()!=int(patch.index[path][offset][0])*3 or before.size()!=after.size()+removed:
			push_error("Unexpected batch %s"%key)
			failed=true
			continue
		var cursor:=0
		var cut:=0
		for span in batches[key]:
			var id:=int(span[5])
			if not log.has(id):log[id]=[0,0.,0,0.]
			var r:Array=rows[id]
			var was:Array=old[str(id)]
			var delta:=Vector3(r[0],r[1],r[2])-Vector3(was[0],was[1],was[2])
			if live.has(Vector2(was[0],was[2])):
				push_error("Former site still active %s"%id)
				failed=true
			var base:=int(span[3])*3
			var count:=int(span[4])*3
			var center:Vector3=before[base+8]
			if Vector2(center.x,center.z).distance_to(Vector2(was[0],was[2]))>.002:
				push_error("Previous patch renumbered lamp %d"%id)
				failed=true
			if cursor>base or not same(reference,raw,cursor,base,cut):
				push_error("Unrelated vertices changed before %s"%id)
				failed=true
			cursor=base+count
			log[id][0]+=count
			if id==10016:
				cut+=count
				continue
			if not same(reference,raw,base,cursor,cut,1):
				push_error("Changed lamp normals or colors %s"%id)
				failed=true
			for k in range(base,base+count):
				var residual:=after[k-cut].distance_to(before[k]+delta)
				log[id][1]=maxf(log[id][1],residual)
				if before[k]==after[k-cut]:log[id][2]+=1
			if int(span[4])==150:
				posts[id]=after[base+8-cut]
			if int(span[4])==21:
				var glass:=after[base+8-cut]-Vector3.UP*.2195
				log[id][3]=glass.distance_to(Vector3(r[7],r[8],r[9]))
				if log[id][3]>.002:
					push_error("Lens detached %d"%id)
					failed=true
		if cut!=removed or not same(reference,raw,cursor,before.size(),cut):
			push_error("Unrelated geometry changed %s"%key)
			failed=true
	var ids:=rows.keys()
	ids.sort()
	var out:=FileAccess.open(args[1],FileAccess.WRITE)
	out.store_line("place,id,action,old_x,old_z,new_x,new_z,base_y,lens_y,legacy_vertices,max_shift_error_mm,unmoved_vertices,lens_error_mm,removed_vertices,post_x,post_z")
	for id in ids:
		var r:Array=rows[id]
		var was:Array=old.get(str(id),[])
		var stats:Array=log.get(id,[0,0.,0,0.])
		if not was.is_empty() and (stats[0]!=513 or stats[1]>.002 or stats[2]!=0):
			push_error("Incomplete lamp %d %s"%[id,str(stats)])
			failed=true
		out.store_csv_line(PackedStringArray([r[6],str(id),"new" if was.is_empty() else ("held" if id==10016 else "move"),
			"" if was.is_empty() else str(was[0]),"" if was.is_empty() else str(was[2]),
			"" if id==10016 else str(r[0]),"" if id==10016 else str(r[2]),"" if id==10016 else str(r[1]),"" if id==10016 else str(r[8]),str(stats[0]),"%.3f"%(1000.*stats[1]),str(stats[2]),"%.3f"%(1000.*stats[3]),str(stats[0] if id==10016 else 0),
			"%.6f"%posts[id].x if posts.has(id) else "","%.6f"%posts[id].z if posts.has(id) else ""]))
	out.close()
	print("Village fixtures ",rows.size(),", moved ",log.size()-1,", held ",int(log.has(10016)),", streams ",batches.size(),", failures ",failed)
	quit(1 if failed or log.size()!=83 or posts.size()!=82 or not posts.has(11846) or not posts.has(13014) or not log.has(10016) or rows.size()!=117 else 0)

extends SceneTree
const Guard=preload("res://terrain/places/mai_joint_atlas.gd")
const INDEX="res://terrain/places/index.bin"
const ATLAS="res://terrain/places/atlas.bin"
var checks:=0
var failures:=0
func check(ok:bool,label:String):
	checks+=1
	if not ok:failures+=1;print("FAIL ",label)
func _initialize():
	var f:=FileAccess.open(INDEX,FileAccess.READ)
	var n:=f.get_32();var z:=f.get_32()
	var index=JSON.parse_string(f.get_buffer(z).decompress(n,FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
	var paths:Array=index[0]
	var cells:Array=[]
	var districts:Dictionary={}
	for slug in index[1]:
		var data:Array=index[1][slug]
		var start:=cells.size()
		for r in data[4]:
			var box:=AABB(Vector3(r[0],r[1],r[2]),Vector3(r[3],r[4],r[5]))
			cells.append([box,int(r[6]),int(r[7]),int(r[8]),int(r[9]),int(r[10])])
		districts[slug]=[Rect2(Vector2(data[0][0],data[0][1]),Vector2(data[1][0],data[1][1])),start,cells.size()]
	var start_time:=Time.get_ticks_usec()
	var pass_result:=Guard.verify(paths,cells,districts,{},ATLAS)
	print("MAI JOINT ATLAS EXACT ",pass_result," ms ",float(Time.get_ticks_usec()-start_time)/1000.)
	check(pass_result.get("ok",false) and pass_result.get("owners",0)==11,"all exact atlas owners")
	check(not Guard.verify(paths,cells,districts,{},"res://missing-mai-guard-test.bin").ok,"missing atlas")
	var key:=int(districts.wheat[1])+35
	var changed:=cells.duplicate(true)
	changed[key][1]=0
	check(not Guard.verify(paths,changed,districts,{},ATLAS).ok,"wrong cell kind")
	changed=cells.duplicate(true)
	var box:AABB=changed[key][0]
	box.position.x+=.125
	changed[key][0]=box
	check(not Guard.verify(paths,changed,districts,{},ATLAS).ok,"wrong logical cell")
	changed=cells.duplicate(true)
	changed[key][1]=3
	check(not Guard.verify(paths,changed,districts,{},ATLAS).ok,"missing raw owner")
	changed=cells.duplicate(true)
	changed[int(districts.wheat[1])+36]=cells[key].duplicate()
	check(not Guard.verify(paths,changed,districts,{},ATLAS).ok,"duplicate raw owner")
	check(not Guard.verify(paths,cells,districts,{int(cells[key][2]):true},ATLAS).ok,"far facade forbidden")
	var bad_paths:=paths.duplicate(true)
	var junction:=-1;var wheat:=-1
	for i in paths.size():
		if paths[i][0]==Guard.JUNCTIONS:junction=i
		if paths[i][0]==Guard.WHEAT:wheat=i
	check(junction>=0 and wheat>=0,"known paths")
	bad_paths[junction][1]+=1
	check(not Guard.verify(bad_paths,cells,districts,{},ATLAS).ok,"wrong source size")
	bad_paths=paths.duplicate(true)
	bad_paths.append(paths[junction].duplicate())
	check(not Guard.verify(bad_paths,cells,districts,{},ATLAS).ok,"duplicate source declaration")
	var bytes:=FileAccess.get_file_as_bytes(ATLAS)
	var target:=int(cells[key][2])+int(cells[key][3])
	var temp:="user://mai-joint-atlas-qa-%d.bin"%Time.get_ticks_usec()
	for change in [[2,1],[3,6098],[0,wheat]]:
		var old:=bytes.decode_s32(target+4*change[0])
		bytes.encode_s32(target+4*change[0],change[1])
		write(temp,bytes)
		check(not Guard.verify(paths,cells,districts,{},temp).ok,"wrong atlas row column "+str(change[0]))
		bytes.encode_s32(target+4*change[0],old)
	# An unrelated cell row can change without rejecting the exact Maiqiu owners.
	var other_key:=-1
	for i in cells.size():
		if i>=int(districts.wheat[1]) and i<int(districts.wheat[2]):continue
		if int(cells[i][1])!=3 and int(cells[i][4])>0:other_key=i;break
	check(other_key>=0,"unrelated raw row")
	if other_key>=0:
		var at:=int(cells[other_key][2])+int(cells[other_key][3])+12
		var old:=bytes.decode_s32(at)
		bytes.encode_s32(at,old+1)
		write(temp,bytes)
		check(Guard.verify(paths,cells,districts,{},temp).ok,"unrelated record change allowed")
		bytes.encode_s32(at,old)
	# Physical atlas addresses may shift with other district changes.
	var prefix:=PackedByteArray();prefix.resize(32)
	write(temp,prefix+bytes)
	changed=cells.duplicate(true)
	for r in changed:r[2]+=32
	check(Guard.verify(paths,changed,districts,{},temp).ok,"renumbered atlas offsets allowed")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(temp))
	print("MAI JOINT ATLAS GUARD ",checks," checks ",failures," fail")
	quit(failures)
func write(path:String,bytes:PackedByteArray):
	var f:=FileAccess.open(path,FileAccess.WRITE)
	f.store_buffer(bytes);f.close()

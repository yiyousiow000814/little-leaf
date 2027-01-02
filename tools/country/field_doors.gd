extends SceneTree
const Kit=preload("res://terrain/entries/crafted/doors.gd")
func _initialize():
	call_deferred("audit")

func audit():
	var house:=Node3D.new()
	root.add_child(house)
	var entry=preload("res://wheat/entry_leaves.gd").new()
	var rooms=preload("res://town/interiors.gd").new()
	var qiaotou:bool="qiaotou" in OS.get_cmdline_user_args()
	var luoyu:bool="luoyu" in OS.get_cmdline_user_args()
	var homes_on_street=Kit.QIAOTOU if qiaotou else Kit.LUOYU if luoyu else Kit.HAND
	var folder:="res://wheat/qiaotou/" if qiaotou else "res://wheat/luoyu/" if luoyu else "res://wheat/"
	rooms.setup(house,"qiaotou" if qiaotou else "luoyu" if luoyu else "wheat")
	var village=JSON.parse_string(FileAccess.get_file_as_string(folder+"village.json"))
	var entries:={}
	var homes:={}
	var count:=0
	for p in rooms.index:
		var key:String=p[0]
		if key not in homes_on_street:continue
		entries[key]=village.entries[key]
		homes[key]=house
		rooms._bind(p,house)
		var data=rooms._payload(p)
		var cursor=4+data.decode_u32(0)
		var config=JSON.parse_string(data.slice(4,cursor).get_string_from_utf8())
		var solid=data.slice(cursor,cursor+config[0][0]*80).to_float32_array()
		var trimmed=Kit.without_trim(solid,config[3])
		var removed:int=(solid.size()-trimmed.size())/20
		assert(removed==config[3].size()*3)
		print(key," casings ",removed," / ",config[3].size()*3," leaves ",rooms.hinges[key].size())
		for leaf in rooms.hinges[key]:
			var pivot=leaf.global_position
			for i in 19:
				leaf.rotation.y=PI*.486*i/18.
				assert(leaf.global_position.distance_to(pivot)<.0001)
			leaf.rotation.y=0.
			count+=1
	entry.setup({"info":{"entries":entries},"homes":homes})
	assert(entry.rows.size()==(10 if qiaotou else 8 if luoyu else 18))
	assert(count==(46 if qiaotou else 30 if luoyu else 36))
	for row in entry.rows:
		var leaf=row[1][0]
		var pivot=leaf.global_position
		var original=leaf.global_transform
		entry.focus(row[0].global_position+Vector3.UP,.5)
		assert(absf(leaf.rotation.y-(1 if luoyu or qiaotou else -1)*PI*.5)<.001)
		assert(leaf.global_position.distance_to(pivot)<.0001)
		assert(absf(leaf.global_basis.x.dot(original.basis.x))<.001)
		entry.focus(Vector3.ZERO,.5)
		assert(absf(leaf.rotation.y)<.001 and leaf.global_position.distance_to(pivot)<.0001)
	print("PASS ",entry.rows.size()," exterior + ",count," interior")
	house.free()
	quit()

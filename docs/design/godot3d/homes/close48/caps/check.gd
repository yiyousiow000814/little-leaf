extends SceneTree
const Read=preload("res://terrain/places/lookout.gd")
const Snow=preload("res://terrain/places/kasa_caps.gd")
const Wood=preload("res://terrain/places/kasa_boughs.gd")
var species:Array
var fringe_groups:={}

func _initialize():
	run.call_deferred()

func check_fences():
	var bank=FileAccess.open("res://town/kasa/yards00.bin",FileAccess.READ)
	var groups=JSON.parse_string(FileAccess.get_file_as_string("res://town/kasa/yards.json")).streams[0]
	var removed:=0
	for batch in groups:
		var offset=bank.get_position()
		var raw=[Read.block(bank),Read.block(bank),Read.block(bank)]
		var indices=bank.get_32()
		var length=bank.get_32()
		bank.seek(bank.get_position()+length)
		var size=raw[0].size()
		Snow.trim(offset,raw)
		if raw[0].size()==size:continue
		assert(batch[0]=="Stone" and indices==0)
		assert(raw[0].size()==raw[1].size() and raw[2].size()*3==raw[0].size()*4)
		removed+=(size-raw[0].size())/36
	assert(removed==308*12)
	print("Replaced old rectangular snow triangles ",removed," / ",308*12)

func check_trees():
	var cache:={}
	var templates:=0
	for id in 4:
		for tier in 3:
			for variant in 4:
				var mesh=Wood.model(cache,id,tier,variant)
				var points=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				var uv=mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
				var tip:=0.
				var radius:=0.
				var peak:=0.
				for j in points.size():
					var p:Vector3=points[j]
					assert(p.is_finite())
					tip=maxf(tip,p.y)
					radius=maxf(radius,Vector2(p.x,p.z).length())
					peak=maxf(peak,uv[j].x)
				assert(absf(tip-1.)<.001 and absf(radius-1.)<.001)
				assert(peak>.10 and peak<=.18)
				templates+=1
	print("Unit envelopes, crown load and stem variants ",templates," / 48")
	var town=JSON.parse_string(FileAccess.get_file_as_string("res://town/kasa/leaves.json"))
	var groups:={}
	for row in town.trees:
		if not groups.has(row[3]):groups[row[3]]=[]
		groups[row[3]].append([row[0],row[2],row[1],row[5],row[4],0.])
	Wood.grove(groups)
	var count:=0
	for group in groups:
		assert(group.begins_with("kasa_"))
		count+=groups[group].size()
	assert(count==town.trees.size())
	print("Kasa selected ",count," / ",town.trees.size())
	var index=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/forest97/index.json"))
	species=index.species
	var bank:=FileAccess.open("res://terrain/forest97/canopy.bin",FileAccess.READ)
	var seen=0
	var changed=0
	var total=0
	for page in index.pages:
		var key:=int(page[0])
		var pos:=Vector2(key%int(index.stride),key/int(index.stride))*float(index.span)
		if not Wood.BOUNDS.grow(150.).intersects(Rect2(pos,Vector2.ONE*float(index.span))):continue
		bank.seek(int(page[1]))
		var floats=bank.get_buffer(int(page[2])).decompress(int(page[3]),FileAccess.COMPRESSION_DEFLATE).to_float32_array()
		var result=Wood.fringe(self,key,page[4],floats)
		var ledger:={}
		for i in range(0,floats.size(),16):
			var row=floats.slice(i,i+16)
			ledger[row]=ledger.get(row,0)+1
		var i=0
		for section in result[0]:
			for j in int(section[1]):
				var row=result[1].slice(i,i+16)
				assert(ledger.get(row,0)>0)
				ledger[row]-=1
				var p=Vector2(row[3],row[11])
				var edge=p.distance_to(p.clamp(Wood.BOUNDS.position,Wood.BOUNDS.end))
				if edge<150.:seen+=1
				if section[0]>=100:
					assert(edge<150.)
					changed+=1
				total+=1
				i+=16
		assert(i==floats.size())
	print("Outside transforms unchanged ",total,". Of ",seen," inside fringe, winter ",changed,", thaw ",seen-changed)

func run():
	check_fences()
	check_trees()
	quit()

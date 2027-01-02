extends SceneTree
const EYE := Vector3(2331.69,741.34,4512.97)
var b

func _initialize():
	call_deferred("run")

func test(key:String, eye:Vector3, scale:float):
	b.choose(eye,scale)
	while b.remaining>0:b.pump()
	var card:=0
	var full:=0
	var old:=0
	var far:=0
	var calls:=0
	var merged:=0
	var hi:=0
	var lo:=0
	for p in b.pieces:
		if not p.b.has("簇"):continue
		var expected:=0
		var actual:=0
		for record in p.b["丛" if p.now==2 else "簇"].values():
			expected+=int(record[2])
		for child in p.made[p.now].get_children():
			if child is MultiMeshInstance3D and child.visible:
				var mm:MultiMesh=child.multimesh
				var count=mm.visible_instance_count
				if count<0:count=mm.instance_count
				actual+=count
				calls+=1
		assert(actual==expected)
		if p.now==2:
			far+=actual
			continue
		if p.now==0:old+=expected
		for pair in p.get("batches",[]):
			var n:int=pair.size
			merged+=1
			var q=p.b["簇"].keys()[p.batches.find(pair)]
			assert(pair.model==b.kit[("hi" if q[1]=="1" else "lo")+q[0]])
			assert(pair.medium.multimesh.mesh==b.kit["card"+q[0]])
			if pair.close:assert(pair.close.multimesh.mesh==pair.model)
			if q[1]=="1":hi+=n-pair.boundary
			else:lo+=n-pair.boundary
			card+=pair.boundary
			full+=n-pair.boundary
			var source:Array=p.b["簇"][q]
			var reader:=FileAccess.open(b.folder+"leaves.bin", FileAccess.READ)
			reader.seek(int(source[0]))
			var bytes:=reader.get_buffer(int(source[1])).decompress(int(source[2])*48,FileAccess.COMPRESSION_DEFLATE)
			assert(pair.data.to_byte_array()==bytes)
			for id in n:
				var m:Transform3D=pair._matrix(id)
				var slot:int=pair.id_to_slot[id] if pair.close else id
				if pair.close:assert(pair.slot_to_id[slot]==id)
				var active:bool=slot>=pair.boundary
				var want:bool=(eye-p.node.position).distance_squared_to(m.origin)<b.thresholds.x*b.thresholds.x
				assert(active==want)
				# Transform3D packs basis columns, files store rows.
				var raw:PackedFloat32Array=pair.data.slice(12*id,12*id+12)
				var order:=PackedFloat32Array([m.basis.x.x,m.basis.y.x,m.basis.z.x,m.origin.x,m.basis.x.y,m.basis.y.y,m.basis.z.y,m.origin.y,m.basis.x.z,m.basis.y.z,m.basis.z.z,m.origin.z])
				assert(order==raw)
	assert(hi+lo==full)
	print("CELL ",key," ",b.thresholds," old=",old," near=",full," hi=",hi," lo=",lo," card=",card," bush=",far," total=",card+full+far," batches=",calls)

func run():
	b=load("res://terrain/elder/boughs.gd").new()
	root.add_child(b)
	b.attach(ShaderMaterial.new(),null,root.get_node("Quality"))
	test("bridge5",EYE,.6)
	for i in 15:
		b.choose(EYE.lerp(Vector3(2334.86,741.39,4509.33),float(i)/16),.6)
		b.pump()
	test("bridge5end",Vector3(2334.86,741.39,4509.33),.6)
	test("bridge5high",EYE,1.)
	test("bridge25",Vector3(3541.05,632.65,3830.05),.6)
	test("bridge5return",EYE,.6)
	b.queue_free()
	for i in 4:await process_frame
	print("CELL_OK")
	quit()

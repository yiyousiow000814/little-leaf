extends SceneTree

class Host extends Node3D:
	var boughs:
		get:return self
	func surface(_key):return StandardMaterial3D.new()

func _initialize():
	run.call_deferred()

func run():
	var village := preload("res://terrain/elder/village.gd").new()
	root.add_child(village)
	village.index_pages()
	var removed := {"spans":0, "paths":0}
	var empty := 0
	var bodies := 0
	var solids := 0
	var mismatch := 0
	var active := []
	for i in village.pages.size():
		var page:Array = village.pages[i]
		if not village.replacements.has(page[0]):continue
		if not village.replacements[page[0]].pages.has(page[7]):continue
		active.append(i)
		village.load_page(i)
	village.reveal_boughs(true)
	for i in active:
		var row:Array = village.pages[i]
		var shown:ArrayMesh = village.live[i].mesh
		var before:ArrayMesh = village.paired[i][0]
		var retained:int = shown.surface_get_array_index_len(0) if shown else 0
		removed[row[0]] += (before.surface_get_array_index_len(0)-retained)/3
		if not shown:empty += 1
		if not row[3]:continue
		village.walk(row[1].get_center())
		var body:StaticBody3D = village.ground[i]
		var faces:PackedVector3Array = body.get_child(0).shape.get_faces()
		if faces != before.get_faces().slice(0,row[3]):mismatch += 1
		bodies += 1
		solids += faces.size()/3
	village.reveal_boughs(false)
	for i in active:
		if village.live[i].mesh != village.paired[i][0]:mismatch += 1
	print("Walk pages ",active.size()," fully replaced ",empty," removed ",removed)
	print("Collision pages ",bodies," faces ",solids," mismatches ",mismatch)
	var lod := preload("res://terrain/elder/lod.gd").new()
	var host := Host.new()
	root.add_child(host)
	lod.open(host, {}, [StandardMaterial3D.new(),StandardMaterial3D.new()])
	var bark := [0,0,0]
	var affected := 0
	for page in lod.pages:
		if page.kind != 0:continue
		for k in 3:
			var block:Vector4i = page.blocks[k]
			if not lod.bark_cut.pages.has(block.x):continue
			var mesh:ArrayMesh = lod.read(block)
			if block.w!=mesh.surface_get_array_index_len(0)/3:mismatch+=1
			bark[k] += lod.bark_cut.pages[block.x].x/3 - block.w
			affected += 1
	print("Bark LOD blocks ",affected," removed ",bark)
	var passed:bool = (mismatch==0 and affected==36 and active.size()==152 and
		empty==69 and removed=={"spans":269486,"paths":144064} and
		bark==[8570,6697,1596] and bodies==152 and solids==299693)
	village.queue_free()
	host.queue_free()
	await process_frame
	quit(0 if passed else 1)

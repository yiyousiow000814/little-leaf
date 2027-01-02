extends SceneTree
## Measure the shipped vertices, independently of the design JSON.
const Shutters = preload("res://terrain/places/mai_shutters.gd")

func _initialize():
	call_deferred("run")

func extent(node, frame, bounds):
	for child in node.get_children():
		if child is MeshInstance3D:
			var basis = frame.global_transform.affine_inverse()*child.global_transform
			# First cuboid is the wood. Projecting latches are hardware.
			var wood=child.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			for i in 36:
				var local = basis*wood[i]
				bounds[0]=minf(bounds[0],local.x)
				bounds[1]=maxf(bounds[1],local.x)
				bounds[2]=minf(bounds[2],local.y)
				bounds[3]=maxf(bounds[3],local.y)
		else:
			extent(child,frame,bounds)

func run():
	var file=FileAccess.open("res://terrain/places/mai_shutters.bin",FileAccess.READ)
	var pages=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	var homes={}
	var count=0
	var folds=0
	var samples=Node3D.new()
	root.add_child(samples)
	for page in pages.values():
		for row in page[1]:
			if row[0]=="11058":
				assert(absf(row[3]-73.05)<.002 and absf(row[6]-.45)<.001)
			var unit=Shutters.new()
			unit.mount(samples,row,null)
			var closed=row[6]*row[9]
			var open=closed+row[6]
			for half in [open,closed,open]:
				var bounds=[INF,-INF,INF,-INF]
				extent(unit.left,unit,bounds)
				extent(unit.right,unit,bounds)
				assert(absf(bounds[0]+half)<.002 and absf(bounds[1]-half)<.002)
				assert(absf(bounds[3]-bounds[2]-row[7])<.002)
				unit.toggle()
				unit._process(1.2)
			count+=1
			if unit.folded:folds+=1
			homes[row[0]]=true
			unit.free()
	assert(folds==1 and count==82 and homes.size()==40)
	print("B34 PASS ",count," windows in ",homes.size()," houses including ",folds," folding. Open, shut, reopen (2 mm tolerance).")
	quit()

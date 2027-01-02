extends SceneTree
const DOOR=preload("res://terrain/places/station_door.gd")
const ENTRIES=preload("res://terrain/places/entries.gd")
func _initialize():
	var file=FileAccess.open("res://terrain/places/entries/leaf.bin",FileAccess.READ)
	var gates=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())[0]
	var seen={}
	var failures=0
	for p in gates:
		if not DOOR.WOOD.has(p[0]):continue
		var builder=DOOR.new()
		var mesh=builder.build(p,null,null)
		var pivot=ENTRIES.hinge_frame(p).origin
		var center=Vector3(p[1],p[2],p[3])
		if mesh.get_surface_count()!=2 or seen.has(p[0]) or p[8]!=0:failures+=1
		seen[p[0]]=true
		for s in 2:
			var points=mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]
			if points.is_empty():failures+=1
			for step in 91:
				var rot=Basis(Vector3.UP,1.567*step/90.)
				for v in points:
					var q=builder.axes.transposed()*(pivot-center+rot*v)
					if not q.is_finite() or q.y<0 or q.y>p[7] or (q.z>-.22 and absf(q.x)>p[6]*.5):
						failures+=1
						if failures<4:print(p[0]," ",step," ",q)
	if seen.size()!=12:failures+=1
	print("Doors ",seen.size()," x 91 samples, jamb envelope violations ",failures)
	quit(1 if failures else 0)

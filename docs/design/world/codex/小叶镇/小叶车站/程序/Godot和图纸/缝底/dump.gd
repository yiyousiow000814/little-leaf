extends SceneTree
func _init(): go.call_deferred()
func go():
	var s=load("res://terrain/stations/leaf/station.tscn").instantiate();s.set_script(null);s.position=Vector3(9333,65.1,7115);get_root().add_child(s)
	await process_frame
	var f=FileAccess.open("/tmp/x/tri.bin",FileAccess.WRITE)
	for m in s.find_children("*","MeshInstance3D",true,false):
		if not m.mesh:continue
		var bb=m.global_transform*m.mesh.get_aabb()
		if bb.position.x>9301 or bb.end.x<9290:continue
		var k=0
		for i in m.mesh.get_surface_count():
			var a=m.mesh.surface_get_arrays(i);var V=a[0];var I=a[Mesh.ARRAY_INDEX]
			var n=I.size() if I else V.size()
			for j in range(0,n-2,3):
				var p=[]
				for q in 3:p.append(m.global_transform*V[I[j+q] if I else j+q])
				var x0=minf(p[0].x,minf(p[1].x,p[2].x));var z1=minf(p[0].y,minf(p[1].y,p[2].y))
				if x0>9300 or z1>71.3:continue
				for q in 3:f.store_float(p[q].x-9290);f.store_float(p[q].y-70);f.store_float(p[q].z-7115)
				k+=1
		print(m.get_path()," ",k)
	quit()

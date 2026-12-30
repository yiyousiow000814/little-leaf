extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var bridge=load("res://terrain/trainbridges/main.gd").new()
	root.add_child(bridge)
	var loaded:=0
	var count:=0
	var seen:={}
	for j in bridge.pages.size():
		var row=bridge.pages[j]
		seen[row[0]]=true
		for i in 2:
			var rec=row[3+i]
			if rec==null:continue
			var patch:=i==1 and Vector2(row[1][0],row[1][2]).distance_to(Vector2(23269.3,14297.3))<10.
			var body=bridge.read_page(rec,patch)
			var mesh:ArrayMesh=body.mesh
			assert(mesh.get_surface_count()==1)
			var n:=mesh.surface_get_array_len(0)
			assert(n>0 and n%3==0)
			assert(patch or n==int(rec[4])*3)
			if patch:
				assert(n!=int(rec[4])*3)
				print("crossing 56 faces ",n/3)
			loaded+=1
			count+=n/3
			body.free()
	print("Godot bridges ",seen.size()," pages ",bridge.pages.size()," surfaces ",loaded," faces ",count)
	bridge.free()
	quit()

extends SceneTree

class Site extends Node3D:
	var horizon_scale:=1.
	var sky:={"day":1.,"rain":0.}
	var connected:=false
	var graded:=true

func _initialize():
	call_deferred("_run")

func _run():
	var site:=Site.new()
	root.add_child(site)
	var places=preload("res://terrain/places/main.gd").new()
	site.add_child(places)
	var r=preload("res://terrain/power/roofs/main.gd").new()
	site.add_child(r)
	r.setup(site)
	var bank=places.power_roofs.pages
	var files:={}
	var atlas:=FileAccess.open(places.ATLAS,FileAccess.READ)
	var verified:={}
	var count:=0
	for cell in places.cells:
		if cell[1]==3:continue
		atlas.seek(cell[2]+cell[3])
		var rows=atlas.get_buffer(16*cell[4]).to_int32_array()
		var selected:=PackedInt32Array()
		for j in range(0,rows.size(),4):
			var path:String=places.paths[rows[j]][0]
			if not bank.has(path) or not bank[path].has(rows[j+1]):continue
			selected.append_array(rows.slice(j,j+4))
			verified[path+":"+str(rows[j+1])]=true
		if selected.size()>0:
			places.detailed(selected,files)
			count+=1
	for path in bank:
		for off in bank[path]:
			assert(verified.has(path+":"+str(off)))
	print("Detailed ",count," cells, affected batches ",verified.size())
	var num:=0
	var panels:=0
	for i in r.sites.size():
		var row:Array=r.sites[i]
		r.tick(Vector3(row[0],row[1],row[2]),float(i))
		assert(r.open.has(i))
		var mesh:Mesh=r.open[i].mesh
		assert(mesh.get_surface_count()==2)
		var angle:float=acos(clampf(mesh.surface_get_arrays(0)[Mesh.ARRAY_NORMAL][0].y,0.,1.))
		if int(row[5]) in [2414,2340,3491,3507]:assert(absf(rad_to_deg(angle)-33.3)<.4)
		else:assert(absf(rad_to_deg(angle)-12.)<.05)
		assert(mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX].size()==int(row[6])*6)
		num+=1
		panels+=int(row[6])
		if i%32==0:await process_frame
	r.tick(Vector3.ZERO,240.)
	await process_frame
	await process_frame
	assert(r.get_child_count()==0)
	print("Roof PV OK ",num," roofs, ",panels," modules. Unloaded.")
	site.queue_free()
	await process_frame
	quit()

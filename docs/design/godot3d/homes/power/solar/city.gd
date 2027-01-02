extends SceneTree
var bad:=0
func _initialize():run.call_deferred()
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	var places=world.get_node("places")
	var found={}
	var checked=0
	var bank=FileAccess.open(places.ATLAS,FileAccess.READ)
	var files={}
	for k in places.cells.size():
		var cell=places.cells[k]
		if cell[1]==3:continue
		bank.seek(cell[2]+cell[3])
		var rows=bank.get_buffer(16*cell[4]).to_int32_array()
		for i in range(0,rows.size(),4):
			var ref=places.paths[rows[i]][0]
			if not places.solar_city.data.has(ref) or not places.solar_city.data[ref].has(rows[i+1]):continue
			if not files.has(rows[i]):files[rows[i]]=FileAccess.open("res://"+ref,FileAccess.READ)
			places.detailed(rows.slice(i,i+4),files)
			found[ref+"/"+str(rows[i+1])]=true
			checked+=1
	for ref in places.solar_city.data:
		for offset in places.solar_city.data[ref]:
			if not found.has(ref+"/"+str(offset)):
				print("miss ",ref," ",offset)
				bad+=1
	print("CITY ",found.size()," active=",checked," miss=",bad)
	var solar=world.get_node("utilities/solar")
	var hits=[0,0]
	var count=0
	var total=0
	world.get_node("utilities").set_process(false)
	solar._city_tick(Vector3.ZERO)
	var snapshots=[]
	var space=world.get_world_3d().direct_space_state
	for key in solar.city_cells:
		snapshots.append(key)
	for key in snapshots:
		solar._city_tick(Vector3(key.x*96.+10.,0.,key.y*96.+10.))
		var body=solar.city_live[key]
		await physics_frame
		await physics_frame
		for owner in body.get_shape_owners():
			var tr=body.shape_owner_get_transform(owner)
			var size=body.shape_owner_get_shape(owner,0).size
			var idx:=0 if size.y>.34 else 1
			var delta=tr.basis.x*.3 if idx==0 else Vector3.UP
			var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(tr.origin-delta,tr.origin+delta,8))
			if hit and hit.collider==body:hits[idx]+=1
			total+=1
		count+=solar.city_cells[key].size()
	print("CITY covers=",count," groups=",snapshots.size()," rays=",total," posts=",hits[0]," eaves=",hits[1])
	if count!=365 or hits[0]!=1460 or hits[1]!=384:bad+=1
	world.queue_free()
	for i in 6:await process_frame
	quit(1 if bad else 0)

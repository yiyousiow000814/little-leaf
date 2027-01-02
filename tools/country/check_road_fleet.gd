extends SceneTree
## Count only after district-specific geometry fixes and retirements.
func _initialize():call_deferred("run")

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	var places=world.get_node("places")
	places.lock.lock()
	places.finished=true
	places.lock.unlock()
	places.wake.post()
	places.reader.wait_to_finish()
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	var files={}
	var fleet=places.fleet
	fleet.daylight(1.)
	var rows=[]
	var used={}
	var station=0
	for region in fleet.REGIONS:
		var source="town/"+region+"/town_traffic00.bin"
		var district=places.districts[region]
		var tally={}
		for key in range(district[1],district[2]):
			var cell=places.cells[key]
			if cell[1]!=2:continue
			atlas.seek(cell[2]+cell[3])
			var record=atlas.get_buffer(16*cell[4]).to_int32_array()
			for i in range(0,record.size(),4):
				if places.paths[record[i]][0]!=source:continue
				var offset=record[i+1]
				for item in places.detailed(record.slice(i,i+4),files):
					if item.size()!=6:continue
					var code=item[0]
					var pose:Transform3D=item[1]
					assert(pose.basis.determinant()>.999)
					tally[code]=tally.get(code,0)+1
					used[code]=1
					var p=pose.origin
					var b=pose.basis.z
					rows.append([region,offset,code,p.x,p.y,p.z,b.x,b.z])
					if region=="oldcity" and offset==1474923 and code=="car_jiu" and p.x<9874.:station+=1
		print(region," ",tally)
	assert(station==3)
	print("WEST ",station)
	print("FLEET ",rows.size()," vehicles / ",used.size()," codes")
	var dir=OS.get_environment("CAFE_OUT")
	if dir:
		var report=FileAccess.open(dir.path_join("street.json"),FileAccess.WRITE)
		report.store_string(JSON.stringify(rows))
	var mounted=Node3D.new()
	root.add_child(mounted)
	places.snow_cars.add_cars(mounted,places.snow_cars.rows,false,fleet)
	for child in mounted.get_children():
		if child.has_meta("fleet_model"):used[child.get_meta("fleet_model")]=1
	print("WITH PASS ",used.size())
	assert(rows.size()==3135 and used.size()==73)
	var rolling=0
	for code in fleet.records:
		var info=fleet.records[code]
		var m=fleet.mesh_for(code)
		assert(m.get_surface_count()>0 and m.get_aabb().is_finite())
		assert(absf(m.get_aabb().position.y)<.001)
		assert(info.faces[0]>info.faces[1] and info.faces[1]>info.faces[2])
		assert(info.lights.has(1.) and info.lights.has(2.))
		assert(info.wheel_faces.size()==info.axles.size()*2)
		for count in info.wheel_faces:assert(count>85)
		if info.axles.size()>0:rolling+=1
		var car=fleet.mount(mounted,code,Transform3D.IDENTITY,1234)
		fleet.controls(car,.9,.15,Vector4.ONE)
		assert(car.get_active_material(0)!=m.surface_get_material(0))
		assert(car.get_node("Cabin").light_energy>0.)
		car.free()
	assert(fleet.records.size()==109 and rolling==106)
	var sample=fleet.park(mounted,["car_dou",Transform3D.IDENTITY,123,Color.TRANSPARENT,0,0],world.sky)
	sample.drive(1.,.16)
	assert(sample.steer>.15 and not sample.parts.is_empty())
	print("MODELS ",fleet.records.size()," WHEELED ",rolling)
	mounted.free()
	world.queue_free()
	for i in 4:await process_frame
	quit()

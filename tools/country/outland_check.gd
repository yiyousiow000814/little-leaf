extends SceneTree
## Read every shell, open every moving gate and check its anchor against the interior bank.
func _initialize():
	call_deferred("run")

func run():
	var layer=preload("res://terrain/outland/main.gd").new()
	root.add_child(layer)
	var plans={}
	for p in layer.rooms.rooms.index:
		plans[p[0]]=p
	assert(plans.size()==546)
	var count=0
	for key in layer.anchors:
		var m=layer.anchors[key]
		var p=plans[key]
		assert(Vector3(m[0],m[1],m[2]).distance_to(Vector3(p[1],p[2],p[3]))<.01,key)
		assert(absf(cos(m[5])-p[4])<.001 and absf(sin(m[5])-p[5])<.001,key)
		var data=[]
		layer.decode(layer.streams[key],layer.plans[key],data,layer.folder)
		layer.install(key,data)
		var shell=layer.active[key]
		assert(shell.get_aabb().has_volume(),key)
		for gate in layer.doors.gates[key]:
			var pivot=gate[0]
			var pos=pivot.position+Vector3.UP*1.46
			for side in [-1.,1.]:
				for j in 160:
					var d=side*(6.-j*.075)
					layer.doors.advance(pos+pivot.basis.z*d,.05)
					if absf(d)<.45:assert(gate[2]>.99,key)
				for j in 65:layer.doors.advance(pos+pivot.basis.z*8.,.05)
				assert(gate[2]==0.,key)
			if gate[4]:
				var remote = pos+pivot.basis.z*20.
				layer.doors.daylight=true
				for i in 40:layer.doors.advance(remote,.05)
				assert(gate[2]==1.,key)
				layer.doors.daylight=false
				for i in 60:layer.doors.advance(remote,.05)
				assert(gate[2]==0.,key)
			count+=1
		layer.doors.detach(key)
		shell.free()
		layer.active.erase(key)
	assert(count==496)
	print("Checked ",plans.size()," shells and room frames, ",count," moving entrances")
	layer.free()
	quit()

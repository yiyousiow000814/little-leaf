extends SceneTree
const Gates=preload("res://terrain/elder/leaf_gates.gd")

func _initialize():
	call_deferred("run")

func run():
	var layer=Gates.new()
	root.add_child(layer)
	layer.rng.seed=145
	var count=0
	var shots=0
	var sink=FileAccess.open(OS.get_environment("CAFE_OUT")+"/gates.csv",FileAccess.WRITE)
	sink.store_line("id,x,z,elevation,kind,leaves,responding,lor_max,return_residual,passes")
	for i in layer.rows.size():
		var row=layer.rows[i]
		var base=Gates.pose(row)
		var gate=layer.load_gate(i)
		layer.active[i]=gate
		assert(gate.node.get_child(2).get_child_count()==2)
		var peak=0.
		for speed in [1.4,3.,5.]:
			for offset in [-.2,0.,.2]:
				for sign_z in [1.,-1.]:
					layer.last=Vector3.INF
					var walked=0.
					var triggered=false
					while walked<=12.:
						var v:float=sign_z*(walked-6.)
						layer.advance(base*Vector3(offset,1.48,v),1./30.)
						if absf(v)<.16:
							for step in gate.push:
								peak=maxf(peak,absf(step.x))
								if absf(step.x)>.008:triggered=true
						walked+=speed/30.
					assert(triggered)
					shots+=1
		for step in 30:layer.advance(base*Vector3(0.,1.5,0.),1./30.)
		assert(absf(layer.speed_scale-(.85 if row[6] else .70))<.0001)
		assert(absf(layer.camera_scale-.7)<.0001)
		var held=0
		for j in range(1,row[7].size()):
			var f=row[7][j]
			if absf(f[2])<.001 or absf(f[0])>=.55+f[1]:continue
			assert(absf(gate.push[j].x-f[2])<.003)
			held+=1
		for step in 270:layer.advance(base*Vector3(0.,1.5,7.),1./30.)
		var residual=0.
		for step in gate.push:residual=maxf(residual,absf(step.x))
		assert(residual<.005 and layer.speed_scale==1. and layer.camera_scale==1.)
		sink.store_line("%d,%.3f,%.3f,%.2f,%s,%d,%d,%.4f,%.5f,18"%[i+1,row[0],row[1],row[2],"vine" if row[6] else "leaf",row[11],held,peak,residual])
		count+=1
		layer.active.clear()
		gate.node.free()
	sink.close()
	print("PASS: ",count," individual records, ",shots, " traversals")
	quit()

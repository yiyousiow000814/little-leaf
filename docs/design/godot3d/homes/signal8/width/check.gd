extends SceneTree
var fails := 0
var count := 0
var gone := 0
var peak := 0.
var lamps := {}

func assert_true(ok, info):
	if not ok:
		fails+=1
		if fails<5:push_error(str(info))

func _initialize():call_deferred("run")

func run():
	var places=preload("res://terrain/places/main.gd").new()
	places.set_process(false)
	root.add_child(places)
	var walk = preload("res://terrain/footpath.gd").new(null)
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	var files={}
	var cuts=places.signal_moves.index
	for slug in ["leaf","maple","fogport","star","crane"]:
		var region=places.districts[slug]
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			if cell[1]==3:continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for i in range(0,records.size(),4):
				var path=places.paths[records[i]][0]
				var at=records[i+1]
				if not cuts.get(path,{}).has(at):continue
				var row=records.slice(i,i+4)
				places.signal_moves.index={}
				var before=places.detailed(row,files)[0][0]
				places.signal_moves.index=cuts
				var drawn=places.detailed(row,files)
				var after=drawn[0][0] if drawn else []
				count+=1
				var batch=places.signal_moves.resolve(path,at,before[0].size()/3)
				var read:=0
				var write:=0
				assert_true(before[0].size()==batch[0]*3,[path,at])
				for span in batch[1]+[[batch[0],0]]:
					var start=int(span[0])*3
					var length=int(span[1])*3
					if length>0:
						var key=str(int(span[2]))+"."+str(int(span[3]))
						lamps[key]=lamps.get(key,0)+int(span[1])
					if not drawn:assert_true(start==read,[path,at,"unexpected empty batch"])
					for channel in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR] if drawn else []:
						assert_true(before[channel].slice(read,start)==after[channel].slice(write,write+start-read),[path,at,channel])
					write+=start-read
					read=start+length
					gone+=int(span[1])
				if not drawn:
					assert_true(write==0 and at==1356205,[path,at])
					continue
				assert_true(after[0].size()==write,[path,at,"tail"])
				var node=MeshInstance3D.new()
				var mesh=ArrayMesh.new()
				mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,after)
				node.mesh=mesh
				root.add_child(node)
				walk.foot=node.get_aabb().get_center()
				walk._nearby(node,{})
				var body=walk.attached[node.get_instance_id()]
				var collision=body.get_child(0).shape.get_faces()
				assert_true(body.collision_layer==8 and collision.size()==write,[path,at,"collision"])
				for j in mini(collision.size(),write):
					peak=maxf(peak,collision[j].distance_to(after[0][j]))
				node.free()
	for key in lamps:
		assert_true(lamps[key] in [84,58],key)
	assert_true(lamps.size()==211 and count==44 and gone==14240 and peak<.00006,"coverage")
	print("Signal panels=",count," removed=",gone," lamps=",lamps.size()," peak_mm=",peak*1000.," fails=",fails)
	places.queue_free()
	quit(0 if fails==0 else 1)

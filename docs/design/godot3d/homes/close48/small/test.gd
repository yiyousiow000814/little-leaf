extends SceneTree
var world
const SITES=[[10978.2,6908.2],[24248.1,7115.],[24590.1,7125.4],[6652.4,7042.9],[23063.11,7028.03],[27010.43,9366.17],[9058.,6996.4],[21959.62,6533.47],[21939.41,6483.68]]

func _initialize():run.call_deferred()

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	var places=world.get_node("places")
	for i in SITES.size():
		var r:Array=SITES[i]
		var eye:=Vector3(r[0],world.height_at(r[0],r[1])+1.51,r[1])
		world.walk.enter(eye)
		for t in 720:
			await process_frame
			if t>12 and not places.waiting_at(eye) and places.uploading.is_empty() and places.results.is_empty() and places.work.is_empty():break
		world.walk.refresh()
		for t in 3:await physics_frame
		var points:=PackedVector3Array()
		for key in places.active:
			if key<0 or places.cells[key][1]==3:continue
			for m in places.active[key].get_children():
				if not m is MeshInstance3D or not m.mesh:continue
				if not (m.global_transform*m.get_aabb()).grow(12.).has_point(eye):continue
				var v:PackedVector3Array=m.mesh.get_faces()
				var tr:Transform3D=m.global_transform
				for j in range(0,v.size(),3):
					var a:Vector3=tr*v[j]
					if absf(a.x-eye.x)>8 or absf(a.z-eye.z)>8:continue
					points.append(a)
					points.append(tr*v[j+1])
					points.append(tr*v[j+2])
		var f:=FileAccess.open(OS.get_environment("TMP48").path_join("site%d.bin"%i),FileAccess.WRITE)
		f.store_buffer(points.to_byte_array())
		f.close()
		print("SITE ",i," ",eye," ",world.walk.foot," faces ",points.size()/3)
		var walk=world.walk
		if i>=6:
			var ends=[]
			if i==6:
				ends=[Vector3(9058.43,71.2,6996.098),Vector3(9062.66,73.149,6993.121)]
			else:
				var h:=191.995 if i==7 else 202.888
				ends=[Vector3(eye.x-.36,h,eye.z),Vector3(eye.x+.36,h,eye.z)]
			for direction in 2:
				if direction:ends.reverse()
				walk.foot=ends[0]
				walk.refresh()
				await physics_frame
				await physics_frame
				walk.foot.y=walk.ground(walk.foot)
				var delta:Vector3=ends[1]-ends[0]
				delta.y=0.
				var steps:=ceili(delta.length()/.04)
				var peak:=0.
				var n:=0
				print("START ",walk.foot)
				for j in steps:
					var last:float=walk.foot.y
					if not walk.advance(delta/steps):break
					peak=maxf(peak,absf(walk.foot.y-last))
					n+=1
				print("END ",walk.foot," at ",i," ",direction," ",n,"/",steps," max ",peak)
		world.walk.leave()
	world.queue_free()
	for t in 6:await process_frame
	quit()

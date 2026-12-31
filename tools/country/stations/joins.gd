extends SceneTree
# Sample the actual clipped and uploaded route surfaces, including any
# duplicated page edges. Compare with the surveyed GLB rail heads in metres.
const Trim=preload("res://terrain/stations/trim.gd")
func _initialize():call_deferred("run")

func run():
	if not Trim.enabled():
		push_error("Pass -- --station-survey")
		quit(2)
		return
	var lines=preload("res://terrain/rails/main.gd").new()
	root.add_child(lines)
	lines.set_process(false)
	var failed=0
	var checked=0
	for k in 3:
		var points=[]
		for i in lines.pages.size():
			if Trim.area(AABB(lines.centers[i]-Vector3.ONE*115.,Vector3.ONE*230.))!=k:continue
			var page=lines.read_page(i)
			for child in page.get_children():
				if not child is MeshInstance3D:continue
				var a=child.mesh.surface_get_arrays(0)
				var vertices=a[Mesh.ARRAY_VERTEX]
				for id in a[Mesh.ARRAY_INDEX]:
					var p=vertices[id]+page.position
					var local=Trim.Joint.local(p,k)
					for j in Trim.Joint.JOINTS[k]:
						if absf(local.y-j[0])<.003 and absf(local.x-j[4])<1.1:
							points.append(Vector3(local.x,p.y,local.y))
							break
			page.free()
		for j in Trim.Joint.JOINTS[k]:
			for side in [-1.,1.]:
				var x=j[4]+side*(.72+j[6])
				var height=-INF
				var lo=INF
				var hi=-INF
				for p in points:
					if absf(p.z-j[0])<.003 and absf(p.x-x)<.19:height=maxf(height,p.y)
				for p in points:
					if absf(p.z-j[0])<.003 and absf(p.x-x)<.19 and p.y>=height-.006:
						lo=minf(lo,p.x)
						hi=maxf(hi,p.x)
				var dx=(lo+hi)*.5-x
				var dy=height-j[5]
				print("HEAD ",k," ",j[0]," ",x," dx=",dx," dy=",dy)
				checked+=1
				if not is_finite(dx) or absf(dx)>.005 or absf(dy)>.005:failed+=1
	print("RESULT ",checked," rail ends, ",failed," failures")
	lines.free()
	quit(1 if failed or checked!=30 else 0)

extends Node3D
## Insets stay inside the surveyed gap between the rear wall and the lane.
var sites = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json"))
var active := {}
var boxes := []

func focus(eye: Vector3):
	for r in sites:
		var id=int(r[0])
		if id not in [11215,11216,2585,8219]:continue
		var q=Vector3(r[1],r[2]-.12,r[3])
		var dist=q.distance_to(eye)
		if dist<320. and not active.has(id):
			var node=make_wall(r)
			var z=Vector3(r[4],0,r[5])
			node.transform=Transform3D(Basis(Vector3.UP.cross(z),Vector3.UP,z),q)
			add_child(node)
			active[id]=node
		elif dist>375. and active.has(id):
			active[id].queue_free()
			active.erase(id)

func box(x,y,z,w,h,d,color):
	boxes.append([Transform3D(Basis.from_scale(Vector3(w,h,d)),Vector3(x,y,z)),color])

func make_wall(r):
	boxes.clear()
	var w=r[6]
	var depth=r[7]
	var drop=r[2]-r[8]+.35
	var count=ceili(drop/3.98)
	var rise=drop/count
	var step=(depth-.56)/maxi(1,count-1) if depth>=2. else .075
	var upper=depth-step*(count-1)
	var stone=Color("95715a" if int(r[0])==5796 else "797671")
	var rail=Color("584536")
	var posts=ceili(w/1.55)
	for i in posts+1:
		box((i/float(posts)-.5)*(w-.1),.54,upper-.12,.088,1.12,.088,rail)
	for y in [.47,1.06]:
		box(0.,y,upper-.12,w,.08,.084,rail)
	var rng=RandomNumberGenerator.new()
	rng.seed=int(r[0])
	for i in count:
		var y=-rise*i
		var z=upper+i*step
		box(0,y-rise*.5,(z-.1)*.5,w,rise+.01,z+.1,stone)
		box(0,y-.06,(z-.06)*.5,w+.035,.12,z+.18,stone.lightened(.24))
		var rows=ceili((rise-.13)/.36)
		var dy=(rise-.13)/rows
		for j in rows:
			var x=-w*.5
			while x<w*.5-.01:
				var length=minf(rng.randf_range(.56,1.2),w*.5-x)
				if w*.5-x-length<.18:length=w*.5-x
				box(x+length*.5,y-.13-dy*(j+.5),z,length-.014,dy-.015,.054,stone.lightened(rng.randf_range(.045,.18)))
				x+=length
		if i==0 or step>.38:
			for j in range(int(w*1.9)):
				var x=rng.randf_range(-w*.46,w*.46)
				var g=rng.randf_range(.09,.23)
				box(x,.5*g+y,z-.31,g*1.55,g,g,Color("747849").lightened(rng.randf_range(0.,.18)))
	var mesh=BoxMesh.new()
	var mat=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.roughness=.98
	mesh.material=mat
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_colors=true
	mm.mesh=mesh
	mm.instance_count=boxes.size()
	for i in boxes.size():
		mm.set_instance_transform(i,boxes[i][0])
		mm.set_instance_color(i,boxes[i][1].srgb_to_linear())
	var result=MultiMeshInstance3D.new()
	result.multimesh=mm
	return result

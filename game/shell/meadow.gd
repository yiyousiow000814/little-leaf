extends RefCounted
# Bend shared tuft meshes at their tips. Seed positions are sampled on dry, unpaved ground.
static func vertex(buf,pt,col):
	buf.set_color(col)
	buf.set_normal(Vector3.UP)
	buf.add_vertex(pt)

static func tuft(kind,mat):
	var buf=SurfaceTool.new()
	buf.begin(Mesh.PRIMITIVE_TRIANGLES)
	buf.set_material(mat)
	var height=[.367,.655,.475,.373,.52][kind]
	var tip=[Color("a7c958"),Color("dcca7b"),Color("9bba47"),Color("adc956"),Color("98c859")][kind]
	var root=[Color("517f3d"),Color("829343"),Color("417844"),Color("598138"),Color("437549")][kind]
	var rng=RandomNumberGenerator.new()
	rng.seed=167+kind
	for j in 14:
		var x=Vector3.RIGHT.rotated(Vector3.UP,j*2.4)
		var side=x.cross(Vector3.UP)
		var p=x*rng.randf_range(.015,.34)
		var h=height*rng.randf_range(.54,1.23)
		var mid=p+x*.081+Vector3.UP*h*.767
		var end=p+x*rng.randf_range(.142,.39)+Vector3.UP*h*rng.randf_range(.81,1.097)
		var width=side*rng.randf_range(.011,.037)
		var hue=tip.lerp(root,rng.randf()*.38)
		for v in [p-width,p+width,mid+width*.61,mid+width*.61,mid-width*.61,p-width,mid-width*.61,mid+width*.61,end]:
			vertex(buf,v,root.lerp(hue,v.y/h))
		if kind==1 and j%3==0:
			for v in [end-width*.4,end+width*.4,end+x*.067+Vector3.UP*.198]:
				vertex(buf,v,Color("f7de97"))
		if kind>=2 and j%5==0:
			var petal=[Color("fff7dc"),Color("ff9b61"),Color("ffcf53")][kind-2]
			var tilt=rng.randf_range(-.65,.65)
			for l in 6:
				var d=Vector3.RIGHT.rotated(Vector3.UP,l*TAU/6.)
				var center=end+d*.063+Vector3.UP*(.031+d.x*tilt*.063)
				var breadth=d.cross(Vector3.UP)*.032
				for v in [end,center-breadth,center+d*.021,end,center+d*.021,center+breadth]:
					vertex(buf,v,Color("fbc042") if v==end else petal)
	return buf.commit()

# Folded leaf pairs spiral around the branch tip. Render as one instanced mesh per cell.
static func sprays(parent,mat):
	var _scene_quality=preload("res://quality/access.gd").current()
	var data=FileAccess.get_file_as_bytes("res://shell/festoons.bin").to_float32_array()
	var buf=SurfaceTool.new()
	buf.begin(Mesh.PRIMITIVE_TRIANGLES)
	buf.set_material(mat)
	var rng=RandomNumberGenerator.new()
	rng.seed=359
	# A leafy shoot, paired along a fine branch, with a softer downward fall.
	for j in 29:
		var z=(j+.5)/29.*1.83-.76
		var a=j*2.399963+rng.randf_range(-.32,.32)
		var dir=Vector3.RIGHT.rotated(Vector3.UP,a)
		var side=dir.cross(Vector3.UP)
		var spread=sqrt(max(.05,1.-z*z))
		var root=dir*.41*spread+Vector3.UP*.37*z
		var top=dir*spread*rng.randf_range(.77,1.03)+Vector3.UP*z*.67
		var bend=Vector3.UP*rng.randf_range(.045,.124)
		for sign_x in [-1.,1.]:
			for step in 2:
				var t=.32+.37*step+rng.randf_range(-.12,.12)
				var start=root.lerp(top,t)+bend*t
				var axis=(dir*.77+side*sign_x*(.81-step*.27)+Vector3.UP*(.51*z-.22+rng.randf_range(-.43,.33))).normalized()
				var length=rng.randf_range(.26,.454)
				var end=start+axis*length
				var mid=start.lerp(end,.42)+Vector3.UP*.21*length
				var cross_axis=axis.cross(Vector3.UP).normalized()
				var base=Color(.75,.83,.87).lerp(Color(1.,1.,.92),clamp(.58+.38*z+rng.randf_range(-.21,.19),0.,1.))
				var roll=rng.randf_range(-.13,.13)
				for face in [-1.,1.]:
					var wing=(cross_axis*face*.253+Vector3.UP*(face*roll-.079))*length
					var e=mid+wing
					var f=mid.lerp(end,.47)+wing*.79+Vector3.UP*length*.039
					for v in [start,mid,e,mid,f,e,mid,end,f]:
						vertex(buf,v,base*(.78 if v==start else 1.09 if v==end else .994+face*.047))
	var mesh=buf.commit()
	var batches={}
	for j in range(0,data.size(),8):
		var p=Vector3(data[j],data[j+1],data[j+2])
		var key=Vector2i(int(p.x/18),int(p.z/18))
		if not batches.has(key):batches[key]=[]
		batches[key].append(j)
	for cell in batches.values():
		var inst=MultiMesh.new()
		inst.transform_format=MultiMesh.TRANSFORM_3D
		inst.use_colors=true
		inst.mesh=mesh
		inst.instance_count=cell.size()
		for i in cell.size():
			var j=cell[i]
			inst.set_instance_color(i,Color(data[j+5],data[j+6],data[j+7]))
			inst.set_instance_transform(i,Transform3D(Basis(Vector3.UP,data[j+4]).scaled(Vector3.ONE*data[j+3]),Vector3(data[j],data[j+1],data[j+2])))
		var patch=MultiMeshInstance3D.new()
		patch.multimesh=inst
		_scene_quality.distance(patch,"plants",0.,52.,4.)
		patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		parent.add_child(patch)

static func plant(parent,mat):
	var _scene_quality=preload("res://quality/access.gd").current()
	var data=FileAccess.get_file_as_bytes("res://shell/meadow.bin").to_float32_array()
	var batches={}
	var models=[tuft(0,mat),tuft(1,mat),tuft(2,mat),tuft(3,mat),tuft(4,mat)]
	for j in range(0,data.size(),6):
		var p=Vector3(data[j],data[j+1],data[j+2])
		var key=Vector3i(int(p.x/42),int(data[j+5]),int(p.z/42))
		if not batches.has(key):batches[key]=[]
		batches[key].append(Transform3D(Basis(Vector3.UP,data[j+4]).scaled(Vector3.ONE*data[j+3]),p))
	for key in batches:
		var inst=MultiMesh.new()
		inst.transform_format=MultiMesh.TRANSFORM_3D
		inst.mesh=models[key.y]
		inst.instance_count=batches[key].size()
		for i in inst.instance_count:inst.set_instance_transform(i,batches[key][i])
		var patch=MultiMeshInstance3D.new()
		patch.multimesh=inst
		_scene_quality.distance(patch,"plants",0.,106.,6.)
		_scene_quality.scatter(patch)
		patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		parent.add_child(patch)

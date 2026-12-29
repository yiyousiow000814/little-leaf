extends RefCounted
# Unit shutters are instanced per house. Sun angle drives the whole street.
func quad(s,a,b,c,d,part):
	s.set_color(Color(1,1,1,part))
	for i in [0,1,2,0,2,3]:
		s.set_uv([Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.DOWN][i])
		s.add_vertex([a,b,c,d][i])

func rail(s,x,y,w,h):
	for i in 4:
		var a=TAU*(i+.5)/4.
		var b=TAU*(i+1.5)/4.
		var u=Vector3(w*cos(a),h*cos(a),.019*sin(a))
		var v=Vector3(w*cos(b),h*cos(b),.019*sin(b))
		var end=Vector3(1. if h>0. else 0.,-1. if w>0. else 0.,0.)
		var base=Vector3(x,y,0)
		quad(s,base+u,base+v,base+v+end,base+u+end,.85)

func build(homes,rows,mat):
	var s=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	quad(s,Vector3(-.5,0,0),Vector3(.5,0,0),Vector3(.5,-1,0),Vector3(-.5,-1,0),1.)
	for side in [-1,1]:
		rail(s,side*.488,0,.02,0.)
		rail(s,-.5,-.5+side*.483,0.,.023)
		var at=Vector3(side*.42,-.893,-.037)
		var to=Vector3(side*.42,-.707,-.013)
		for i in 5:
			var a=TAU*i/5.
			var b=TAU*(i+1)/5.
			var u=Vector3(.009*cos(a),0,.009*sin(a))
			var v=Vector3(.009*cos(b),0,.009*sin(b))
			quad(s,at+u,at+v,to+v,to+u,.5)
	s.generate_normals()
	var unit=s.commit()
	unit.surface_set_material(0,mat)
	var by_house={}
	for row in rows:
		var id=str(int(row[0]))
		if not by_house.has(id):by_house[id]=[]
		by_house[id].append(row)
	for id in by_house:
		var home=homes[id]
		var batch=MultiMesh.new()
		batch.transform_format=MultiMesh.TRANSFORM_3D
		batch.use_colors=true
		batch.use_custom_data=true
		batch.mesh=unit
		batch.instance_count=by_house[id].size()
		for i in batch.instance_count:
			var item=by_house[id][i]
			var axis=Vector3(item[4],0,item[5])
			var m=Basis(Vector3.UP.cross(axis)*item[6],Vector3.UP*item[7],axis*item[7])
			var hinge=Vector3(item[1],item[3],item[2])-home.position
			batch.set_instance_transform(i,Transform3D(m,hinge))
			if item.size()>=10:
				batch.set_instance_color(i,Color(item[9]))
				var drop=1. if item[8]<0 else 0.
				batch.set_instance_custom_data(i,Color(maxf(0.,float(item[8]))/90.,1.,drop,1.))
			else:
				batch.set_instance_color(i,Color(.36+.62*posmod(hash(id)+i*7,67)/66.,1.,1.,1.))
				batch.set_instance_custom_data(i,Color(0.,0.,0.,0.))
		var part=MultiMeshInstance3D.new()
		part.multimesh=batch
		part.extra_cull_margin=2.
		part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		home.add_child(part)

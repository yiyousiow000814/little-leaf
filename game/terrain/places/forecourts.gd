extends "res://terrain/places/leaf_approach.gd"
## #740, map replies 3 and 4. All distances are measured from the
## original doorway. The walking surface and drawn stair use the same boxes.

func build(holder:Node3D, slug:String):
	for color in ["baa990","988771","675f55","87523c","3d615e","d4c6ad"]:
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=Color(color)
		mat.roughness=.89
		materials[color]=mat
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/forecourts.json"))
	if slug=="leaf":
		for uid in rows[0]:
			var r=rows[0][uid]
			_frame(holder,uid,Vector3(r[0],r[1],r[2]),Vector3(r[3],0,r[4]))
			_court(r[5],r[6],r[7],r[8])
		_frame(holder,"Station",Vector3(9365.,65.1,7108.9),Vector3.FORWARD)
		for s in [-1.,1.]:
			_box(Vector3(s*1.44,.085,1.01),Vector3(.16,1.11,2.18),"988771")
		for z in [7099.412,7118.388]:
			_frame(holder,"Freight",Vector3(9361.5,65.70,z),Vector3.RIGHT)
			_box(Vector3(0,1.785,0),Vector3(9.04,5.53,.18),"d4c6ad")
			_gable()
			for side in [-1.,1.]:
				var axis:=Vector3(4.5,-side*1.87,0).normalized()
				var basis:=Basis(axis,Vector3.BACK.cross(axis),Vector3.BACK)
				_box(Vector3(side*2.25,5.31,0),Vector3(4.92,.17,.20),"87523c",basis)
	for uid in rows[1]:
		if (slug=="leaf") != (uid=="452"):continue
		var r=rows[1][uid]
		_frame(holder,uid,Vector3(r[0],r[1],r[2]),Vector3(r[3],0,r[4]))
		_lateral(r[5],r[6],int(r[7]),r[8])

func _slab(x:float,z:float,width:float,depth:float,level:float,bottom:float):
	_box(Vector3(x,(level+bottom)*.5,z),Vector3(width,level-bottom,depth),"baa990")

func _wall(a:Vector3,b:Vector3):
	var d:=b-a
	var size:=Vector3(.224,a.y+.44,.224)+Vector3(absf(d.x),0,absf(d.z))
	_box((a+b)*.5-Vector3.UP*(a.y+.29)*.5,size,"988771")
	_box((a+b)*.5+Vector3.UP*.091,Vector3(size.x+.012,.032,size.z+.012),"baa990")
	if a.y>.60:_rail(a,b)

func _court(w:float,depth:float,length:float,height:float):
	if depth<2.:
		# The repair shop is at a pavement corner. Return the upper landing
		# to the left edge of that pavement, rather than ending in mid-air.
		_slab(0.,depth+length+.61,2.02,1.22,height,-.17)
		_slab(-1.505,depth+length+.61,.99,1.22,height+.13,-.17)
		_rail(Vector3(1.,height,depth+length),Vector3(1.,height,depth+length+1.17))
		_rail(Vector3(1.,height,depth+length+1.17),Vector3(-1.95,height,depth+length+1.17))
	var n:=ceili(height/.17)
	var run:=length/(n-1)
	_slab(0.,depth*.5-.032,2.*w,depth+.064,0.,-.40)
	for i in range(1,n):
		_slab(0.,depth+(i-.5)*run,1.60,run,i*height/n,-.44)
	for sign_x in [-1.,1.]:
		var side:float=sign_x*(w+.112)
		var rim:float=sign_x*.912
		_wall(Vector3(side,height,.101),Vector3(side,height,depth-.112))
		if w>1.1:
			_wall(Vector3(side-sign_x*.224,height,depth+.112),Vector3(rim+sign_x*.224,height,depth+.112))
			_box(Vector3(side,height+.469,.101),Vector3(.046,1.28,.046),"3d615e")
		_wall(Vector3(rim,height,depth+.112),Vector3(rim,height,depth+length-.112))
		_rail(Vector3(sign_x*.768,0.,depth),Vector3(sign_x*.768,height,depth+length))
		_box(Vector3(sign_x*.768,.472,depth),Vector3(.046,1.29,.046),"3d615e")

func _lateral(half:float,side:float,steps:int,drop:float):
	var run:=.30
	var depth:=1.305
	_slab(0.,depth*.5,half*2.,depth,0.,drop-.28)
	for i in range(1,steps):
		_slab(side*(half+(i-.5)*run),depth*.5,run,depth,drop*i/steps,drop-.28)
	var start:=Vector3(-side*(half-.05),0.,1.254)
	var bend:=Vector3(side*half,0.,1.254)
	var finish:=Vector3(side*(half+(steps-1)*run-.035),drop*(steps-1)/steps,1.254)
	_box(start+Vector3.UP*.47,Vector3(.046,1.29,.046),"3d615e")
	_rail(start,bend)
	_rail(bend,finish)
	_rail(start,Vector3(start.x,0.,.12))

func _gable():
	# Close the exposed triangular roof section on both faces.
	var mesh:=SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var corners:=[Vector3(-4.52,4.55,0),Vector3(0,6.29,0),Vector3(4.52,4.55,0)]
	for j in [0,1,2,5,4,3, 0,3,4,4,1,0, 1,4,5,5,2,1, 2,5,3,3,0,2]:
		mesh.add_vertex(corners[j%3]+Vector3.BACK*(.09 if j<3 else -.09))
	mesh.generate_normals()
	var node:=MeshInstance3D.new()
	node.mesh=mesh.commit()
	node.material_override=materials["d4c6ad"]
	root.add_child(node)
	root.get_node("/root/Quality").distance(node,"scenery",0.,104.)

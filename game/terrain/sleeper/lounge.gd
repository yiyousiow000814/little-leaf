extends RefCounted
## Keep the supplied GLBs intact. Work in the car's own coordinate system.
## Both end caps overlap the end room. Cut through the middle of the
## 80 mm thick elliptical walnut sill, keeping the outside of the nose.

static func end_coord(p: Vector3, direction: float) -> Vector2:
	return Vector2((direction*p.x-8.22)/1.652,p.z/1.72)

static func open_end(body, direction: float):
	var shell=body.find_child("车身",true,false)
	var mesh=ArrayMesh.new()
	for s in shell.mesh.get_surface_count():
		var data=shell.mesh.surface_get_arrays(s)
		var points=data[Mesh.ARRAY_VERTEX]
		var normals=data[Mesh.ARRAY_NORMAL]
		var colors=data[Mesh.ARRAY_COLOR]
		var uv=data[Mesh.ARRAY_TEX_UV]
		var indices=data[Mesh.ARRAY_INDEX]
		var keep=PackedInt32Array()
		var cuts={}
		for k in range(0,indices.size(),3):
			var a=points[indices[k]]
			var b_pos=points[indices[k+1]]
			var c_pos=points[indices[k+2]]
			if minf(a.x*direction,minf(b_pos.x*direction,c_pos.x*direction))<8.34 or minf(a.y,minf(b_pos.y,c_pos.y))<.4 or maxf(a.y,maxf(b_pos.y,c_pos.y))>.57:
				for h in 3:keep.append(indices[k+h])
				continue
			var face=indices.slice(k,k+3)
			var poly=[]
			for h in 3:
				var i=face[h-1]
				var j=face[h]
				var u=end_coord(points[i],direction)
				var v=end_coord(points[j],direction)
				var outside=v.length_squared()>=1.
				if (u.length_squared()>=1.)!=outside:
					var edge=Vector2i(mini(i,j),maxi(i,j))
					if not cuts.has(edge):
						var delta=v-u
						var b=delta.dot(u)
						var d=delta.length_squared()
						var t=(-b+(1. if outside else -1.)*sqrt(maxf(0.,b*b-d*(u.length_squared()-1.))))/d
						cuts[edge]=points.size()
						points.append(points[i].lerp(points[j],t))
						normals.append(normals[i].lerp(normals[j],t).normalized())
						colors.append(colors[i].lerp(colors[j],t))
						uv.append(uv[i].lerp(uv[j],t))
					poly.append(cuts[edge])
				if outside:poly.append(j)
			for h in range(2,poly.size()):
				keep.append_array(PackedInt32Array([poly[0],poly[h-1],poly[h]]))
		data[Mesh.ARRAY_VERTEX]=points
		data[Mesh.ARRAY_NORMAL]=normals
		data[Mesh.ARRAY_COLOR]=colors
		data[Mesh.ARRAY_TEX_UV]=uv
		data[Mesh.ARRAY_TANGENT]=null
		data[Mesh.ARRAY_INDEX]=keep
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	shell.mesh=mesh

# Ring centre (x,z), forward unit vector, velvet. Measured from the four
# feet, since the passenger's sitting marker can differ by up to 14 cm.
const CHAIRS={"1_1":[
	[-8.79, -0.0, 1.0, 0.0, "velT"],
	[-2.055, -0.21, 0.0, -1.0, "velP"],
	[0.47331, 1.25814, 0.58104, 0.81388, "velT"],
	[1.58169, 1.25814, -0.58104, 0.81388, "velT"],
	[2.52831, -1.25814, 0.58104, -0.81388, "velP"],
	[3.63669, -1.25814, -0.58103, -0.81388, "velP"],
	[4.58331, -1.25814, 0.58104, -0.81388, "velT"],
	[5.69169, -1.25814, -0.58103, -0.81388, "velT"]],
"1_2":[
	[-7.74669, 1.25814, 0.58104, 0.81388, "velP"],
	[-6.63831, 1.25814, -0.58104, 0.81388, "velP"],
	[-5.69169, -1.25814, 0.58104, -0.81388, "velP"],
	[-4.58331, -1.25814, -0.58103, -0.81388, "velP"],
	[-3.63669, 1.25814, 0.58104, 0.81388, "velP"],
	[-2.52831, 1.25814, -0.58104, 0.81388, "velP"],
	[2.52831, -1.25814, 0.58104, -0.81388, "velP"],
	[3.63669, -1.25814, -0.58103, -0.81388, "velP"],
	[4.52093, -1.25939, 0.3429, -0.93937, "velP"]],
"1_3":[
	[-7.8425, -1.31, 1.0, 0.0, "velP"],
	[-6.5425, -1.31, -1.0, 0.0, "velP"],
	[-5.7875, 1.31, 1.0, 0.0, "velT"],
	[-4.4875, 1.31, -1.0, 0.0, "velT"],
	[-3.7325, -1.31, 1.0, 0.0, "velP"],
	[-2.4325, -1.31, -1.0, 0.0, "velP"],
	[-1.6775, 1.31, 1.0, 0.0, "velT"],
	[-0.3775, 1.31, -1.0, 0.0, "velT"],
	[0.3775, -1.31, 1.0, 0.0, "velP"],
	[1.6775, -1.31, -1.0, 0.0, "velP"]],
"1_6":[
	[-5.69169, 1.25814, 0.58104, 0.81388, "velT"],
	[-4.58331, 1.25814, -0.58104, 0.81388, "velT"],
	[-1.58169, -1.25814, 0.58104, -0.81388, "velP"],
	[-0.47331, -1.25814, -0.58103, -0.81388, "velP"],
	[5.46581, -1.25814, 0.58104, -0.81388, "velP"],
	[6.57419, -1.25814, -0.58103, -0.81388, "velP"]],
}

# Only refine complete tub chairs. Other furniture shares the velvet.
static func soften(data, seats, fabric, mesh, materials, mat):
	var points=data[Mesh.ARRAY_VERTEX]
	var indices=data[Mesh.ARRAY_INDEX]
	var combined=[]
	for seat in seats:
		if seat[4]!=fabric:continue
		var center=Vector2(seat[0],seat[1])
		var selected=PackedInt32Array()
		var rest=PackedInt32Array()
		for k in range(0,indices.size(),3):
			var p=points[indices[k]]
			var inside=p.y>.16 and p.y<.81 and Vector2(p.x,p.z).distance_squared_to(center)<.39*.39
			var dst=selected if inside else rest
			for h in 3:dst.append(indices[k+h])
		if selected.size()!=660*3:continue
		data[Mesh.ARRAY_INDEX]=selected
		var refined=preload("res://terrain/sleeper/rounded.gd").refine(data,true,1)
		if combined.is_empty():
			combined=refined
		else:
			var base=combined[Mesh.ARRAY_VERTEX].size()
			for id in refined[Mesh.ARRAY_INDEX]:combined[Mesh.ARRAY_INDEX].append(base+id)
			for attr in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
				combined[attr].append_array(refined[attr])
		indices=rest
	if not combined.is_empty():
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,combined)
		materials.append(mat)
	data[Mesh.ARRAY_INDEX]=indices
	return indices.is_empty()

# Turned upholstery skirt and flared brass ferrules. All of the chairs
# sharing a finish are submitted together, including the distant version
# where the original legs are missing.
static func turn(st, center:Vector2, profile, sides:int, velvet=false):
	for i in sides:
		var v=Vector2.from_angle(TAU*i/sides)
		var w=Vector2.from_angle(TAU*(i+1)/sides)
		for j in range(1,profile.size()):
			var a=profile[j-1]
			var b=profile[j]
			var n=Vector2(b.y-a.y,a.x-b.x).normalized()
			var next=n
			var prev=n
			if not velvet:
				if j>1:
					var delta=a-profile[j-2]
					var incoming=Vector2(delta.y,-delta.x).normalized()
					if n.dot(incoming)>.58:prev=(n+incoming).normalized()
				if j+1<profile.size():
					var delta=profile[j+1]-b
					var outgoing=Vector2(delta.y,-delta.x).normalized()
					if n.dot(outgoing)>.58:next=(n+outgoing).normalized()
			var order=[2,3,1] if a.x==0. else ([0,2,1] if b.x==0. else [0,2,1,2,3,1])
			for h in order:
				var radial=v if h<2 else w
				var p=a if h%2==0 else b
				var xz=center+radial*p.x
				var normal=prev if h%2==0 else next
				st.set_normal(Vector3(normal.x*radial.x,normal.y,normal.x*radial.y))
				st.set_color(Color(.04,.37,.45) if velvet else Color(.16,.69,.49))
				st.add_vertex(Vector3(xz.x,p.y,xz.y))

static func support(cabin, seats, finishes, near_view):
	var mesh=ArrayMesh.new()
	for key in ["brass","velT","velP"]:
		if not finishes.has(key):continue
		if key!="brass" and not seats.any(func(seat):return seat[4]==key):continue
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for seat in seats:
			var ring=Vector2(seat[0],seat[1])
			var front=Vector2(seat[2],seat[3])
			if key=="brass":
				for x in [-.21,.23]:
					for z in [-.20,.20]:
						var foot=ring+x*front+z*front.orthogonal()
						turn(st,foot,[Vector2(0,.009),Vector2(.019,.009),Vector2(.021,.014),
							Vector2(.021,.019),Vector2(.018,.022),Vector2(.021,.141),
							Vector2(.023,.146),Vector2(.025,.15),Vector2(.025,.155),
							Vector2(.023,.158),Vector2(.023,.179),Vector2(.021,.184),
							Vector2(.016,.187),Vector2(0,.187)],24 if near_view else 10)
			elif key==seat[4]:
				turn(st,ring+front*.009,[Vector2(0,.186),Vector2(.291,.186),Vector2(.302,.213),
					Vector2(.302,.248),Vector2(.295,.277),Vector2(.292,.296),Vector2(.286,.32),Vector2(.24,.339),Vector2(0,.339)],48 if near_view else 24,true)
		st.index()
		st.set_material(finishes[key])
		st.commit(mesh)
	var node=MeshInstance3D.new()
	node.name="ChairBases"
	node.mesh=mesh
	cabin.add_child(node)

# The decimated cookware has irregular normals at the lip. Restore
# surfaces of revolution within the measured bounds, keeping the actual
# handles, stove rings, knobs, cutlery and extractor from the model.
static func cookware(data, copper:bool):
	var indices=data[Mesh.ARRAY_INDEX]
	var points=data[Mesh.ARRAY_VERTEX]
	var keep=PackedInt32Array()
	for k in range(0,indices.size(),3):
		var v=points[indices[k]]
		var vessel=(v.y<1.13 and v.y>.95 and v.z<-1.2 and v.x>3.39 and v.x<4.51) if copper else (v.y>.94 and v.z<-.044 and v.z>-.36 and v.x>4.34 and v.x<6.02)
		if not vessel:
			for h in 3:keep.append(indices[k+h])
	if indices.size()-keep.size()!=(316 if copper else 236)*3:return null
	data[Mesh.ARRAY_INDEX]=keep
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	if copper:
		for pot in [Vector3(3.545,.131,1.088),Vector3(3.945,.113,1.038),Vector3(4.345,.141,1.118)]:
			var r=pot.y
			var lip=pot.z
			turn(st,Vector2(pot.x,-1.36),[Vector2(0,.957),Vector2(r-.016,.957),
				Vector2(r-.006,.961),Vector2(r-.001,.969),Vector2(r,.979),
				Vector2(r,lip-.009),Vector2(r+.002,lip-.006),Vector2(r+.002,lip-.003),
				Vector2(r,lip),Vector2(r-.003,lip),Vector2(r-.005,lip-.003),
				Vector2(r-.005,.98),Vector2(r-.01,.97),Vector2(r-.022,.967),Vector2(0,.967)],48)
	else:
		for x in [4.505,5.855]:
			var profile=[Vector2(0,.948),Vector2(.147,.948),Vector2(.15,.951),Vector2(.15,.955)]
			for j in 17:
				var theta=j*PI/32.
				profile.append(Vector2(.147*cos(theta),.957+.119*sin(theta)))
			profile[-1].x=0.
			turn(st,Vector2(x,-.2),profile,48)
	st.index()
	return st.commit_to_arrays()

# Four floating instrument bezels originally sat forward of the sloping
# console. Span the gap with a radiused walnut ledge seated into the shell.
static func console(cabin, mat):
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profile=[Vector2(.045,.784),Vector2(.014,.798),Vector2(0,.823),
		Vector2(0,.865),Vector2(.004,.875),Vector2(.015,.881)]
	var prev=[]
	for j in profile.size():
		var r=profile[j]
		var rim=[]
		for corner in 4:
			var angle=PI*.5*corner
			var c=Vector2(-9.39,0.)+Vector2.from_angle(angle+PI*.25)*Vector2(.16,.44)*sqrt(2.)
			for i in 9:
				var p=c+(.097-r.x)*Vector2.from_angle(angle+i*PI/16.)
				rim.append(Vector3(p.x+.29*p.y*p.y,r.y,p.y))
		for i in rim.size():
			var a=rim[i-1]
			var b=rim[i]
			var face=[]
			if j==0:face=[Vector3(-9.39,r.y,0),b,a]
			else:face=[prev[i-1],prev[i],a,a,prev[i],b]
			if j==profile.size()-1:face.append_array([Vector3(-9.39,r.y,0),a,b])
			for p in face:
				st.set_color(Color(.28,.74,.5))
				st.add_vertex(p)
		prev=rim
	st.generate_normals()
	st.set_material(mat)
	var node=MeshInstance3D.new()
	node.name="InstrumentLedge"
	node.mesh=st.commit()
	cabin.add_child(node)

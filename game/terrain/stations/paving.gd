extends RefCounted
# The landing is a rotated 20.5 m x 26 m rectangle. End the outer cut
# stones at the wooden trestle, including at the foot of the stairs.
static func build(parent,kind,material):
	if kind==0:return
	var mesh=SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	mesh.set_material(material)
	if kind==2:
		var edges=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/stations/coast/edge.json"))
		for front in edges:
			for i in range(front.size()-1):
				var a=Vector3(front[i][0],front[i][1],front[i][2])-parent.position
				var b=Vector3(front[i+1][0],front[i+1][1],front[i+1][2])-parent.position
				if a.distance_to(b)<.005:continue
				var n=(b-a).cross(Vector3.UP).normalized()
				mesh.set_normal(n)
				mesh.set_color(Color(.55,.475,.358))
				for point in [a,b,b+Vector3.DOWN*.012,a,b+Vector3.DOWN*.012,a+Vector3.DOWN*.012]:
					mesh.add_vertex(point)
				mesh.set_color(Color(.37,.32,.25))
				for point in [a,b,b+Vector3.DOWN*1.55,a,b+Vector3.DOWN*1.55,a+Vector3.DOWN*1.55]:
					mesh.add_vertex(point+Vector3.DOWN*.012)
	else:
		var a=Vector2(3950.,7853.4)-Vector2(parent.position.x,parent.position.z)
		var b=a+Vector2(-13.9,-22.)
		var c=b+Vector2(17.3,-11.)
		var d=a+Vector2(17.3,-11.)
		var top=69.36-parent.position.y
		var boundary=PackedVector2Array([Vector2(-80,-60),Vector2(-28.2,-60),Vector2(-28.2,60),Vector2(-80,60)])
		mesh.set_normal(Vector3.UP)
		for i in range(32):
			for j in range(36):
				var u=a.lerp(b,i/32.)+(d-a)*(j/36.)
				var step=(b-a)/32.
				var across=(d-a)/36.
				var outline=PackedVector2Array([u,u+step,u+step+across,u+across])
				for shape in Geometry2D.intersect_polygons(outline,boundary):
					if shape.size()<3:continue
					var center=Vector2.ZERO
					for pt in shape:center+=pt
					center/=shape.size()
					var value=.92+.12*absf(sin(i*17.79+j*31.32))
					for n in shape.size():
						var p=shape[n]
						var q=shape[(n+1)%shape.size()]
						var edge=p.lerp(center,.028)
						var end=q.lerp(center,.028)
						mesh.set_color(Color(.61,.56,.43)*value)
						for point in [center,edge,end]:mesh.add_vertex(Vector3(point.x,top,point.y))
						mesh.set_color(Color(.425,.39,.31)*value)
						for point in [edge,p,q,edge,q,end]:
							mesh.add_vertex(Vector3(point.x,top-(.005 if point==p or point==q else 0.),point.y))
	var group=Node3D.new()
	var node=MeshInstance3D.new()
	node.mesh=mesh.commit()
	parent.add_child(group)
	group.add_child(node)

# Preserve the survey's cut stones, curves and gaps. Supply the fragment shader
# with three distances in metres, ignoring the triangulation inside each tile.
static func dress(node:MeshInstance3D):
	var src=node.mesh
	var dst=ArrayMesh.new()
	for s in src.get_surface_count():
		var a=src.surface_get_arrays(s)
		var finish=src.surface_get_material(s)
		if finish.resource_name=="stone":
			var count={}
			var ids=a[Mesh.ARRAY_INDEX]
			for i in range(0,ids.size(),3):
				for j in 3:
					var b=ids[i+(j+1)%3]
					var c=ids[i+(j+2)%3]
					var edge=Vector2i(mini(b,c),maxi(b,c))
					count[edge]=count.get(edge,0)+1
			var pts=PackedVector3Array()
			var normals=PackedVector3Array()
			var colors=PackedColorArray()
			var u=PackedVector2Array()
			var v=PackedVector2Array()
			var points=a[Mesh.ARRAY_VERTEX]
			for i in range(0,ids.size(),3):
				var inactive=Vector3.ZERO
				var heights=Vector3.ZERO
				for j in 3:
					var b=ids[i+(j+1)%3]
					var c=ids[i+(j+2)%3]
					var axis=points[c]-points[b]
					if count[Vector2i(mini(b,c),maxi(b,c))]>1:
						inactive[j]=1.
					else:
						heights[j]=axis.normalized().cross(points[ids[i+j]]-points[b]).length()
				for j in 3:
					var k=ids[i+j]
					pts.append(points[k])
					normals.append(a[Mesh.ARRAY_NORMAL][k])
					colors.append(a[Mesh.ARRAY_COLOR][k])
					var distance=inactive
					distance[j]+=heights[j]
					u.append(Vector2(distance.x,distance.y))
					v.append(Vector2(distance.z,1.))
			a=[]
			a.resize(Mesh.ARRAY_MAX)
			a[Mesh.ARRAY_VERTEX]=pts
			a[Mesh.ARRAY_NORMAL]=normals
			a[Mesh.ARRAY_COLOR]=colors
			a[Mesh.ARRAY_TEX_UV]=u
			a[Mesh.ARRAY_TEX_UV2]=v
		dst.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		dst.surface_set_material(s,finish)
	node.mesh=dst

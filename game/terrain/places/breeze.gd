extends RefCounted
## Surveyed approaches to the inhabited pier and two paths that had
## continued into the door at the road elevation. Never change an anchor.
## Geometry is shared by the visible page and Footpath's near collision.

const BREAKS := {
	"town/breeze/streets00.bin":[4233459,4899352,8476687,9526472,9536624],
	"town/breeze/houses00.bin":[3277162,7183481,7189193],
	"town/breeze/earth00.bin":[2775087,2721405,594056],
	"town/breeze/fixtures00.bin":[3594006,3910297],
}

static func fit(source:String,offset:int,geometry:Array):
	if not BREAKS.has(source) or offset not in BREAKS[source]:return
	var vertices:PackedVector3Array=geometry[0].to_vector3_array()
	var normals:PackedVector3Array=geometry[1].to_vector3_array()
	var paint:PackedColorArray=geometry[2].to_color_array()
	# Skip a replaced page rather than addressing revised triangles.
	const SIZE := {7183481:300,7189193:480,594056:1169,4233459:3191,4899352:3588,8476687:6458,3277162:60,2775087:912,2721405:828,3594006:2037,3910297:1050,9526472:748,9536624:5654}
	if vertices.size()!=3*SIZE[offset]:return
	var p:=Vector3(6966.37,2.819,15117.92)
	var dock:=Basis(Vector3.UP,.216)
	var timber:=Color("977458")
	if offset in [9526472,3910297]:
		p=Vector3(7223.107,2.003,15183.762)
		dock=Basis(Vector3.UP,.269)
	if offset==7183481 or offset==7189193:
		# The thatch originally curled down to 4.048 m over the 3.34 m road.
		# Open the eaves while preserving the ridge, post feet and roof plan.
		const RIDGE:=7.36279
		const PITCH:=.515
		for j in vertices.size():
			if offset==7183481:
				vertices[j].y=RIDGE+(vertices[j].y-RIDGE)*PITCH
				normals[j].y/=PITCH
				normals[j]=normals[j].normalized()
			elif vertices[j].y>4.:
				vertices[j].y+=(RIDGE-4.6)*(1.-PITCH)
	elif offset==594056:
		# 16693. The path was draped over the waiting shelter at road
		# height. End it at the north posts and return to the 2.10 m deck
		# with six dressed stone treads between the centre posts.
		p=Vector3(6742.503,2.1,15270.802)
		var axis:=Basis(Vector3.UP,PI-.0432)
		# Long triangles can cross the whole shelter even if all three
		# corners lie outside it. Split the road end at the retaining wall.
		for j in range(vertices.size()-3,-1,-3):
			var face:=vertices.slice(j,j+3)
			var bounds:=AABB(axis.transposed()*(face[0]-p),Vector3.ZERO)
			for k in [1,2]:bounds=bounds.expand(axis.transposed()*(face[k]-p))
			if bounds.end.y<-.01 or bounds.end.z<.5 or bounds.position.z>6.45:continue
			if bounds.end.x < -3.22 or bounds.position.x > 3.22:continue
			var tint:=paint[j]
			var normal:=normals[j]
			var edge:=Plane(-axis.z,p+axis.z*6.45)
			var clipped:=Geometry3D.clip_polygon(face,edge)
			for k in 3:
				vertices.remove_at(j)
				normals.remove_at(j)
				paint.remove_at(j)
			for k in range(1,clipped.size()-1):
				for idx in [0,k,k+1]:
					vertices.append(clipped[idx])
					normals.append(normal)
					paint.append(tint)
		var stone:=Color("b89778")
		var lip:=Color("e2c38e")
		for i in 6:
			var tread:=4.43+.30*i
			var rise:=(i+1)*.175
			var end:=6.56 if i==5 else tread+.30
			box(vertices,normals,paint,p+Vector3.UP*rise,axis,.25,tread,end,1.86,rise+.18,stone)
			box(vertices,normals,paint,p+Vector3.UP*(rise+.008),axis,.25,tread-.022,tread+.055,1.855,.036,lip)
			for side in [-1.,1.]:
				var x:float=.25+side*1.015
				box(vertices,normals,paint,p+Vector3.UP*(rise+.105),axis,x,tread-.035,end-.035,.17,rise+.25,stone)
				box(vertices,normals,paint,p+Vector3.UP*(rise+.14),axis,x,tread-.048,end-.038,.19,.036,lip)
		for span in [Vector2(-3.23,-.85),Vector2(1.35,3.22)]:
			var mid:float=(span.x+span.y)*.5
			box(vertices,normals,paint,p+Vector3.UP*1.063,axis,mid,6.34,6.66,span.y-span.x,1.28,stone)
			box(vertices,normals,paint,p+Vector3.UP*1.12,axis,mid,6.32,6.67,span.y-span.x,.059,lip)
	elif offset in [2775087,3594006,3910297]:
		# The automatic rails crossed the opening from bank to bank.
		# Keep the return posts and terminate both rails beside the steps.
		var l:={2775087:654,3594006:1134,3910297:273}[offset] as int
		var r:={2775087:834,3594006:1491,3910297:1050}[offset] as int
		for j in range((r-1)*3,l*3-1,-3):
			var tri:=[]
			var far_left:=true
			var far_right:=true
			for k in 3:
				var x:=dock.x.dot(vertices[j+k]-p)
				tri.append(x)
				far_left=far_left and x<.89
				far_right=far_right and x>-.89
			if (far_left and far_right) or (not far_left and not far_right):
				for k in 3:
					vertices.remove_at(j)
					normals.remove_at(j)
					paint.remove_at(j)
			else:
				for k in 3:
					if absf(tri[k])<.89:
						vertices[j+k]+=dock.x*((.89 if not far_left else -.89)-tri[k])
	elif offset==2721405:
		# The quay coping had protruded through the turning platform.
		for j in range(792*3,810*3):
			if vertices[j].y>2.1:vertices[j].y-=.12
	elif offset==9536624:
		# At the east end the road meets the public pier at an angle.
		# Turn onto the pier before descending, retaining the dry landing.
		p=Vector3(7277.60,2.210,15294.)
		dock=Basis(Vector3.UP,-1.279)
		for j in vertices.size():
			var rel:=vertices[j]-p
			var d:=dock.z.dot(rel)
			if d<-.52 or d>3.75 or absf(dock.x.dot(rel))>1.57:continue
			vertices[j].y=minf(vertices[j].y,2.155-.61*clampf((d-1.41)/1.15,0.,1.))
		box(vertices,normals,paint,p,dock,0.,-.45,1.90,1.7,.32,timber)
		for i in range(1,4):
			box(vertices,normals,paint,p-Vector3.UP*(.165*i),dock,0.,1.90+(i-1)*.30,1.90+i*.30,1.7,.34,timber)
	elif offset==9526472:
		for j in vertices.size():
			var rel:=vertices[j]-p
			var d:=dock.z.dot(rel)
			if d<-.55 or d>3.65 or absf(dock.x.dot(rel))>2.4:continue
			vertices[j].y=minf(vertices[j].y,1.546)
		box(vertices,normals,paint,p,dock,0.,-.22,.98,1.80,.34,timber)
		for i in range(1,3):
			box(vertices,normals,paint,p-Vector3.UP*(.151*i),dock,0.,.98+(i-1)*.30,.98+i*.30,1.8,.31,timber)
	elif offset==8476687:
		box(vertices,normals,paint,p,dock,0.,-.48,1.24,1.8,.34,timber)
		for i in range(1,8):
			box(vertices,normals,paint,p-Vector3.UP*(.159*i),dock,0.,1.24+(i-1)*.30,1.24+i*.30,1.8,.51,timber)
	elif offset==3277162:
		# Restaurant 9753. The existing stone steps stopped above sand.
		# Return across the facade to keep the table outside the run.
		p=Vector3(6695.9975,19.95,15007.3896)
		var axes:=Basis(Vector3.UP,.041)
		vertices.clear()
		normals.clear()
		paint.clear()
		var stone:=Color("bfa07e")
		box(vertices,normals,paint,p,axes,.4,.012,1.25,2.28,1.12,stone)
		for i in range(1,5):
			box(vertices,normals,paint,p-Vector3.UP*(.169*i),axes,1.37,1.25+(i-1)*.30,1.25+i*.30,1.,1.12-.169*i,stone)
	else:
		var mill:=offset==4233459
		p=Vector3(6392.2529,27.06,14925.72) if mill else Vector3(6736.8974,2.069,15268.3599)
		var axis:=Basis(Vector3.UP,-1.9208 if mill else 3.09838)
		var count:=10 if mill else 4
		var end:=1.24+.30*count
		var rise:=.165 if mill else .167
		# Bring the old paving under the stair, then rejoin its own grade.
		for j in vertices.size():
			if not mill:
				# Close the thin gap to 16693's paving along the road seam.
				var rel:=vertices[j]-Vector3(6742.503,0.,15270.802)
				var along:=axis.z.dot(rel)
				var across:=axis.x.dot(rel)
				if along>6.5 and along<7.9 and across>.57 and across<.79:
					vertices[j]+=axis.x*.055
			var delta:=vertices[j]-p
			var d:=axis.z.dot(delta)
			var side:=axis.x.dot(delta)
			if d<-.035 or d>end+1.6 or absf(side)>1.18:continue
			var bed:=p.y-.18+clampf((d-1.24)/(end-1.24),0.,1.)*count*rise
			vertices[j].y=minf(vertices[j].y,lerpf(bed,vertices[j].y,smoothstep(end-.6,end+.1,d)))
		var stone:=Color("bb987a")
		for i in range(count+1):
			var start:=.014 if i==0 else 1.24+(i-1)*.30
			var finish:=1.24+i*.30
			if i==count:finish+=.36 if mill else 1.12
			var shift:=(-.046 if mill else -.16)*(start+finish)*.5
			box(vertices,normals,paint,p+Vector3.UP*i*rise,axis,shift,start,finish,1.42,.4+i*rise,stone)
	geometry[0]=vertices.to_byte_array()
	geometry[1]=normals.to_byte_array()
	geometry[2]=paint.to_byte_array()

static func box(v:PackedVector3Array,n:PackedVector3Array,c:PackedColorArray,origin:Vector3,b:Basis,side:float,a:float,z:float,width:float,height:float,tint:Color):
	var pivot:=origin+b*Vector3(side,-height*.5,(a+z)*.5)
	var size:=Vector3(width,height,z-a)
	var mesh:=BoxMesh.new().get_mesh_arrays()
	for k in mesh[Mesh.ARRAY_INDEX]:
		v.append(pivot+b*(mesh[Mesh.ARRAY_VERTEX][k]*size))
		n.append(b*mesh[Mesh.ARRAY_NORMAL][k])
		c.append(tint)

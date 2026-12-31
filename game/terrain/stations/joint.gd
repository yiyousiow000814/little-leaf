extends RefCounted
# Survey of the 15 boundaries, in metres. Each row is a joint, not a route.
# chainage, outward sign, legacy centre/railhead, platform centre/railhead,
# extra half rail spacing, lateral and vertical derivatives heading out.
const JOINTS=[
	[[7055.,-1.,9324.9016,64.0358,9324.91,64.,.0325,-.0018,.0072],
	[7055.,-1.,9341.6191,64.32,9341.6534,64.3,.0377,-.0225,0.],
	[7055.,-1.,9352.0478,64.3275,9352.1767,64.3,.0377,-.022,.0006],
	[7183.,1.,9352.12,64.2835,9352.0247,64.3,.0267,0.,-.0048],
	[7211.,1.,9326.1039,63.702,9325.93,64.,.0959,.0016,-.0097],
	[7211.,1.,9341.481,64.1352,9341.5514,64.3,.0331,-.0221,-.0129]],
	[[7778.,-1.,3988.,75.8996,3988.,75.7,.0325,0.,.004],
	[7778.,-1.,4000.4,75.9089,4000.4,75.7,.0325,0.,.0059],
	[7778.,-1.,4005.,75.9283,4005.,75.7,.0325,0.,.0044],
	[7934.,1.,3988.,75.5117,3988.,75.7,.0325,0.,-.0103],
	[7934.,1.,4000.4,75.3981,4000.4,75.7,.0325,0.,-.0112],
	[7934.,1.,4004.7657,75.4636,4005.,75.7,.0325,-.0886,-.0119]],
	[[0.,-1.,.0287,19.5977,.002,19.3,.0325,0.,.007],
	[0.,-1.,12.4361,19.7135,12.402,19.3,.0325,0.,.012],
	[0.,-1.,17.0293,19.609,17.102,19.3,.0325,0.,.008]]]
const LENGTH=21.
const ANGLE=6.92*PI/180.

static func local(p:Vector3,k:int):
	if k!=2:return Vector2(p.x,p.z)
	return Vector2(p.x-6142.09,p.z-10788.1).rotated(ANGLE)

# Hermite offset matches the flat platform and tapers to zero slope at the
# other end. Keep old line data, platforms and the original GLBs untouched.
static func adjust(p:Vector3,k:int,steel:bool):
	var pos=local(p,k)
	var best=2.92
	var selected=[]
	for row in JOINTS[k]:
		var r=(pos.y-row[0])*row[1]
		if r<-.002 or r>=LENGTH:continue
		var err=absf(pos.x-row[2]-row[7]*r)
		if err<best:
			best=err
			selected=row
	if selected.is_empty():return Vector3.ZERO
	var j=selected
	var d=maxf(0.,(pos.y-j[0])*j[1])
	var t=d/LENGTH
	var h=(1.-t)*(1.-t)
	var weight=(1.+2.*t)*h
	var dx=(j[4]-j[2])*weight-j[7]*d*h
	var dy=(j[5]-j[3])*weight-j[8]*d*h
	if steel:
		var lateral=pos.x-j[2]-j[7]*d
		dx+=j[6]*clampf(lateral/.60,-1.,1.)*weight
	return Vector3(dx,dy,0.).rotated(Vector3.UP,ANGLE) if k==2 else Vector3(dx,dy,0.)

static func blend(k:int,pos:Vector3):
	var p=local(pos,k)
	var offset=absf(p.y)
	if k==0:offset=minf(absf(p.y-7055.),absf(p.y-(7183. if p.x>9347. else 7211.)))
	if k==1:offset=minf(absf(p.y-7778.),absf(p.y-7934.))
	return 1.-smoothstep(3.,32.,offset)

# Short gravel shoulders close the open cross sections under the sleepers.
# Keep the two running surfaces exposed. No flat quad over the rail heads.
static func shoulders(site,k,material):
	var geom=SurfaceTool.new()
	geom.begin(Mesh.PRIMITIVE_TRIANGLES)
	geom.set_material(material)
	for j in JOINTS[k]:
		var last=[]
		for step in range(15):
			var d=step*.5
			var u=d/7.
			var blend=smoothstep(0.,1.,u)
			var rise=j[5]+j[8]*d*blend
			var axis=lerpf(j[4],j[2]+j[7]*d,blend)
			# The south embankment at Leaf fans out with the curve.
			var flared=j[0]==7211. and j[4]<9330.
			var width=lerpf(1.91 if flared else 1.76,1.47,smoothstep(5.6,7.,d))
			var top=rise-lerpf(.234,.326,smoothstep(5.6,7.,d))
			var side=lerpf(3.16 if flared else 2.91,2.15,blend)
			var row=[]
			for p in [Vector2(-side,rise-1.0),Vector2(-width,top),Vector2(width,top),Vector2(side,rise-1.0)]:
				var at=Vector3(axis+p.x,p.y,j[0]+d*j[1])
				if k==2:at=Vector3(6142.09,0,10788.1)+at.rotated(Vector3.UP,ANGLE)
				row.append(at-site.position)
			if last.is_empty():
				# The station and route side slopes need not have identical
				# widths. A recessed core closes tiny wedge-shaped end gaps.
				geom.set_color(Color(.354,.302,.255))
				geom.set_normal(Vector3(0,0,-j[1]).rotated(Vector3.UP,ANGLE if k==2 else 0.))
				for id in [0,1,2,0,2,3]:
					geom.add_vertex(row[id]+Vector3(0,0,.003*j[1]).rotated(Vector3.UP,ANGLE if k==2 else 0.))
			else:
				for i in 3:
					var a=last[i]
					var b=last[i+1]
					var c=row[i+1]
					var e=row[i]
					geom.set_normal((e-a).cross(b-a).normalized()*j[1])
					geom.set_color(Color(.476,.419,.36).lerp(Color(.374,.311,.254),blend))
					for pt in ([a,b,c,a,c,e] if j[1]>0 else [a,c,b,a,e,c]):geom.add_vertex(pt)
			last=row
	var mesh=MeshInstance3D.new()
	mesh.mesh=geom.commit()
	site.add_child(mesh)

# The three existing decks and their parapets carry the same vertical
# transition as their running rails. Keep piers anchored at the foot.
static func seat_bridge(points:PackedVector3Array,colors:PackedColorArray):
	for i in points.size():
		var p=points[i]
		var uv=local(p,2)
		# The bridge used the same green paint for its horizontal deck
		# as for the guard panels. Carry the ballast bed across the deck.
		if i%3==0 and uv.x> -6. and uv.x<23. and uv.y> -46. and uv.y<6.:
			var tri=(points[i+1]-p).cross(points[i+2]-p)
			if absf(tri.y)>.90*tri.length() and colors[i].g>colors[i].r*1.2 and p.y<20.:
				for j in 3:colors[i+j]=Color(.432,.39,.354,colors[i+j].a)
		if uv.y< -LENGTH or uv.y>6. or uv.x< -6. or uv.x>23.:continue
		var row=JOINTS[2][0 if uv.x<6. else (1 if uv.x<14.7 else 2)]
		var d=maxf(-uv.y,0.)
		var t=d/LENGTH
		var dy=((row[5]-row[3])*(1.+2.*t)-row[8]*d)*(1.-t)*(1.-t)
		points[i].y+=dy*smoothstep(17.5,18.7,p.y)

# The GLB's last timber is not always flush with the rail cut. Its centre
# can extend past the cut (Forest south) or stop short (Leaf south).
# Respace only the first few outgoing ties, easing .62 m into .75 m.
static func seat_tie(p:Vector3,k:int):
	var uv=local(p,k)
	for j in JOINTS[k]:
		var d=(uv.y-j[0])*j[1]
		if d< -1. or d>5. or absf(uv.x-j[2])>1.:continue
		var last=0.
		if j[0]==7211.:last=-1.
		elif j[0]==7183.:last=.96
		elif j[0]==7934.:last=.86
		elif k==2:last=-.31
		if d-last<.36:return null
		var n=floorf((d-last-.36)/.75)
		var target=last+.65+.70*n
		var shift=(target-d)*(1.-smoothstep(0.,4.,d))
		return p+Vector3(0,0,shift*j[1]).rotated(Vector3.UP,ANGLE if k==2 else 0.)
	return p

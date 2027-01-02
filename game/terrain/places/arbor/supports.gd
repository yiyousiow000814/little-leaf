extends Node3D
## Section viewer only. Do not mount these supports in the legacy world.
## The top mesh is a local survey slice pending the new tree's final bark.
const DATA = "res://terrain/places/arbor/support.json"
var rows = JSON.parse_string(FileAccess.get_file_as_string(DATA))
var surface: SurfaceTool
var row
var rng := RandomNumberGenerator.new()
var green := Color("8eae46")

func point(v) -> Vector3:
	return Vector3(v[0],v[2],v[1])

func vert(v:Vector3,n:Vector3,c:Color,wind:=0.):
	c.a=wind
	surface.set_color(c)
	surface.set_normal(n)
	surface.add_vertex(v)

func tube(path:Array,width:Array,tone:Color,sides:=12,wind:=0.):
	var old=[]
	var ref=Vector3.FORWARD
	for i in path.size():
		var axis:Vector3=(path[mini(i+1,path.size()-1)]-path[maxi(i-1,0)]).normalized()
		if absf(axis.dot(ref))>.96:ref=Vector3.RIGHT
		ref=(ref-axis*axis.dot(ref)).normalized()
		var tangent=axis.cross(ref)
		var ring=[]
		for j in sides:
			var a=j*TAU/sides
			var n=ref*cos(a)+tangent*sin(a)
			var c=tone*(.92+.05*cos(3.*a)+.03*sin(7.*a))
			ring.append([path[i]+n*width[i],n,c,wind*i/(path.size()-1.)])
		if i>0:
			for j in sides:
				for item in [old[j-1],ring[j-1],ring[j],old[j-1],ring[j],old[j]]:
					vert(item[0],item[1],item[2],item[3])
		old=ring

func log_span(a:Vector3,b:Vector3,r:float):
	var axis=(b-a).normalized()
	tube([a,a+axis*.025,b-axis*.025,b],[r*.91,r,r,r*.91],Color("975d36"),18)
	for end in [a,b]:
		var out=axis if end==b else -axis
		var p=end
		var rad=r*.912
		for j in 7:
			var next=.0001 if j==6 else rad*rng.randf_range(.65,.85)
			var q=p+out*.0008
			var coat=Color("d49e60") if j%2==0 else Color("bc8050")
			var side=(Vector3.FORWARD if absf(out.z)<.96 else Vector3.RIGHT)
			side=(side-out*side.dot(out)).normalized()
			var tangent=out.cross(side)
			for k in 18:
				var e=side*cos(TAU*k/18.)+tangent*sin(TAU*k/18.)
				var f=side*cos(TAU*(k+1)/18.)+tangent*sin(TAU*(k+1)/18.)
				for v in [p+e*rad,q+e*next,q+f*next,p+e*rad,q+f*next,p+f*rad]:
					vert(v,out,coat)
			p=q
			rad=next

func ceiling(p:Vector3) -> float:
	var x=clampf(p.x+18,0.,35.99)
	var z=clampf(p.z+14,0.,35.99)
	var i=int(x)
	var j=int(z)
	var grid=row.skin
	if null in [grid[j][i],grid[j+1][i],grid[j][i+1],grid[j+1][i+1]]:
		return p.y
	return lerpf(lerpf(grid[j][i],grid[j][i+1],x-i),lerpf(grid[j+1][i],grid[j+1][i+1],x-i),z-j)

func support(t):
	var a=point(t[0])
	var b=point(t[1])
	var span=a.distance_to(b)
	var count=int(t[4])
	var branch=clampf(span*.21,3.,5.)
	var color=Color("865033")
	tube([a+Vector3.UP*.15,a.lerp(b,1.-branch/span),a.lerp(b,1.-(branch-.3)/span)],
			[t[2]*.62,t[3]*.54,.001],Color("53321f"))
	for k in count:
		var path=[]
		var sizes=[]
		var yaw=k*TAU/count
		var ratio=rng.randf_range(.92,1.)*(.565 if count==2 else .5)
		var width=rng.randf_range(.55,1.4)
		var steps=ceili(span/.26)
		for i in steps+1:
			var f=i/float(steps)
			var top=smoothstep(span-branch,span,span*f)
			var radius=lerpf(t[2],t[3],f)
			var angle=yaw+TAU*minf(span*f,span-branch)/t[5]
			var side=Vector3(cos(angle),0,sin(angle))
			var p=a.lerp(b,f)+side*lerpf(radius*(1.-ratio),width,top)
			p.y+=(ceiling(b+side*width)-b.y+.36)*top
			path.append(p)
			sizes.append(radius*ratio*(1.+.75*pow(top,8.)))
		tube(path,sizes,color.lightened(.055*k),14)
		if k%2==0:
			var fine=[]
			var width2=[]
			for i in path.size():
				var f=i/float(path.size()-1)
				var angle=yaw+TAU*minf(span*f,span-branch)/t[5]+.45
				fine.append(path[i]+Vector3(cos(angle),0,sin(angle))*sizes[i]*.82)
				width2.append(sizes[i]*(.12+.125*sin(f*PI)))
			tube(fine,width2,Color("b37d48"),6)
	# The two tails rejoin the standing root after embracing the round timber.
	var beam=row.beams[int(t[6])]
	var along=(point(beam[1])-point(beam[0])).normalized()
	var tangent=along.cross(Vector3.UP)
	for signum in [-1,1]:
		var path=[]
		var sizes=[]
		for i in 21:
			var angle=PI*i/20.
			var r=beam[2]+t[2]*.22
			path.append(a+signum*(tangent*r*sin(angle)+along*t[2]*.42)-Vector3.UP*r*cos(angle))
			sizes.append(t[2]*.48)
		path.append(a+Vector3.UP*(beam[2]+.34))
		sizes.append(t[2]*.24)
		tube(path,sizes,Color("955f38"),10)

func vine(t):
	var start=point(t[0])
	start.y=ceiling(start)+.16
	var path=[]
	var radii=[]
	var n=ceili(t[1]/.19)
	for i in n+1:
		var f=i/float(n)
		var p=start+Vector3(.15*sin(i*.49),-t[1]*f,.08*sin(i*.72))
		path.append(p)
		radii.append(t[2]*(1.-.92*f))
		if not t[3] or i<2:continue
		var yaw=(i%2)*PI+.53*sin(i)
		var side=Vector3(cos(yaw),0,sin(yaw))
		var front=side.cross(Vector3.DOWN)
		var s=rng.randf_range(.14,.23)
		var mid=p+(side*.45-Vector3.UP*.39+front*.16)*s
		var edge=[p,p+(side*.04+Vector3.UP*.25)*s,p+(side*.48+Vector3.UP*.23)*s,p+side*s,p+(side*.85-Vector3.UP*1.17)*s,p+(side*.02-Vector3.UP*.73)*s,p-(side*.17+Vector3.UP*.2)*s]
		for j in edge.size():
			for v in [edge[j-1],mid,edge[j]]:
				vert(v,front,green.lightened(.06 if j<4 else .21),f)
	tube(path,radii,Color("617f39"),7,1.)

func build(uid:int,show_branch:=true,show_floor_joists:=false):
	row=rows[str(uid)]
	rng.seed=uid
	var base=point(row.origin)
	var x=row.basis[0]
	var z=row.basis[1]
	transform=Transform3D(Basis(Vector3(x[0],0,x[1]),Vector3.UP,Vector3(z[0],0,z[1])),base)
	surface=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for t in row.beams:log_span(point(t[0]),point(t[1]),t[2])
	if show_floor_joists:
		for t in row.joists:log_span(point(t[0]),point(t[1]),row.radius)
	for t in row.roots:support(t)
	for t in row.vines:vine(t)
	if show_branch:
		for i in range(-18,18):
			for j in range(-14,22):
				var pts=[]
				for p in [Vector3(i,0,j),Vector3(i+1,0,j),Vector3(i+1,0,j+1),Vector3(i,0,j+1)]:
					var y=ceiling(p)
					if y>0:pts.append(Vector3(p.x,y,p.z))
				if pts.size()!=4:continue
				for k in [0,1,2,0,2,3]:
					vert(pts[k],Vector3.DOWN,Color("5b4028"))
	var node=MeshInstance3D.new()
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://terrain/places/arbor/roots.gdshader")
	surface.index()
	node.mesh=surface.commit()
	surface=null
	node.material_override=mat
	add_child(node)

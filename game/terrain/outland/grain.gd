extends RefCounted
## The store, the tool and the seed share a local height field. All three
## profiles fit the original bin; the grain does not add physics shapes.
const ACROSS=Vector3(.70710678,0,-.70710678)
var count:=0
var tool:=SurfaceTool.new()
var style:int
var phase:float
var rng:=RandomNumberGenerator.new()
var material:=ShaderMaterial.new()
var heel:Vector3
var toe:Vector3
var lift:Vector3
var across:Vector3
var along:Vector3

# Each bay is cut to the round room. Inset the grain just into the
# plank faces so its top surface has no open seams at the clipped ends.
func edge(x:float)->float:
	return minf(1.204-.318*x,1.88-1.277*x)

func height(x:float,z:float)->float:
	var left=x<0.
	var u=absf(x)
	var d=z/edge(u)
	var center=.58+.11*sin(phase*2.+d)
	var onset=exp(-3.2*pow(z+.21+.135*cos(phase),2)-5.2*pow(u-center,2))
	var back=exp(-4.3*pow(z+.55,2)-11.*pow(u-.36,2))
	var wave=.012*sin(12.*x+phase)*cos(11.*z)+.007*cos(18.*z-7.*x)+.003*sin(42.*z+12.*x)
	var h=(.814 if left else .495)+.038*cos(phase+2.*x)-.076*d
	h+=onset*(.39 if left else .28)+.082*back+wave
	var furrow=u-(.51+.11*z if left else .55+.18*z)
	var channel=exp(-8.*pow(z-.44,2))
	h-=channel*(.103*exp(-furrow*furrow*24.)-.035*exp(-pow(absf(furrow)-.22,2)*140.))
	return minf(h,1.288)

func vertex(p:Vector3,kind:float,tint:float=1.):
	# Round off the far corners of the cleats within the original 1.30 m radius.
	var radius=Vector2(p.x,p.z).length()
	if radius>1.259:
		var fit=(1.259+.039*(1.-exp((1.259-radius)/.039)))/radius
		p.x*=fit
		p.z*=fit
	tool.set_uv(Vector2(kind,tint))
	tool.add_vertex(p)
	count+=1

func join_rings(start:int,n:int,loop:=true):
	for i in (n if loop else n-1):
		var a=start+i
		var b=start+(i+1)%n
		for j in [a,a+n,b,b,a+n,b+n]:tool.add_index(j)

func spindle(from:Vector3,to:Vector3,profile:Array,kind:int,tint=1.):
	var base=count
	var axis=to-from
	var side=axis.normalized().cross(Vector3.RIGHT if absf(axis.normalized().x)<.9 else Vector3.UP).normalized()
	var cross=side.cross(axis.normalized())
	for v in profile:
		for i in 16:
			var theta=i*TAU/16.
			vertex(from+axis*v[0]+(side*sin(theta)+cross*cos(theta))*v[1],kind,tint)
	for i in profile.size()-1:join_rings(base+i*16,16)

func shovel():
	# Dished scoop, a rounded cutting lip, raised ears and a through tang.
	heel=Vector3(.58,0,.196)
	heel.y=height(heel.x,heel.z)+.024
	toe=heel+along*.388
	toe.y=height(toe.x,toe.z)-.011
	lift=across.cross(toe-heel).normalized()
	if lift.y<0:lift=-lift
	var start=count
	var n=32
	for j in 14:
		var t=j/13.
		for i in n:
			var w=TAU*i/n
			var u=sin(w)
			var bulge=pow(absf(u),3)*(.084-.064*t)
			var p=heel.lerp(toe,t)+across*u*(.116+.063*smoothstep(0.,.73,t))
			p+=lift*(bulge+.018*cos(w)*sqrt(maxf(.03,1.-t*t)))
			p+=along*(.042*(1.-u*u)*t*t)
			vertex(p,3,.92+.12*t)
	for j in 13:join_rings(start+j*n,n)
	for j in [0,13]:
		for i in n:
			for idx in [start+j*n+i,start+j*n+(i+1)%n,count]:tool.add_index(idx)
			vertex(heel if j==0 else toe+along*.026,3)
	var shoulder=heel+lift*.048
	var grip=Vector3(.273,1.316,-.327)
	# Keep the full shaft exposed. Lean it along the shoulder rather than
	# tunnelling through a higher pile and reappearing at the crest.
	for j in 18:
		var clear=true
		for sample in range(2,33):
			var pos=shoulder.lerp(grip,sample/32.)
			if pos.y-height(pos.x,pos.z)<.029:
				clear=false
				break
		if clear:break
		grip+=across*.03+along*.018
	spindle(shoulder,grip,[[0.,.03],[.06,.039],[.21,.024],[.78,.021],[.94,.029],[.98,.026],[1.,.005]],3,1.12)
	spindle(heel-lift*.014,shoulder+lift*.019,[[0,.042],[.76,.055],[1.,.022],[1.,0.]],3,.82)
	for t in [.135,.167,.79,.825]:
		spindle(shoulder,grip,[[t,.026],[t+.005,.034],[t+.026,.034],[t+.03,.024]],4)
	for i in 2:
		var p=heel.lerp(toe,.12+.10*i)
		spindle(p,p+lift*.024,[[0.,.008],[.82,.008],[1.,.003]],4)

# Longitudinal grain, worn arrises, shallow end-grain bevels. A local
# orthonormal frame keeps the timber square at the oblique cheek joints.
func beam(a:Vector3,b:Vector3,w:float,h:float,tone:float,metal:=false):
	var axis=(b-a).normalized()
	var upright=absf(axis.y)>.9
	var up=Vector3.BACK if upright else Vector3.UP
	var side=axis.cross(up).normalized()
	var r=minf(.011,minf(w,h)*.19) if not metal else .002
	var base=count
	var kind=1. if metal else (7. if upright else 6.)
	for j in 4:
		var k=r*.65 if j==0 or j==3 else 0.
		var cx=w*.5-k
		var cy=h*.5-k
		var c=a if j<2 else b
		if j==1:c+=axis*r
		if j==2:c-=axis*r
		for p in [Vector2(-cx+r,cy),Vector2(cx-r,cy),Vector2(cx,cy-r),Vector2(cx,-cy+r),
				Vector2(cx-r,-cy),Vector2(-cx+r,-cy),Vector2(-cx,-cy+r),Vector2(-cx,cy-r)]:
			vertex(c+side*p.x+up*p.y,kind,tone*(.91 if k>0 else 1.))
	for j in 3:join_rings(base+8*j,8)
	for j in range(1,7):
		for idx in [base,base+j,base+j+1,base+24,base+25+j,base+24+j]:
			tool.add_index(idx)

func bolt(p:Vector3,dir:Vector3):
	spindle(p,p+dir*.024,[[0.,.023],[.45,.023],[.51,.016],[.89,.015],[1.,.006],[1.,0.]],4,.73)

func sidewall(points:Array,levels:Array):
	for j in levels.size():
		var a=points[j]
		var b=points[j+1]
		var dir=(b-a).normalized()
		var face=dir.cross(Vector3.UP).normalized()
		if face.dot(a+b)<0:face=-face
		beam(a+Vector3.UP*.108,b+Vector3.UP*.108,.097,.152,.59)
		for i in levels[j]:
			var y=.234+i*.133
			var near=a+dir*.028+Vector3.UP*y
			var far=b-dir*.028+Vector3.UP*y
			beam(near,far,.064,.134,rng.randf_range(.78,1.15))
			if j==0 and i==levels[j]-1:
				# Pulls fixed to the removable top board in each front slot.
				for f in [.21,.79]:
					var p=near.lerp(far,f)+face*.034
					for sign in [-1.,1.]:
						var end=p+dir*.051*sign
						spindle(end,end+face*.042,[[0.,.016],[.45,.012],[1.,.009]],1)
					spindle(p+face*.041-dir*.057,p+face*.041+dir*.057,[[0,.007],[.1,.011],[.9,.011],[1.,.007]],4,.76)
		var top=.167+levels[j]*.133
		if j>0:beam(a+Vector3.UP*(top+.014),b+Vector3.UP*(top+.014),.086,.035,1.21)
		for offset in [.069,a.distance_to(b)-.069]:
			var p=a+dir*offset+face*.033
			beam(p+Vector3.UP*.106,p+Vector3.UP*(top-.015),.056,.012,.89,true)
			for y in [.166,top-.068]:bolt(p+Vector3.UP*y,face)

func bin():
	for s in [-1.,1.]:
		var points=[Vector3(0,0,1.22),Vector3(.72*s,0,.991),Vector3(1.19*s,0,.391),
			Vector3(1.19*s,0,-.391),Vector3(.72*s,0,-.991),Vector3(0,0,-1.22)]
		var levels=[5,6,7,7,8] if s<0 else [3,4,6,7,8]
		sidewall(points,levels)
		for j in range(0 if s<0 else 1,6 if s<0 else 5):
			var p=points[j]
			var top=1.346 if j==5 else (1.265 if j==0 else .267+levels[j]*.133)
			beam(p-Vector3.UP*.004,p+Vector3.UP*top,.114,.116,.69)
			for y in [.088,top-.102]:
				beam(p+Vector3.UP*(y-.021),p+Vector3.UP*(y+.021),.122,.124,.9,true)
				bolt(p+Vector3.UP*y+Vector3.BACK*.055*signf(p.z),Vector3.BACK*signf(p.z))
		var base=count
		for i in 43:
			var x=s*lerpf(.021,1.166,i/42.)
			for j in 74:
				var z=edge(absf(x))*lerpf(-s,s,j/73.)
				vertex(Vector3(x,height(x,z),z),2,phase)
		for i in 42:join_rings(base+i*74,74,false)
	for i in 8:
		var p=Vector3.UP*(.232+i*.133)
		beam(p+Vector3.FORWARD*1.206,p+Vector3.BACK*1.206,.063,.133,.93+.09*sin(i*3.))
	beam(Vector3(0,1.248,-1.21),Vector3(0,1.248,1.21),.078,.041,1.21)
	shovel()

func kernels(mesh:ArrayMesh):
	# Actual split husks carry highlights across the pile silhouette.
	# A single indexed surface, shared per design, no individual grain nodes.
	var verts=PackedVector3Array()
	var norms=PackedVector3Array()
	var tex=PackedVector2Array()
	var idx=PackedInt32Array()
	var hull=[Vector3(-1,0,0),Vector3(1,0,0)]
	for i in 8:
		var a=i*TAU/8.
		hull.append(Vector3(.07,cos(a)*(.54 if i==0 else 1.),sin(a)))
	var pattern=PackedInt32Array()
	for i in 8:
		var j=(i+1)%8
		pattern.append_array([0,i+2,j+2,1,j+2,i+2])
	var bins={}
	for i in 6400:
		var x=rng.randf_range(-1.138,1.138)
		var z=rng.randf_range(-1.175,1.175)
		if i>5300 and i<6171:
			x=rng.randfn(.62,.21)
			z=rng.randfn(.39,.21)
		if i<=6170 and (absf(x)<.048 or absf(x)>1.138 or absf(z)>edge(absf(x))-.043):continue
		var cell=Vector2i(floori(x*100),floori(z*100))
		if bins.has(cell):continue
		bins[cell]=true
		var y=height(x,z)
		var up=Vector3(height(x-.008,z)-height(x+.008,z),.016,height(x,z-.008)-height(x,z+.008)).normalized()
		if i>6170:
			# The last scoop has left a shallow tongue of grain inside the bowl.
			var t=clampf(rng.randfn(.66,.129),.32,.88)
			var w=clampf(rng.randfn(.02,.24),-.74,.74)
			var along_lip=heel.lerp(toe,t)+across*w*(.116+.063*smoothstep(0.,.73,t))
			along_lip+=along*.042*(1.-w*w)*t*t
			along_lip+=lift*(.018*sqrt((1.-w*w)*(1.-t*t))+pow(absf(w),3)*(.084-.064*t)+rng.randf_range(.0,.006))
			x=along_lip.x
			z=along_lip.z
			y=along_lip.y
			up=lift
		var dir=ACROSS.rotated(Vector3.UP,rng.randf_range(-PI,PI))
		var side=dir.cross(up).normalized()
		var basis=Basis(up.cross(side),up,side)
		var tone=rng.randf_range(.81,1.17)
		var size=rng.randf_range(.73,1.17)
		var origin=Vector3(x,y,z)+up*.0013
		var base=verts.size()
		for j in pattern:idx.append(base+j)
		for v in hull:
			verts.append(origin+basis*(v*Vector3(.011,.004,.0046)*size))
			norms.append(basis*v.normalized())
			tex.append(Vector2(5.,tone*(.82 if v.y==.54 else 1.)))
	var array=[]
	array.resize(Mesh.ARRAY_MAX)
	array[Mesh.ARRAY_VERTEX]=verts
	array[Mesh.ARRAY_NORMAL]=norms
	array[Mesh.ARRAY_TEX_UV]=tex
	array[Mesh.ARRAY_INDEX]=idx
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,array)
	mesh.surface_set_material(mesh.get_surface_count()-1,material)

func build(mesh:ArrayMesh,key:String):
	style=maxi(0,["A","B","C"].find(key.substr(4,1)))
	phase=[.48,1.97,3.6][style]
	rng.seed=3029+style
	along=Vector3.BACK.rotated(Vector3.UP,[.15,.22,.085][style])
	across=Vector3.RIGHT.rotated(Vector3.UP,[.15,.22,.085][style])
	material.shader=preload("res://terrain/outland/grain.gdshader")
	material.set_shader_parameter("wheat",[Vector3(.7157,.4233,.0976),Vector3(.6867,.3916,.0802),Vector3(.768,.497,.15)][style])
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(material)
	bin()
	tool.generate_normals()
	tool.commit(mesh)
	kernels(mesh)

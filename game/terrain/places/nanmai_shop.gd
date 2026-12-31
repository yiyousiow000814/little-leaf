extends RefCounted
## Nanmai 11367. Positive X is the shop gable, positive Z is the rear yard.
## All dimensions in metres, referenced to the existing door and floor.
const HOME="wheat/nanmai/homes.bin"
const YARD="wheat/nanmai/village.bin"
const FRAME=Basis(Vector3(.9079,0,-.4192),Vector3.UP,Vector3(.4192,0,.9079))
const ORIGIN=Vector3(5713.3,93.5,8866.7)
const X=Vector3.RIGHT
const Y=Vector3.UP
const Z=Vector3.BACK
const STONE="c3b59c"
const TRIM="e6dcc6"
const PITCH=[Vector2(-4.8,2.62),Vector2(-2.82,5.82),Vector2(0,7.01),Vector2(2.82,5.82),Vector2(4.8,2.62)]
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var c:=PackedColorArray()
var uv:=PackedVector2Array()
var dice:=RandomNumberGenerator.new()
var batch:=Transform3D.IDENTITY

static func cut(key,geo):
	# Original survey ranges. Run after lamp and car processing, which
	# only touch later records in Props. Preserve the adjoining garden.
	var spans={4838761:[4672,4744],5530383:[71215,72095],14813121:[13917,14868],4714670:[2898,2940]}
	if not spans.has(key):return
	var expected={4838761:7206,5530383:360249+45936/36,4714670:6285}
	if expected.has(key) and geo[0].size()!=36*expected[key] and not (key==5530383 and geo[0].size()==360249*36):
		push_error("Recheck 11367 yard spans %s (%s triangles)"%[key,geo[0].size()/36])
		return
	var span=spans[key]
	if key==14813121:
		var first=span[0]*36
		var rel=FRAME.transposed()*(Vector3(geo[0].decode_float(first),geo[0].decode_float(first+4),geo[0].decode_float(first+8)) - ORIGIN)
		if absf(rel.x-6.)>2. or absf(rel.z) > 4.2:
			push_error("Recheck 11367 frontage packet")
			return
	for j in 3:
		var stride=48 if j==2 else 36
		if key==5530383:
			var keep=geo[j].slice(0,73365*stride)
			keep.append_array(geo[j].slice(73653*stride))
			geo[j]=keep
		var data=geo[j].slice(0,span[0]*stride)
		data.append_array(geo[j].slice(span[1]*stride))
		geo[j]=data

static func height(x:float,z:float)->float:
	return -.039-maxf(x-5.,0.)*(.005+.003*maxf(z,0.))-.015*maxf(0.,z-4.)-.327*smoothstep(5.6,10.4,z)

static func grade(world,origin:Vector2i,im:Image):
	# Replace the old hump, blending out under the existing walk.
	if not Rect2i(origin,Vector2i(769,769)).has_point(Vector2i(5713,8866)):return
	for wx in range(5708,5737):
		for wz in range(8849,8883):
			var p=FRAME.transposed()*(Vector3(wx,93.5,wz)-ORIGIN)
			var weight=smoothstep(1.8,3.72,p.x)*(1.-smoothstep(8.9,10.8,p.z))*smoothstep(-13.,-8.,p.z)*(1.-smoothstep(15.8,17.1,p.x+.44*p.z))
			if weight<=0.:continue
			var at=Vector2i(wx,wz)-origin
			var u=(wx-3.)/6.
			var w=(wz-3.)/6.
			var i=floori(u)
			var j=floori(w)
			var dem=world.dem
			var base=lerpf(lerpf(dem.get_pixel(i,j).r,dem.get_pixel(i+1,j).r,u-i),lerpf(dem.get_pixel(i,j+1).r,dem.get_pixel(i+1,j+1).r,u-i),w-j)
			var h=height(p.x,p.z)-.037*smoothstep(13.,15.,p.x+.44*p.z)
			im.set_pixelv(at,Color(lerpf(im.get_pixelv(at).r,93.5+h-base,weight),0,0))

func vertex(pt,normal,cl):
	v.append(FRAME*(batch*pt))
	n.append(FRAME*batch.basis*normal)
	c.append(cl)
	uv.append(Vector2(pt.x+pt.z,pt.y))

func face(a,b,d,e,cl,normal=null):
	var norm=(b-a).cross(d-a).normalized() if normal==null else normal
	for p in [a,d,b,a,e,d]:vertex(p,norm,cl)

func plane(o,u,w,col):
	face(o-u*.5-w*.5,o+u*.5-w*.5,o+u*.5+w*.5,o-u*.5+w*.5,col)

func box(o,s,cl,rot=Basis.IDENTITY):
	var a=rot.x*s.x
	var b=rot.y*s.y
	var d=rot.z*s.z
	for side in [-1.,1.]:
		plane(o+side*a*.5,b,d*side,cl)
		plane(o+side*b*.5,d,a*side,cl)
		plane(o+side*d*.5,a,b*side,cl)

func beam(a,b,w,h,col):
	var u=(b-a).normalized()
	var z=u.cross(Y if absf(u.y)<.98 else Z).normalized()
	box((a+b)*.5,Vector3(a.distance_to(b),h,w),col,Basis(u,z.cross(u),z))

func pigment(hex:String,kind=0,variation=.0):
	var cl=Color(hex)*dice.randf_range(1.-variation,1.+variation)
	cl.a=float(kind)/10.
	return cl

func piece(x,y,z,w,h,d,col):
	box(Vector3(x,y,z),Vector3(w,h,d),col)

func window(x,y,w,h):
	var trim=pigment(TRIM)
	var shadow=pigment("857765")
	for s in [-1.,1.]:
		piece(x+s*(w*.5+.045),y,0,.09,h+.18,.145,trim)
		piece(x,y+s*(h*.5+.045),0,w,.09,.14,trim)
		piece(x+s*(w*.5-.019),y,-.088,.038,h,.136,shadow)
		piece(x,y+s*(h*.5-.02),-.088,w-.08,.04,.132,shadow)
	piece(x,y-h*.5-.08,.049,w+.24,.09,.274,pigment("c6bba2"))
	piece(x,y,-.05,.039,h,.049,trim)
	piece(x,y+.132,-.05,w,.04,.05,trim)
	plane(Vector3(x,y,-.107),X*w,Y*h,pigment("797791",3))

func elevation(half,gable,holes):
	# Reveal depth and brick bond are continuous around all cut-outs.
	var start=-half
	for hole in holes+[[half,0.,0.,0.]]:
		var x=hole[0]
		var lo=x-hole[1]*.5
		var hi=x+hole[1]*.5
		if lo>start:wall(start,lo,-.36,2.62)
		if hi>lo:
			wall(lo,hi,-.36,hole[2])
			wall(lo,hi,hole[2]+hole[3],2.62)
			if hole[1]<1.:window(x,hole[2]+hole[3]*.5,hole[1],hole[3])
			elif hole[1]==1.:
				for s in [-1.,1.]:piece(x+s*.54,1.075,-.034,.08,2.15,.24,pigment("90795d"))
				piece(x,2.21,-.034,1.16,.12,.24,pigment("90795d"))
		start=hi
	if not gable:return
	piece(0,2.631,.024,9.15,.124,.132,pigment("917752"))
	for i in range(-23,23):
		var l=maxf(-4.55,i*.2)
		var r=minf(4.55,i*.2+.2)
		var cl=pigment("b5a488",1,.039)
		var a=top(l)
		var b=top(r)
		var sill=4.35 if l>=-.4 and r<=.4 else 2.686
		face(Vector3(l,sill,0),Vector3(r,sill,0),Vector3(r,b,0),Vector3(l,a,0),cl)
		if sill>3.:piece((l+r)*.5,3.018,-.04,r-l,.664,.08,cl)
		if l!=-.4:piece(l,(sill+a)*.5,.013,.023,a-sill,.034,pigment("c1ac8a"))
	window(0,3.85,.75,1.)

func wall(lo,hi,bottom,ceiling):
	if bottom<.34:
		var h=minf(.34,ceiling)-bottom
		piece((lo+hi)*.5,bottom+h*.5,-.077,hi-lo,h,.208,pigment("b6a995",4))
		bottom=.34
	if ceiling>bottom:
		piece((lo+hi)*.5,(bottom+ceiling)*.5,-.093,hi-lo,ceiling-bottom,.186,pigment("dfd0a9",2))

func top(z):
	return 7.01-absf(z)*(1.19/2.82) if absf(z)<=2.82 else 5.82-(absf(z)-2.82)*(3.2/1.98)

func barn():
	for s in [-1.,1.]:
		batch=Transform3D(Basis(Y,s*PI*.5),X*5.1*s)
		elevation(4.55,true,[[-.4,2.6,.86,1.42],[3.03,.95,.95,1.15]] if s>0 else [[-3.03,.95,.95,1.15],[3.03,.95,.95,1.15]])
		batch=Transform3D(Basis(Y,0. if s>0 else PI),Z*4.55*s)
		elevation(5.1,false,[[-3.4,.95,.95,1.15],[0.,.6,1.35,.75],[3.4,.95,.95,1.15]] if s>0 else [[-3.15,.95,.95,1.15],[0.,.95,.95,1.15],[3.09,1.,0.,2.15]])
	batch=Transform3D.IDENTITY
	for sx in [-1.,1.]:
		for sz in [-1.,1.]:
			for i in 9:
				var w=.54 if i%2==0 else .31
				var block=pigment("d5bd91",0,.068)
				var y=.34+(i+.5)*.255
				piece(sx*(5.158-w*.5),y,sz*(4.607-(.84-w)*.5),w,.247,.84-w,block)
				piece(sx*(5.152-w*.5),y+.126,sz*(4.601-(.84-w)*.5),w-.02,.007,.82-w,pigment("a49074"))
	for side in [-1.,1.]:piece(0,2.814,4.47*side,10.2,.388,.16,pigment("a68e71"))
	for i in 4:
		var a=Vector3(0,PITCH[i].y,PITCH[i].x)
		var b=Vector3(0,PITCH[i+1].y,PITCH[i+1].x)
		var normal=(b-a).cross(X).normalized()
		var rot=Basis(X,normal,(b-a).normalized())
		box((a+b)*.5+Y*.07,Vector3(10.9,.14*normal.y,a.distance_to(b)),pigment("9aa1a0",1),rot)
		for side in [-1.,1.]:
			box((a+b)*.5+X*5.46*side+Y*.053,Vector3(.12,.216,a.distance_to(b)+.06),pigment("c6b394"),rot)
		for j in range(-12,13):
			var p=X*(j*.42)+Y*.14
			box((a+b)*.5+p+normal*.026,Vector3(.036,.055,a.distance_to(b)+.052),pigment("889294",0,.042),rot)
			if j in [-8,2,11]:
				box((a+b)*.5+p+normal*.056,Vector3(.029,.008,.12+.16*absf(sin(5*j+2*i))),pigment("ab8667"),rot)
	for s in [-1.,1.]:
		piece(0,2.65,s*4.81,11.,.119,.143,pigment("8d8b7c"))
	piece(0,7.155,0,10.95,.072,.185,pigment("9c9c93"))

func turn(o,profile,cl,steps=14):
	for i in steps:
		var a=Vector3(cos(i*TAU/steps),0,sin(i*TAU/steps))
		var b=Vector3(cos((i+1)*TAU/steps),0,sin((i+1)*TAU/steps))
		for k in range(1,profile.size()):
			var q=profile[k-1]
			var r=profile[k]
			var u=o+Y*q[1]
			var w=o+Y*r[1]
			face(u+a*q[0],w+a*r[0],w+b*r[0],u+b*q[0],cl)

func stall():
	var wood=pigment("906441")
	var dark=pigment("594332")
	piece(4.28,1.56,.4,.08,1.59,2.72,dark)
	for side in [-1.,1.]:
		piece(4.728,1.559,.4+side*1.328,.91,1.46,.076,wood)
		piece(4.73,1.57+side*.737,.4,.93,.055,2.74,wood)
	piece(5.16,.836,.4,.481,.08,2.86,pigment("aa805b"))
	for i in 4:
		var y=.9+.305*i
		piece(4.752,y,.4,.659,.048,2.58,pigment("ce995a"))
		for j in 11:
			var o=Vector3(4.942+.013*sin(i*4.1+j*3.5),y+.024,.4+(j-5)*.226+.009*sin(i+4*j))
			var glass=pigment(["785033","88553c","795433","59413a","705041"][(j*3+i*4)%5],0,.08)
			var neck=dice.randf_range(.117,.159)
			turn(o,[[.07,0],[.092,.038],[.084,neck],[.057,neck+.033],[.057,neck+.052]],glass)
			turn(o+Y*(neck+.051),[[.061,0],[.062,.018],[0,.02]],pigment("caa069"))
	for z in [-.31,1.11]:
		piece(5.027,2.175,z,.012,.211,.012,dark)
		turn(Vector3(5.027,2.061,z),[[.13,0],[.128,.021],[.04,.105],[.016,.105]],pigment("bd8d53"))
		turn(Vector3(5.027,2.061,z),[[0,-.078],[.049,-.054],[.064,.01],[0,.011]],pigment("ffd388",5))
		if z<0.:piece(4.806,1.565,.4,.012,1.373,2.56,pigment("b89553",5))
	for i in 11:
		var z=-1.35+(i+.5)*3.5/11.
		var cl=pigment("eee4cf" if i%2==0 else "c99a5a")
		var span=Vector3(1.45,-.526,0)
		box(Vector3(5.825,2.55,z),Vector3(span.length()+.009,.028,3.5/11.),cl,Basis(Z,-.3478))
		for k in 10:
			var a=k*PI/10.
			var b=(k+1)*PI/10.
			var centre=Vector3(6.55,2.29,z)
			var r=Z*(1.75/11.)
			face(centre+r*cos(a),centre+r*cos(b),centre+r*cos(b)-Y*(.086+.103*sin(b)),centre+r*cos(a)-Y*(.086+.103*sin(a)),cl)
	for z in [-1.32,2.12]:
		piece(5.119,1.79,z,.049,.141,.077,dark)
		beam(Vector3(5.077,1.79,z),Vector3(6.523,2.263,z),.023,.023,dark)
	piece(6.52,2.265,.4,.042,.035,3.5,dark)
	# Three vegetable trays on a hinged display.
	for x in [5.36,5.97]:
		var y=.437-(x-5.665)*.331
		for z in [-.38,1.43]:piece(x,(y-.06)*.5,z,.067,y+.036,.07,wood)
	batch=Transform3D(Basis(Z,-.32),Vector3(5.665,.437,.525))
	for i in 3:
		var z=(i-1)*.645
		piece(0,0,z,.817,.075,.635,wood)
		for s in [-1.,1.]:
			piece(.4*s,.073,z,.031,.117,.635,pigment("be935d"))
			piece(0,.073,z+.304*s,.79,.118,.025,pigment("b7824c"))
		for j in 30:
			var o=Vector3((j%6-2.5)*.12,.05,(floori(j/6.)-2.)*.106+z)+Vector3(dice.randf_range(-.012,.012),dice.randf_range(-.014,.016),dice.randf_range(-.009,.009))
			var col=pigment(["c64b28","ec8732","ceb16c"][i],0,.145)
			var tip=.095+.011*cos(j*3.3)
			if i==1:
				turn(o,[[.023,0],[.051,.062],[.043,tip],[0,tip+.008]],col,11)
			else:
				turn(o,[[.027,0],[.062,.039],[.055,tip*.81],[.029,tip],[0,tip-.009]],col,12)
			if i==0 or (i==1 and j%4==0):
				var leaf=Vector3(.019*cos(j),.008,.021*sin(j))
				plane(o+Y*tip+leaf*.45,leaf*1.8,leaf.cross(Y)*.6,pigment("718345"))
	batch=Transform3D.IDENTITY
	for i in 3:
		var o=Vector3(5.61+.224*(i%2),-.053,-1.112-i*.535)
		var cloth=pigment("bfa484",1,.06)
		turn(o,[[.174,0],[.208,.036],[.235,.102],[.256,.204],[.259,.277],[.249,.337],[.219,.411],[.214,.437],[.245,.463],[.251,.483],[.239,.501],[.219,.509],[.2,.499]],cloth,44)
		turn(o,[[.244,.468],[.253,.481],[.251,.489],[.24,.502]],pigment("d3b993"),44)
		turn(o,[[.22,.431],[.224,.438],[.221,.446]],pigment("90754b"),36)
		turn(o,[[.217,.487],[.162,.549],[.09,.612],[0,.642]],pigment("e4ba63",6),36)
		for k in 120:
			var r=.21*sqrt(dice.randf())
			var t=dice.randf()*TAU
			var seed=o+Vector3(r*cos(t),.653-.738*r,r*sin(t))
			plane(seed,Vector3(.019*cos(2.*t),.006,.019*sin(2.*t)),Vector3(-.011*sin(2.*t),.003,.011*cos(2.*t)),pigment("f9d788",0,.18))

func boundary(x,start,end,width):
	# Mortar core behind the joints. Keep the cap level between steps.
	var sections=ceili((end-start)/.823)
	for i in 4:
		var z=start
		var pitch=(end-start)/sections
		while z<end-.001:
			var stop=minf(end,z+(.5*pitch if z==start and i==1 else pitch))
			var drop=0. if x>4. else (.13 if z>=7.04 else 0.)
			var h=.268 if i!=3 else .092
			var w=width if i!=3 else width+.094
			var y=(.083+.282*i if i!=3 else .852)-drop
			var dist=stop-z
			if i==0:
				piece(x,.242-drop,(z+stop)*.5,width-.046,1.11,dist,pigment("827769"))
			var tile=pigment("d8c6a0" if i==3 else STONE,9,.069)
			piece(x,y,(z+stop)*.5,w,h,dist-.012,tile)
			# Fine lit arris below the cap.
			for s in [-1.,1.]:
				piece(x+s*w*.5,y+h*.5-.011,(z+stop)*.5,.009,.015,dist-.019,pigment("ddd0b3",9))
			z=stop

func garden():
	boundary(3.55,4.63,9.46,.35)
	boundary(5.903,-12.88,-2.50,.39)
	boundary(5.903,2.52,4.44,.39)
	# Each runner ends at the actual oblique edge of the sidewalk.
	for lane in 5:
		var z=-.6+.4*lane
		var x=5.12
		var stop=15.143-.43*z
		while x<stop:
			var end=x+(.39 if x==5.12 and lane%2==1 else dice.randf_range(.61,.939))
			if end>stop-.52:end=stop
			var cl=pigment(["d6c09a","ccb493","dac7a7","beaa8a"][dice.randi_range(0,3)],0,.047)
			var corners=[]
			for pair in [[x,z],[x,z+.4],[end,z+.4],[end,z]]:
				var px=pair[0]
				if px==stop:px=15.143-.43*pair[1]
				px+=.0065 if pair[0]==x else -.0065
				var pz=pair[1]+(.006 if pair[1]==z else -.006)
				corners.append(Vector3(px,-.005-.008*(px-5.)-.011*pz,pz))
			face(corners[0],corners[1],corners[2],corners[3],cl)
			for k in 4:
				var a=corners[k]
				var b=corners[(k+1)%4]
				face(a,a-Y*.129,b-Y*.129,b,pigment("aa9272"))
			x=end
	for i in 3:
		batch=Transform3D(Basis(Y,.08*i),Vector3(6.49+.655*(i%2)+.292*(i/2),.132+.498*(i/2),6.152-.534*(i%2)-.23*(i/2)))
		var straw=pigment("b99553",6)
		for j in 24:
			var ends=[]
			for a in [TAU*j/24.,TAU*(j+1)/24.]:
				ends.append(Vector3(.288*signf(cos(a))*pow(absf(cos(a)),.56),.245*signf(sin(a))*pow(absf(sin(a)),.56),0))
			var along=Z*.616
			face(ends[0]-along,ends[1]-along,ends[1]+along,ends[0]+along,straw)
			for side in [-1.,1.]:
				for point in [Vector3.ZERO,ends[0],ends[1]]:vertex(along*side+point,Z*side,straw)

		for z in [-.355,.355]:
			for x in [-.312,.312]:piece(x,0,z,.018,.503,.035,pigment("81633e"))
			piece(0,.254,z,.629,.019,.031,pigment("916d43"))
		for k in 508:
			var a=Vector3(dice.randf_range(-.308,.308),dice.randf_range(-.213,.212),dice.randf_range(-.65,.65))
			match k%4:
				0:a.y=.227+dice.randf()*.025
				1:a.x=.294+dice.randf()*.02
				2:a.z=.616+dice.randf()*.029
				3:a.x=-.299
			var axis=Vector3(dice.randf_range(-.051,.051),dice.randf_range(-.043,.043),.133)
			plane(a,axis,(X+Y)*.012,pigment("d6b572",0,.164))
	batch=Transform3D.IDENTITY

func emit(meshes,slot):
	var data=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=v
	data[Mesh.ARRAY_NORMAL]=n
	data[Mesh.ARRAY_COLOR]=c
	data[Mesh.ARRAY_TEX_UV]=uv
	meshes.append([data,slot,null,ORIGIN])
	v=PackedVector3Array()
	n=PackedVector3Array()
	c=PackedColorArray()
	uv=PackedVector2Array()

func meadow():
	# A continuous, fine understorey merging into the village tufts.
	for i in 35700:
		var x=dice.randf_range(3.7,16.4)
		var z=dice.randf_range(-8.,9.4)
		var edge=15.08-x-.431*z
		if edge<0. or (x<5.16 and z<4.59):continue
		var trail=absf(z-.4)-1.
		var track=absf(x-4.78-.073*z)-.815+.106*sin(z*2.4)
		if trail<.0 or z>4.5 and track<-.1:continue
		if x<6.12 and x>5.685 and absf(z)>2.48:continue
		if x<6.36 and absf(z-.4)<2.06:continue
		var weight=smoothstep(-8.,-5.,z)*(1.-smoothstep(8.05,9.4,z))
		if z>4.57:weight*=smoothstep(-.13,.42,track)
		if dice.randf()>weight:continue
		var patch=.51+.23*sin(1.4*x-.67*z)+.16*cos(3.*z+.7*x)+.1*sin(4.*x+z)
		var h=(.058+.115*patch)*dice.randf_range(.59,1.11)*(.64+.36*smoothstep(0.,.29,trail))
		if dice.randf()<.094:h*=1.98
		var o=Vector3(x,height(x,z)-.044-.035*smoothstep(13.,15.,x+.44*z),z)
		var angle=dice.randf()*TAU
		var cl=Color("8d9f58").lerp(Color("bdcc80"),patch)*dice.randf_range(.88,1.11)
		for j in 3:
			var turn_angle=angle+2.094*j
			var dir=Vector3(cos(turn_angle),0,sin(turn_angle))
			var w=dir.cross(Y)*dice.randf_range(.006,.013)
			var a=o+dir*.025
			var tip=a+Y*(.034+h*dice.randf_range(.72,1.2))+dir*h*.33+X*.021
			var normal=(Y+dir*.26).normalized()
			var root=cl*.54
			root.a=.7
			cl.a=.8
			vertex(a-w,normal,root)
			vertex(tip,normal,cl)
			vertex(a+w,normal,root)
		if patch>.58 and dice.randf()<.038:
			var bloom=o+Y*(h+.103)+X*.036
			beam(o,bloom,.004,.004,pigment("8d9b54"))
			for j in 5:
				var dir=Vector3(cos(j*TAU/5.),.275,sin(j*TAU/5.))
				plane(bloom+.014*dir,dir*.027,dir.cross(Y)*.016,pigment("fff7e9",8))
			plane(bloom+Y*.004,X*.014,Z*.014,pigment("e4b451",8))

func build(meshes,slot):
	dice.seed=11367
	barn()
	stall()
	garden()
	emit(meshes,slot)
	meadow()
	emit(meshes,slot+1)

# Keep the street survey and collision mesh, recut only the shop frontage.
func sidewalk(geo,meshes,slot):
	var verts=geo[0].to_vector3_array()
	var normals=geo[1].to_vector3_array()
	var colour=geo[2].to_color_array()
	var count=0
	for i in range(0,verts.size(),3):
		var mid=(verts[i]+verts[i+1]+verts[i+2])/3.
		var keep=mid.x<5726.35 or mid.x>5729.55 or mid.z<8851. or mid.z>8872.
		for j in range(i,i+3):
			if keep:
				verts[count]=verts[j]
				normals[count]=normals[j]
				colour[count]=colour[j]
				count+=1
			else:
				var pt=verts[j]-ORIGIN
				v.append(pt)
				n.append(normals[j])
				c.append(pigment("d0bca0",10))
				uv.append(Vector2(pt.x-.028*pt.z-14.,pt.z+.028*pt.x))
	if not v.is_empty():
		emit(meshes,slot)
		geo[0]=verts.slice(0,count).to_byte_array()
		geo[1]=normals.slice(0,count).to_byte_array()
		geo[2]=colour.slice(0,count).to_byte_array()

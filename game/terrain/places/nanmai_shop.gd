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
const STONE="cebe9e"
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

# Cut stone arrises catch light without painted bright lines.
func ashlar(o,size,cl,d):
	var r=size*.5
	var rim=[Vector3(-r.x,0,-r.z+d),Vector3(-r.x,0,r.z-d),Vector3(-r.x+d,0,r.z),Vector3(r.x-d,0,r.z),
		Vector3(r.x,0,r.z-d),Vector3(r.x,0,-r.z+d),Vector3(r.x-d,0,-r.z),Vector3(-r.x+d,0,-r.z)]
	var high=o+Y*r.y
	for k in 8:
		var p=rim[k]
		var q=rim[(k+1)%8]
		var a=high+p-Y*d
		var b=high+q-Y*d
		var u=high+p-p.normalized()*d
		var w=high+q-q.normalized()*d
		face(u,a,b,w,cl)
		face(a,a-Y*(size.y-d),b-Y*(size.y-d),b,cl)
		for point in [high,w,u]:vertex(point,Y,cl)

var glazing:=PackedVector3Array()
var outward:=PackedVector3Array()
var glazing_color:=PackedColorArray()

func window(x,y,w,h):
	var trim=pigment(TRIM)
	var shadow=pigment("857765")
	for s in [-1.,1.]:
		piece(x+s*(w*.5+.045),y,0,.09,h+.18,.145,trim)
		piece(x,y+s*(h*.5+.045),0,w,.09,.14,trim)
		piece(x+s*(w*.5-.019),y,-.088,.038,h,.136,shadow)
		piece(x,y+s*(h*.5-.02),-.088,w-.08,.04,.132,shadow)
	ashlar(Vector3(x,y-h*.5-.081,.061),Vector3(w+.24,.096,.303),pigment("c6bba2"),.012)
	piece(x,y-h*.5-.147,.013,w+.141,.042,.157,pigment("938470"))
	for s in [-1.,1.]:
		piece(x+s*(w*.5+.076),y,.082,.021,h+.166,.02,pigment("d7cbb2"))
		piece(x+s*(w*.5-.054),y,-.046,.033,h-.08,.047,trim)
		piece(x,y+s*(h*.5-.055),-.046,w-.14,.034,.046,trim)
	piece(x,y,-.05,.039,h,.049,trim)
	piece(x,y+.132,-.05,w,.04,.05,trim)
	# Preserve the fixed sequence for the adjacent timber and produce.
	dice.randf()
	var centre=Vector3(x,y,-.11)
	var index=glazing.size()/6
	for corner in [Vector2.ZERO,Vector2.ONE,Vector2.RIGHT,Vector2.ZERO,Vector2(0,1),Vector2.ONE]:
		var point=centre+Vector3((corner.x-.5)*w,(corner.y-.5)*h,0.)
		glazing.append(FRAME*(batch*point))
		outward.append(FRAME*(batch.basis*Z))
		glazing_color.append(Color(corner.x,corner.y,fposmod(.27+index*.618034,1.),1.))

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
				# Match the inward-swinging 918 x 2060 leaf, recessed 411 mm.
				# The stop overlaps its edges but ends clear of the top rail.
				var timber=pigment("90795d")
				var stop=pigment("755c43")
				for s in [-1.,1.]:
					piece(x+s*.54,1.075,-.034,.08,2.15,.24,timber)
					piece(x+s*.519,1.075,-.26,.058,2.15,.212,timber)
					piece(x+s*.462,1.066,-.337,.063,2.132,.057,stop)
				piece(x,2.21,-.034,1.16,.12,.24,timber)
				piece(x,2.141,-.26,.98,.102,.212,timber)
				piece(x,2.069,-.337,.86,.045,.057,stop)
				piece(x,.005,-.173,.972,.018,.384,timber)
		start=hi
	if not gable:return
	piece(0,2.631,.024,9.15,.124,.132,pigment("917752"))
	for i in range(-23,23):
		var l=maxf(-4.55,i*.2)
		var r=minf(4.55,i*.2+.2)
		var cl=pigment("b5a488",1,.065)
		var a=top(l)
		var b=top(r)
		var sill=4.35 if l>=-.4 and r<=.4 else 2.686
		face(Vector3(l,sill,0),Vector3(r,sill,0),Vector3(r,b,0),Vector3(l,a,0),cl)
		if sill>3.:piece((l+r)*.5,3.018,-.04,r-l,.664,.08,cl)
		if l!=-.4:piece(l,(sill+a)*.5,.003,.015,a-sill,.011,pigment("a49270",1))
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
		elevation(5.1,false,[[-3.4,.95,.95,1.15],[0.,.95,.95,1.15],[3.4,.6,1.35,.75]] if s>0 else [[-3.15,.95,.95,1.15],[0.,.95,.95,1.15],[3.09,1.,0.,2.15]])
	batch=Transform3D.IDENTITY
	for sx in [-1.,1.]:
		for sz in [-1.,1.]:
			for i in 9:
				var w=.54 if i%2==0 else .31
				var block=pigment("d5bd91",0,.068)
				var y=.34+(i+.5)*.255
				ashlar(Vector3(sx*(5.158-w*.5),y,sz*(4.607-(.84-w)*.5)),Vector3(w,.247,.84-w),block,.012)
				piece(sx*(5.152-w*.5),y+.126,sz*(4.601-(.84-w)*.5),w-.02,.007,.82-w,pigment("a49074"))
	for side in [-1.,1.]:piece(0,2.814,4.47*side,10.2,.388,.16,pigment("a68e71"))
	for i in 4:
		var a=Vector3(0,PITCH[i].y,PITCH[i].x)
		var b=Vector3(0,PITCH[i+1].y,PITCH[i+1].x)
		var normal=(b-a).cross(X).normalized()
		var rot=Basis(X,normal,(b-a).normalized())
		box((a+b)*.5+Y*.07,Vector3(10.9,.14*normal.y,a.distance_to(b)),pigment("9aa1a0",8),rot)
		for side in [-1.,1.]:
			box((a+b)*.5+X*5.46*side+Y*.053,Vector3(.12,.216,a.distance_to(b)+.06),pigment("c6b394"),rot)
		for j in range(-12,13):
			var p=X*(j*.42)+Y*.14
			box((a+b)*.5+p+normal*.015,Vector3(.022,.032,a.distance_to(b)+.032),pigment("707d82",0,.042),rot)
			if j in [-8,2,11]:
				box((a+b)*.5+p+normal*.033,Vector3(.029,.008,.12+.16*absf(sin(5*j+2*i))),pigment("a37958"),rot)
	for s in [-1.,1.]:
		var ledge=Vector3(0,2.66,s*4.83)
		for i in 12:
			var a=Vector3(0,-sin(PI*i/12.),cos(PI*i/12.))*.087
			var b=Vector3(0,-sin(PI*(i+1)/12.),cos(PI*(i+1)/12.))*.087
			plane(ledge+.5*(a+b),X*11.,b-a,pigment("8d8b7c"))
			for side in [-1.,1.]:
				for p in [Vector3.ZERO,a,b]:vertex(ledge+X*side*5.5+p,X*side,pigment("c3b495"))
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
		piece(5.083,y-.017,.4,.026,.04,2.575,pigment("976c49"))
		var count=[9,10,11,10][i]
		var spacing=2.48/count
		for j in count:
			var o=Vector3(4.936+dice.randf_range(-.021,.038),y+.024,.4+(j-(count-1)*.5)*spacing+dice.randf_range(-.008,.008))
			var glass=pigment(["775135","796044","7b4c2d","4d4c49","544337"][dice.randi_range(0,4)],7,.093)
			var neck=dice.randf_range(.126,.171)+(.014 if i==0 else .0)
			var radius=spacing*dice.randf_range(.369,.428)
			turn(o,[[radius*.84,0],[radius,.016],[radius,neck-.028],[radius*.95,neck],[.052,neck+.026],[.052,neck+.046]],glass,20)
			turn(o+Y*(neck+.042),[[.052,0],[.061,.004],[.06,.016],[.05,.02],[0,.02]],pigment("af8757"),18)
			if j%3!=1:
				turn(o,[[radius*1.011,neck*.29],[radius*1.011,neck*.61]],pigment("b29668",0,.13),20)
	for z in [-.31,1.11]:
		piece(5.027,2.175,z,.012,.211,.012,dark)
		turn(Vector3(5.027,2.061,z),[[.13,0],[.128,.021],[.04,.105],[.016,.105]],pigment("bd8d53"))
		turn(Vector3(5.027,2.061,z),[[0,-.078],[.049,-.054],[.064,.01],[0,.011]],pigment("ffd388",5))
		if z<0.:piece(4.699,1.565,.4,.012,1.373,2.56,pigment("af8e57",5))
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
		for j in 50:
			var upper=j>=30
			var row=floori((j-30)/5.) if upper else floori(j/6.)
			var col_id=(j-30)%5 if upper else j%6
			if upper and dice.randf()<.325:continue
			var o=Vector3((col_id-(2. if upper else 2.5))*.12,.119 if upper else .052,(row-(1.5 if upper else 2.))*.106+z)+Vector3(dice.randf_range(-.012,.012),dice.randf_range(-.014,.016),dice.randf_range(-.009,.009))
			var col=pigment(["b84930","db833b","caae72"][i],0,.145)
			var tip=.094+dice.randf_range(-.013,.016)
			if i==1:
				turn(o,[[.025,0],[.043,.029],[.05,.062],[.043,tip-.01],[.025,tip],[0,tip+.005]],col,11)
			else:
				turn(o,[[.024,0],[.046,.011],[.057,.039],[.056,tip*.7],[.045,tip*.91],[.026,tip],[0,tip-.009]],col,12)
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
			# Stagger the three courses without disturbing the cap or grade break.
			var span=pitch
			if i!=3:
				span*=.88+.19*sin(17.*z+2.2*i)
				if z==start and i==1:span*=.54
			var stop=minf(end,z+span)
			if end-stop<.29:stop=end
			var drop=.13 if x<4. and z>=7.04 else 0.
			if x<4. and z<7.04 and stop>6.78:stop=7.045
			var h=.268 if i!=3 else .092
			var w=width if i!=3 else width+.094
			var y=(.083+.282*i if i!=3 else .852)-drop
			var dist=stop-z
			if i==0:
				piece(x,.242-drop,(z+stop)*.5,width-.046,1.11,dist-.047,pigment("918572"))
			var tile=pigment("d8c7a8" if i==3 else STONE,9,.069)
			ashlar(Vector3(x,y,(z+stop)*.5),Vector3(w,h,dist-.013),tile,.016)
			z=stop

func garden():
	boundary(3.55,4.63,9.46,.35)
	boundary(5.903,-12.88,-2.50,.39)
	boundary(5.903,2.52,4.44,.39)
	# Bed the joints just below the cut edges so a foot ray never drops
	# through to the sloping soil when it crosses between stones.
	var bed=[]
	for edge in [-.592,1.392]:
		for x in [5.12,15.13-.43*edge]:
			bed.append(Vector3(x,-.0085-.008*(x-5.)-.011*edge,edge))
	face(bed[0],bed[2],bed[3],bed[1],pigment("8e7961"))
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
			var mid=(corners[0]+corners[1]+corners[2]+corners[3])*.25
			for k in 4:
				var a=corners[k]
				var b=corners[(k+1)%4]
				var u=a.lerp(mid,.042)
				var w=b.lerp(mid,.042)
				for pt in [mid,w,u]:vertex(pt,Y,cl)
				face(u,a-Y*.003,b-Y*.003,w,cl)
				face(a-Y*.003,a-Y*.129,b-Y*.129,b-Y*.012,pigment("917b61"))
			x=end
	# Bundles follow the bank. Twine compresses the stalks at each tie.
	dice.seed=113674
	for i in 3:
		var o=[Vector3(6.64,.009,6.24),Vector3(7.31,.022,5.68),Vector3(6.92,.408,6.04)][i]
		batch=Transform3D(Basis(X,.102)*Basis(Y,[.11,.24,-.055][i]),o)
		var rings=[]
		var straw=pigment("b79558",6)
		for z in [-.61,-.48,-.342,0.,.342,.48,.61]:
			var ring=[]
			for j in 32:
				var a=j*TAU/32.
				var p=Vector3(.298*signf(cos(a))*pow(absf(cos(a)),.25),.202*signf(sin(a))*pow(absf(sin(a)),.294),0)
				var scale=.96 if absf(z)==.342 else dice.randf_range(.99,1.055)
				ring.append(p*scale+Z*z)
			if not rings.is_empty():
				var prev=rings.back()
				for j in 32:
					var k=(j+1)%32
					face(prev[j],prev[k],ring[k],ring[j],straw)
			if absf(z)==.342:
				for j in 32:
					var u=ring[j]
					var w=ring[(j+1)%32]
					beam(u+.005*(u-Z*z).normalized(),w+.005*(w-Z*z).normalized(),.014,.014,pigment("ad905e"))
			if absf(z)==.61:
				for j in 32:
					var p=ring[j]
					var q=ring[(j+1)%32]
					for pt in [Z*z,p,q]:vertex(pt,Z*signf(z),straw)
					for k in 18:
						var start=p.lerp(q,dice.randf())-Z*signf(z)*.044
						var tip=start+Vector3(dice.randf_range(-.091,.091),dice.randf_range(-.086,.073),signf(z)*dice.randf_range(.067,.186))
						var width=(q-p).normalized()*.006
						for pt in [start-width,tip,start+width]:vertex(pt,Z*signf(z),pigment("c8ae76",0,.21))
			rings.append(ring)
		for k in 660:
			var j=dice.randi_range(0,31)
			var t=dice.randf()
			var cl=pigment("c0a369",0,.232)
			for idx in range(1,rings.size()):
				var p=rings[idx-1][j].lerp(rings[idx-1][(j+1)%32],t)
				var q=rings[idx][j].lerp(rings[idx][(j+1)%32],t)
				var normal=Vector3(p.x,p.y,0).normalized()
				var w=normal.cross(Z)*.007
				var belly=p.lerp(q,dice.randf_range(.13,.87))+normal*dice.randf_range(.003,.044)+w*dice.randf_range(-3.3,3.3)
				plane((p+belly)*.5,belly-p,w,cl)
				plane((q+belly)*.5,q-belly,w,cl)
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
	dice.seed=1136701
	for i in 43100:
		var x=dice.randf_range(3.7,16.4)
		var z=dice.randf_range(-8.,9.4)
		var edge=15.08-x-.431*z
		if edge<0. or (x<5.16 and z<4.59):continue
		var trail=absf(z-.4)-1.
		var track=absf(x-4.78-.073*z)-.815+.106*sin(z*2.4)+.038*cos(5.1*z)
		if trail<.038 or edge<.04 or z>4.5 and track<-.1:continue
		if x<6.12 and x>5.685 and absf(z)>2.48:continue
		if x<6.06 and absf(z-.4)<1.9:continue
		var weight=smoothstep(-8.,-5.,z)*(1.-smoothstep(8.05,9.4,z))
		if z>4.57:weight*=smoothstep(-.15,.23,track)
		if dice.randf()>weight:continue
		var patch=.51+.23*sin(1.4*x-.67*z)+.16*cos(3.*z+.7*x)+.1*sin(4.*x+z)
		var fringe=1.-smoothstep(.19,.49,absf(x-5.90)) if absf(z)>2.48 else 0.
		var h=(.058+.065*patch+.068*fringe)*dice.randf_range(.78,1.06)*(.64+.36*smoothstep(0.,.29,trail))
		if dice.randf()<.071:h*=1.83
		var tuft=sin(3.5*x+z)*cos(4.1*z-x)+.46*sin(5.1*x+1.6*z)
		h+=.23*smoothstep(.87,1.28,tuft)*dice.randf()
		h=minf(h,1.9*minf(edge,trail)-.05)
		var o=Vector3(x,height(x,z)-.044-.035*smoothstep(13.,15.,x+.44*z),z)
		var angle=dice.randf()*TAU
		var cl=Color("889f56").lerp(Color("adc369"),patch)*dice.randf_range(.88,1.11)
		for j in 3:
			var turn_angle=angle+2.094*j
			var dir=Vector3(cos(turn_angle),0,sin(turn_angle))
			var w=dir.cross(Y)*dice.randf_range(.004,.0095)
			var a=o+dir*.025
			var tip=a+Y*(.034+h*dice.randf_range(.72,1.2))+dir*h*.33+X*.021
			var normal=(Y+dir*.26).normalized()
			var root=cl
			root.a=.7
			cl.a=.8
			vertex(a-w,normal,root)
			vertex(tip,normal,cl)
			vertex(a+w,normal,root)
		if tuft>.26 and dice.randf()<.036:
			var bloom=o+Y*(h+.103)+X*.036
			beam(o,bloom,.004,.004,pigment("8d9b54"))
			for j in 5:
				var dir=Vector3(cos(j*TAU/5.),.275,sin(j*TAU/5.))
				plane(bloom+.014*dir,dir*.027,dir.cross(Y)*.016,pigment("fff7e9",8))
			plane(bloom+Y*.004,X*.014,Z*.014,pigment("e4b451",8))

	# Taller tussocks break the even sward where the trail is not walked.
	for patch in [Vector3(10.63,.52,4.68),Vector3(9.47,.32,6.52),Vector3(8.34,.29,3.58),Vector3(12.49,.41,2.68),Vector3(8.17,.32,-4.78),Vector3(7.44,.36,-3.6)]:
		for i in 144:
			var theta=dice.randf()*TAU
			var radius=sqrt(dice.randf())
			var spread=Vector3(cos(theta),0,sin(theta))*radius
			var x=patch.x+.38*spread.x
			var z=patch.z+.29*spread.z
			var a=Vector3(x,height(x,z)-.034,z)
			var h=patch.y*(1.-.64*radius*radius)*dice.randf_range(.65,1.12)
			var bend=spread*.112+X*.036
			var axis=Vector3(-sin(theta),0,cos(theta))*.008
			var mid=a+Y*(.64*h)+bend*.26
			var tip=a+Y*h+bend
			var cl=pigment("90a855",0,.105)
			face(a-axis,a+axis,mid+axis,mid-axis,cl,Y)
			for pt in [mid-axis,tip,mid+axis]:vertex(pt,Y,cl)

func build(meshes,slot):
	dice.seed=11367
	barn()
	stall()
	garden()
	emit(meshes,slot)
	v=glazing
	n=outward
	c=glazing_color
	uv.resize(v.size())
	uv.fill(Vector2(-2.,-2.))
	emit(meshes,1)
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

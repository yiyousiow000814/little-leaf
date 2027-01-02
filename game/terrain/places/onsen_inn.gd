extends RefCounted
## B27 雾泉乡 226. All nine material streams and the room anchor
## use the same translation. Move hinges only after making panels local.
const SHIFT:=Vector3(-.29,1.95,-1.47)
const FRONT:=Vector3(23345.49,49.45,6848.2)
const RIGHT:=Vector3(.9805,0,-.1963)
const OUT:=Vector3(.1963,0,.9805)
const BANKS:=[0,1967,2691,5741,6041,92816,93089,301982,302252]

static func move_house(offset:int,channels:Array):
	if channels.is_empty() or offset not in BANKS:return
	var xyz:PackedVector3Array=channels[0].to_vector3_array()
	for i in xyz.size():xyz[i]+=SHIFT
	channels[0]=xyz.to_byte_array()
	if offset==6041:trim(channels,true)

static func trim(channels:Array,stairs:bool):
	var xyz:PackedVector3Array=channels[0].to_vector3_array()
	var keep:=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start:=0
	for i in range(0,xyz.size()+3,3):
		if i<xyz.size():
			var at:Vector3=(xyz[i]+xyz[i+1]+xyz[i+2])/3.-FRONT
			var u:=at.dot(RIGHT)
			var v:=at.dot(OUT)
			if stairs:
				if absf(u+3.27)>1.61 or v< -1.21 or v>.69 or at.y< -3.15 or at.y>.01:continue
				if absf((xyz[i]-FRONT).dot(RIGHT)+3.27)>1.62:continue
			elif absf(u)>11.61 or absf(v-1.7)>.35:continue
		for j in 3:
			var stride:=16 if j==2 else 12
			if i>start:keep[j].append_array(channels[j].slice(start*stride,i*stride))
		start=i+3
	for j in 3:channels[j]=keep[j]

static func at(x:float,y:float,z:float)->Vector3:
	return FRONT+RIGHT*x+Vector3.UP*y+OUT*z

# Survey at the inner edge of the sloping sidewalk.
static func street(x:float)->float:
	return .15*x+.62+.018*maxf(0.,-x-6.)*.35+.003*maxf(x,0.)

static func edge(x:float)->float:
	return 1.725-.00049*pow(x+1.,2.)

static func rise(x:float,z:float)->float:
	var ramp:=smoothstep(-5.3,-4.5,x)*(1.-smoothstep(-2.,-1.,x))
	return ramp*street(x)*smoothstep(.01,1.71,z)

var xyz:=PackedVector3Array()
var normals:=PackedVector3Array()
var paints:=PackedColorArray()

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color):
	var n:=(c-a).cross(b-a).normalized()
	for v in [a,b,c,a,c,d]:
		xyz.append(v)
		normals.append(n)
		paints.append(color)

func block(a:float,b:float,z:float,w:float,ya:float,yb:float,depth:float,color:Color):
	var p:=at(a,ya,z)
	var q:=at(b,yb,z)
	var f:=OUT*w
	var down:=Vector3.DOWN*depth
	quad(p,q,q+f,p+f,color)
	quad(p+f,q+f,q+f+down,p+f+down,color)
	quad(q,p,p+down,q+down,color)
	quad(p,p+f,p+f+down,p+down,color)
	quad(q+f,q,q+down,q+f+down,color)
	quad(p+down,p+f+down,q+f+down,q+down,color)

func rail(a:float,b:float):
	var n:=ceili((b-a)/1.42)
	var timber:=Color("5a4246")
	for i in n+1:
		var x:=lerpf(a,b,float(i)/n)
		var y:=maxf(.0,street(x))
		block(x-.045,x+.045,1.49,.09,y+1.05,y+1.05,1.11,timber)
		if i==0:continue
		var prev:=lerpf(a,b,float(i-1)/n)
		var h:=maxf(0.,street(prev))
		for rail_y in [.29,.65,1.05]:
			block(prev,x,1.5,.07,h+rail_y,y+rail_y,.065,timber)
		for j in range(1,5):
			var xx:=lerpf(prev,x,j*.2)
			var top:=lerpf(h,y,j*.2)+.66
			block(xx-.016,xx+.016,1.52,.033,top,top,.62,timber)

# Keep the planting on the courtyard side of the uphill wall, below the sill.
func shrubs():
	const Grove=preload("res://look/grove.gd")
	var leaves=Grove.begin()
	var dice=RandomNumberGenerator.new()
	dice.seed=226
	for i in 14:
		var center:=at(1.15+i*.74,0.,1.015)
		var height:=dice.randf_range(.41,.62)
		for j in 68:
			var theta:=dice.randf()*TAU
			var dy:=dice.randf_range(.02,.96)
			var w:=sqrt(1.-dy*dy)
			var normal:=Vector3(cos(theta)*w,dy,sin(theta)*w)
			var offset:=normal*Vector3(.39,height,.295)*dice.randf_range(.78,1.)
			Grove.card(leaves,center+offset,(normal+Vector3.UP*.65).normalized(),dice.randf_range(.15,.23),dice.randf()*TAU,Color("547541").lerp(Color("9fba5f"),dy*.74))
	return [leaves.commit_to_arrays(),-11040]

func terrace():
	var stone:=Color("baafa3")
	for row in 4:
		var z:=row*.426
		for n in range(34):
			var x:=maxf(-11.6,-11.6+n*.72-(row%2)*.36)
			var xx:=minf(11.6,-11.6+(n+1)*.72-(row%2)*.36)
			if x>=xx:continue
			var stop:=edge((x+xx)*.5)+.014 if row==3 else z+.426
			var tint:=stone.lightened(float((n*7+row*3)%5)*.012)
			quad(at(x,rise(x,z)-.006,z),at(xx,rise(xx,z)-.006,z),at(xx,rise(xx,stop)-.006,stop),at(x,rise(x,stop)-.006,stop),stone*.76)
			quad(at(x+.005,rise(x,z),z+.005),at(xx-.005,rise(xx,z),z+.005),at(xx-.005,rise(xx,stop),stop-.005),at(x+.005,rise(x,stop),stop-.005),tint)
	for ends in [[-11.6,-4.5],[-2.,11.6]]:
		var n:=ceili((ends[1]-ends[0])/.72)
		for i in n:
			var a:=lerpf(ends[0],ends[1],float(i)/n)
			var b:=lerpf(ends[0],ends[1],float(i+1)/n)
			var h:=maxf(0.,street(a))
			var hh:=maxf(0.,street(b))
			block(a,b,1.42,.32,h+.035,hh+.035,3.35,stone*.8)
			for course in ceili((maxf(absf(street(a)),absf(street(b)))+.12)/.29):
				block(a+.004,b-.004,1.414,.337,h+.07-course*.29,hh+.07-course*.29,.282,stone.lightened(.025*((i+course)%4)))
		rail(ends[0]+.048,ends[1]-.048)
	block(-11.61,-11.56,0.,1.54,-.009,-.009,3.,stone)
	block(11.56,11.61,0.,1.54,-.009,-.009,3.,stone)
	# Return the courses along the visible west end of the platform,
	# including the recessed porch. Keep the footing below the side path.
	for j in 9:
		var z:float=-1.27
		while z<1.45:
			var next:=minf(1.45,z+(.36 if j%2==1 and z< -1.26 else .72))
			if next-z>.018:
				var top:float=-.006-j*.29
				block(-11.75,-11.56,z+.006,next-z-.012,top,top,.279,stone.lightened(.022*((j+int(z*5)+9)%4)))
			z=next
	block(-11.75,-11.56,-1.27,2.74,.046,.046,.054,stone)
	return [xyz.to_byte_array(),normals.to_byte_array(),paints.to_byte_array()]

# Split the existing lattice panels at the meeting stile. Do this before
# pivot-local conversion, so both runners keep the same surveyed origin.
static func split(moving:Dictionary):
	if not moving.has("onsen:0"):return
	var record=moving["onsen:0"]
	var gate:Array=record[0].duplicate()
	if gate[0]!="226":return
	var center:=Vector3(gate[1],gate[2],gate[3])
	var right=gate.duplicate()
	gate[8]=3
	right[8]=4
	record[0]=gate
	var second:Dictionary={}
	for kind in record[1]:
		var part=record[1][kind]
		var v=part[0].to_vector3_array()
		var normals_in=part[1].to_vector3_array()
		var colors_in=part[2].to_color_array()
		for sign_value in [-1.,1.]:
			var points:=PackedVector3Array()
			var facing:=PackedVector3Array()
			var tint:=PackedColorArray()
			for i in range(0,v.size(),3):
				var poly:=[]
				for j in 3:
					var a=i+j
					var b=i+(j+1)%3
					var u=(v[a]-center).dot(RIGHT)*sign_value
					var w=(v[b]-center).dot(RIGHT)*sign_value
					if u>=0.:poly.append([v[a],normals_in[a],colors_in[a]])
					if u*w<0.:
						var f=u/(u-w)
						poly.append([v[a].lerp(v[b],f),normals_in[a].lerp(normals_in[b],f),colors_in[a].lerp(colors_in[b],f)])
				for j in range(1,poly.size()-1):
					for t in [0,j,j+1]:
						points.append(poly[t][0])
						facing.append(poly[t][1])
						tint.append(poly[t][2])
			var half=[points.to_byte_array(),facing.to_byte_array(),tint.to_byte_array()]
			if sign_value<0.:record[1][kind]=half
			else:second[kind]=half
	moving["onsen:0:right"]=[right,second]

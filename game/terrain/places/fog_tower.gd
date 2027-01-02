extends RefCounted
# 灯河港/房子设计/大房子/大房子.json 13383 at 37e10e89.
# Keep the entry bank's hinge trigger and the original interior. The old
# footprint describes the wide water tank, not the narrower supporting shaft.
const O := Vector3(24500,15.4,13453)
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var c:=PackedColorArray()

func tri(a:Vector3,b:Vector3,d:Vector3,face:Vector3,tint:Color):
	var normal:=(d-a).cross(b-a).normalized()
	if normal.is_zero_approx():return
	var reverse:=normal.dot(face)<0.
	if reverse:normal=-normal
	for p in [a,d if reverse else b,b if reverse else d]:
		v.append(O+p)
		n.append(normal)
		c.append(tint)

func quad(a:Vector3,b:Vector3,d:Vector3,e:Vector3,face:Vector3,tint:Color):
	tri(a,b,d,face,tint)
	tri(a,d,e,face,tint)

func band(low:float,high:float,r1:float,r2:float,tint:Color,opening:bool=false,count:int=28):
	for i in count:
		var a:=Vector3(sin(TAU*i/count),0.,cos(TAU*i/count))
		var b:=Vector3(sin(TAU*(i+1)/count),0.,cos(TAU*(i+1)/count))
		if opening and (i==0 or i==count-1):
			if i==0:a=a.lerp(b,.5/(b.x*r1))
			else:b=b.lerp(a,-.5/(a.x*r1))
		quad(a*r1+Vector3.UP*low,b*r1+Vector3.UP*low,b*r2+Vector3.UP*high,a*r2+Vector3.UP*high,a+b,tint)

		if r1==r2:
			for j in range(n.size()-6,n.size()):
				n[j]=((v[j]-O)*Vector3(1.,0.,1.)).normalized()

func arch(out:Vector3,bottom:float,width:float,h:float,r:float):
	var t:=out.cross(Vector3.UP)
	var centre:=out*(r+.024)+Vector3.UP*bottom
	var side:=width*.5
	var last:=Vector2(-side,0)
	for i in 14:
		var phi:=PI*i/12.
		var to:=Vector2(-cos(phi)*side,h-side+sin(phi)*side) if i<13 else Vector2(side,0)
		var a:=centre+t*last.x+Vector3.UP*last.y
		var b:=centre+t*to.x+Vector3.UP*to.y
		var rim:=(b-a).cross(out).normalized()*.088
		tri(centre,a,b,out,Color("46505e"))
		quad(a+out*.025,b+out*.025,b+out*.025+rim,a+out*.025+rim,out,Color("ddd6c8"))
		last=to

# The generated spiral ends at 5.6 radians. The square slab cutout
# leaves an open south sector beyond the last tread. Close that landing
# to the floor edge without changing the rise, radius or any step.
func landing(y:float):
	var colour:=Color("b08355")
	var points:=[Vector3(-.053,y,.156),Vector3(-.343,y,.992),Vector3(-.343,y,1.05),Vector3(.36,y,1.05),Vector3(.36,y,.986),Vector3(.056,y,.156)]
	var under:=Vector3.DOWN*.095
	for j in range(1,points.size()-1):
		tri(points[0],points[j],points[j+1],Vector3.UP,colour)
		tri(points[0]+under,points[j]+under,points[j+1]+under,Vector3.DOWN,colour)
	for j in points.size():
		if j in [0,2]:continue
		var a:Vector3=points[j]
		var b:Vector3=points[(j+1)%points.size()]
		quad(a,b,b+under,a+under,(b-a).cross(Vector3.UP),colour)

# Stock pieces with a small chamfer along the joinery edges.
func stock(x:float,y:float,z:float,width:float,h:float,d:float,paint:Color):
	var bevel:=minf(.008,minf(width,h)*.17)
	var axis:=Vector3(x,y,z)
	var rim:=PackedVector3Array()
	for end in [-1.,1.]:
		for p in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
			rim.append(axis+Vector3(p.x*width*.5,p.y*h*.5,end*(d*.5-bevel)))
	for j in 4:
		var k:=(j+1)%4
		var side:=(rim[k]+rim[j+4])*.5-axis
		quad(rim[j],rim[k],rim[k+4],rim[j+4],side,paint)
	for sign_z in [-1.,1.]:
		var inset:=PackedVector3Array()
		var idx:=0 if sign_z<0 else 4
		for i in 4:
			var p:=rim[i+idx]-axis
			inset.append(axis+Vector3(p.x-signf(p.x)*bevel,p.y-signf(p.y)*bevel,sign_z*d*.5))
		var facing:Vector3=Vector3.BACK*sign_z
		for i in 4:
			var j:=(i+1)%4
			quad(inset[i],inset[j],rim[j+idx],rim[i+idx],facing,paint)
		quad(inset[0],inset[1],inset[2],inset[3],facing,paint)

func stud(centre:Vector3,r:float,depth:float,paint:Color):
	for i in 12:
		var a:=Vector3(cos(TAU*i/12),sin(TAU*i/12),0)
		var b:=Vector3(cos(TAU*(i+1)/12),sin(TAU*(i+1)/12),0)
		var top:=centre+Vector3.BACK*depth
		quad(centre+a*r,centre+b*r,top+b*r*.83,top+a*r*.83,a+b,paint)
		tri(top,top+a*r*.83,top+b*r*.83,Vector3.BACK,paint)

# The old entry bank mistakenly assigned four horizontal plinth triangles
# to a moving leaf. Keep its surveyed trigger and inward swing, replace
# the four triangles with the actual one-metre timber door.
func door(moving:Dictionary):
	for key in moving:
		if not key.begins_with("fogport:") or str(moving[key][0][0])!="13383":continue
		var gate:Array=moving[key][0].duplicate()
		gate[9]=.455
		var rust:=Color("a8493c")
		var iron:=Color("46505e")
		var brass:=Color("d7a462")
		stock(0,1.095,3.173,.974,2.146,.046,Color("753833"))
		for i in 6:
			stock((i-2.5)*.156,1.095,3.202,.155,2.107,.018,rust.lightened(.018*(i%3)))
		for sign_x in [-1.,1.]:
			stock(sign_x*.433,1.095,3.214,.097,2.144,.037,rust)
		for h in [.111,.866,2.102]:
			stock(0,h,3.214,.765,.129,.039,rust)
		for h in [.25,1.87]:
			stock(-.31,h,3.243,.332,.05,.018,iron)
			for x in [-.445,-.19]:stud(Vector3(x,h,3.249),.011,.009,brass)
		stock(.386,1.043,3.243,.079,.201,.024,iron)
		stud(Vector3(.386,1.06,3.255),.031,.046,brass)
		stock(.332,1.06,3.304,.15,.024,.029,brass)
		var slot:int=moving[key][1].keys()[0]
		moving[key]=[gate,{slot:[v.to_byte_array(),n.to_byte_array(),c.to_byte_array()]}]
		return

func surround():
	var frame:=Color("765044")
	var stone:=Color("ddd6c8")
	for side in [-1.,1.]:
		stock(.578*side,1.082,3.523,.167,2.211,.19,stone)
		stock(.543*side,1.083,3.337,.106,2.209,.426,frame)
		stock(.508*side,1.089,3.543,.06,2.206,.076,Color("936854"))
		stock(.496*side,1.086,3.263,.063,2.197,.04,Color("513d39"))
		stock(.58*side,.111,3.557,.178,.231,.175,Color("bca88b"))
	stock(0,2.285,3.548,1.404,.191,.188,stone)
	stock(0,2.228,3.327,1.107,.082,.421,frame)
	stock(0,2.201,3.548,1.11,.066,.086,Color("936854"))
	stock(0,-.058,3.818,1.356,.127,1.372,Color("b6aa97"))

func shell():
	surround()
	for h in [3.6,7.2,10.8,16.]:landing(h)
	var red:=Color("b5533f")
	var cream:=Color("f3ecdc")
	# Hide only the exposed slab ends behind stone courses. A 28-sided
	# chord sits inside the circular floor outline between each pair of posts.
	var stone:=Color("c8baa3")
	band(-.82,.12,3.67,3.67,stone,true)
	band(.12,.151,3.67,3.6,stone,true)
	for level in [3.6,7.2,10.8]:
		band(level-.214,level-.193,3.6,3.67,stone)
		band(level-.193,level+.012,3.67,3.67,stone)
		band(level+.012,level+.038,3.67,3.6,stone)
	band(-.015,2.2,3.6,3.6,cream,true)
	band(2.2,3.6,3.6,3.6,cream)
	band(3.6,7.2,3.6,3.6,red)
	band(7.2,10.8,3.6,3.6,cream)
	band(10.8,14.4,3.6,3.6,red)
	band(14.4,14.6,3.6,3.6,cream)
	band(14.6,16.02,3.6,5.4,Color("e9dcc4"))
	band(16.02,21.2,5.4,5.4,red)
	band(17.8,19.3,5.45,5.45,cream,false,40)
	band(21.2,21.2,5.75,5.36,Color("46505e"))
	band(21.2,24.5,5.75,0.,Color("6c848e"))
	for ring in [[24.48,.0,24.7,.22],[24.7,.22,24.91,.04],[24.91,.04,25.05,.16],[25.05,.16,25.21,.0]]:
		band(ring[0],ring[2],ring[1],ring[3],Color("eebb4a") if ring[0]<24.91 else Color("ff8f6a"),false,12)
	for j in 4:
		for side in [Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD]:
			if side!=Vector3.FORWARD or j%2==0:arch(side,j*3.6+1.1,.8,1.4,3.6)
	for side in [Vector3.LEFT,Vector3.RIGHT,Vector3.FORWARD,Vector3.BACK]:
		arch(side,17.1,1.6,1.6,5.48)
	# Keep the surveyed 12 x 6 m stone apron. Give the edges depth and
	# leave narrow, shallow joints between the staggered courses.
	var paving:=Color("a69b88")
	stock(0,-.189,7.5,12.,.314,6.,paving)
	for row in 8:
		var start:float=-6.
		var z:float=4.875+row*.75
		for col in 11:
			var width:=.6 if row%2==1 and col in [0,10] else 1.2
			var tint:=Color("b9b1a1").lightened(.022*((col*5+row*3+col*row)%4))
			stock(start+width*.5,-.025,z,width-.006,.026,.745,tint)
			start+=width
			if start>5.995:break
	return [v.to_byte_array(),n.to_byte_array(),c.to_byte_array()]

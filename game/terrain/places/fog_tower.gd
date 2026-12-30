extends RefCounted
# 灯河港/房子设计/大房子/大房子.json 13383 at 37e10e89.
# Keep the entry bank's moving leaf and the original interior. The old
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
			var edge:=a if i==0 else b
			var back:=edge*r1-Vector3(0,0,.45)
			quad(edge*r1+Vector3.UP*low,back+Vector3.UP*low,back+Vector3.UP*high,edge*r1+Vector3.UP*high,-edge*Vector3.RIGHT,tint)
		quad(a*r1+Vector3.UP*low,b*r1+Vector3.UP*low,b*r2+Vector3.UP*high,a*r2+Vector3.UP*high,a+b,tint)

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

func shell():
	for h in [3.6,7.2,10.8,16.]:landing(h)
	var red:=Color("b5533f")
	var cream:=Color("f3ecdc")
	band(-.82,-.015,3.6,3.6,Color("9b978c"))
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
	var paving:=Color("b9b1a1")
	quad(Vector3(-.58,-.012,3.59),Vector3(.58,-.012,3.59),Vector3(.58,-.012,4.5),Vector3(-.58,-.012,4.5),Vector3.UP,paving)
	quad(Vector3(-6,-.012,4.5),Vector3(6,-.012,4.5),Vector3(6,-.012,10.5),Vector3(-6,-.012,10.5),Vector3.UP,paving)
	return [v.to_byte_array(),n.to_byte_array(),c.to_byte_array()]

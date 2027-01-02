extends RefCounted
const Stone = preload("res://terrain/places/spring22.gd")
static func mount(root:Node3D, slug:String, stone:Material):
	if slug=="kasa":
		flight(root,stone,Vector3(21800.2077,206.1,6432.7565),Vector2(.9928,.1197),1.74,.93,.35,3,.15,.55)
		return
	flight(root,stone,Vector3(23496.6858,71.8,6922.3669),Vector2(-.9549,.297),1.68,1.45,.31,13,.177,1.90)
	flight(root,stone,Vector3(22873.4056,43.9,7023.81),Vector2(-.9075,.4201),1.68,1.44,.29,32,.179,2.95)

# Measured from the door. Follow the 1.4 m recessed veranda, then
# descend to the hillside. Split the long inn flight at two rest landings.
static func flight(root:Node3D,stone:Material,door:Vector3,axis:Vector2,width:float,depth:float,pitch:float,count:int,step:float,base:float):
	var forward := Vector3(-axis.y,0.,axis.x).normalized()
	Stone.slab(root,stone,door+forward*(depth*.5),width,depth,base,axis.angle())
	var cedar := StandardMaterial3D.new()
	cedar.albedo_color=Color("754e39")
	cedar.roughness=.87
	var right:=Vector3(axis.x,0.,axis.y).normalized()
	var previous:=Vector3.ZERO
	for i in count:
		var length := 1.15 if i in [11,22] and count>20 else pitch
		var pos := door+forward*(depth+length*.5)-Vector3.UP*step*(i+1)
		Stone.slab(root,stone,pos,width,length,base+step*minf(count-i,3),axis.angle())
		if count>6 and (i%3==0 or length>1. or i==count-1):
			for side in [-1.,1.]:
				var offset:Vector3=right*side*(width*.5-.075)
				for point in ([pos] if length<1. else [pos-forward*.47,pos+forward*.47]):
					Stone.slab(root,cedar,point+offset+Vector3.UP*.97,.095,.095,1.0,axis.angle())
				if previous!=Vector3.ZERO:
					bar(root,cedar,previous+offset,pos+offset-forward*.47 if length>1. else pos+offset,right)
				if length>1.:bar(root,cedar,pos+offset-forward*.47,pos+offset+forward*.47,right)
			previous=pos+forward*.47 if length>1. else pos
		depth+=length

static func bar(root:Node3D,cedar:Material,start:Vector3,end:Vector3,right:Vector3):
	var z:=(end-start).normalized()
	var basis:=Basis(right,z.cross(right),z)
	var top:=(start+end)*.5+Vector3.UP*.958
	Stone.slab(root,cedar,top,.11,start.distance_to(end)+.04,.075)
	var part:MeshInstance3D=root.get_child(-1)
	part.basis=basis

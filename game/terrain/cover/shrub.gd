extends RefCounted
## Layered, wind-pruned crowns. One cached, opaque mesh per roadside variant.
const STEPS=10
const BANDS=6
const SHADOW=Color("304b3d")
const MID=Color("668747")
const SUN=Color("b6c961")
var mesh:=SurfaceTool.new()
var rng:=RandomNumberGenerator.new()
var count:=0

func paint(p:Vector3,n:Vector3,t:float):
	mesh.set_normal(n)
	mesh.set_color(SHADOW.lerp(MID,smoothstep(.0,.61,t)).lerp(SUN,smoothstep(.49,1.14,t)))
	mesh.add_vertex(p)
	count+=1

func lobe(center:Vector3,scale:Vector3,phase:float):
	var base:=count
	var tint:=rng.randf_range(-.1,.09)
	for j in BANDS+1:
		var angle:=PI*(float(j)/BANDS-.5)
		for i in STEPS:
			var u:float=TAU*(i+.38*(j%2))/STEPS+phase
			var n:=Vector3(cos(u)*cos(angle),sin(angle),sin(u)*cos(angle))
			var r:=1.+.094*sin(3.*u+angle)*cos(angle)
			var pt:=center+n*scale*r
			var normal:=(n+Vector3.UP*.28).normalized()
			paint(pt,normal,.21+.31*pt.y+.23*n.y+tint+rng.randf_range(-.06,.06))
			if j==BANDS:continue
			var a:int=base+j*STEPS+i
			var b:int=base+j*STEPS+(i+1)%STEPS
			if j>0:
				for v in [a,b,a+STEPS]:mesh.add_index(v)
			if j<BANDS-1:
				for v in [b,b+STEPS,a+STEPS]:mesh.add_index(v)
	# Short paired shoots catch light across the outline without alpha noise.
	for i in 26:
		var u:=rng.randf_range(0.,TAU)
		var v:=rng.randf_range(-.39,1.48)
		var n:=Vector3(cos(u)*cos(v),sin(v),sin(u)*cos(v))
		var origin:=center+n*scale*.86
		var cross_axis:=Vector3(-sin(u),0.,cos(u))
		var normal:=(n+Vector3.UP*1.15).normalized()
		var c:=.34+origin.y*.28+.16*n.y+tint+rng.randf_range(-.06,.11)
		for sign_x in [-1.,1.]:
			var dir:Vector3=(n+cross_axis*sign_x*.56+Vector3.UP*.4).normalized()
			var stem:=dir*rng.randf_range(.15,.26)
			var w:=Vector3.UP.cross(dir).normalized()*.063
			var b:=count
			paint(origin,normal,c-.27)
			paint(origin+stem*.53+w,normal,c)
			paint(origin+stem*.48-w,normal,c-.064)
			paint(origin+stem,normal,c+.19)
			for k in [0,1,2,1,3,2]:mesh.add_index(b+k)

func build(key:String,mat:Material)->ArrayMesh:
	rng.seed=key.hash()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var foliage:=mat.duplicate() as StandardMaterial3D
	foliage.backlight_enabled=true
	foliage.backlight=Color(.08,.12,.034)
	mesh.set_material(foliage)
	var angle:=rng.randf()*TAU
	lobe(Vector3(.06,.65,.02),Vector3(.93,.86,.84),angle)
	for i in 6:
		var a:=angle+TAU*i/6.
		var h:=rng.randf_range(.35,.68)
		lobe(Vector3(cos(a)*.83,h,sin(a)*.74),Vector3(.64,h+.08,.61),a)
	return mesh.commit()

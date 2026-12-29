extends RefCounted
## Functional items only. The paired cooking vessels share these mesh helpers.
static func install(_house: Node3D, id: String, model: String, item: MeshInstance3D):
	if id=="13163" and model=="木长凳_C":
		var sticks := new()
		sticks.staves()
		sticks.mount_at(item,"Staves",Vector3(.934,.004,-.33))
	if id=="16592" and model=="瓷砖炉_C@叶":
		var line := new()
		line.gloves()
		line.mount_at(item,"Drying",Vector3(-3.75,1.67,-3.))
	if id=="13105" and model=="望远镜_B":
		var pair := new()
		pair.cups()
		pair.mount_at(item,"Stargazers",Vector3(-1.762,.004,-4.36))

# Keep the surveyed room pose, but unload each attached item with its
# owning furniture, like the vessels in lifeouter16. This also lets the
# room distinguish original floor-plan furniture from its small fittings.
func mount_at(item: MeshInstance3D, label: String, origin: Vector3):
	var shape := mount(item, label, Vector3.ZERO)
	shape.transform = item.transform.affine_inverse() * Transform3D(Basis.IDENTITY, origin)

var tool := SurfaceTool.new()

func _init():
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)

func mount(parent: Node3D, label: String, offset: Vector3) -> MeshInstance3D:
	var shape := MeshInstance3D.new()
	shape.name=label
	shape.position=offset
	var paint := StandardMaterial3D.new()
	paint.cull_mode=BaseMaterial3D.CULL_DISABLED
	paint.vertex_color_use_as_albedo=true
	paint.vertex_color_is_srgb=true
	paint.roughness=.54
	shape.material_override=paint
	tool.index()
	tool.generate_normals()
	shape.mesh=tool.commit()
	parent.add_child(shape)
	return shape

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,tone: String):
	tool.set_color(Color(tone))
	for p in [a,b,c,a,c,d]:
		tool.add_vertex(p)

func band(ring: Array,last: Array,tone: String):
	for j in ring.size():
		quad(last[j-1],ring[j-1],ring[j],last[j],tone)

func dot_shape(pos: Vector3,r: Vector3,tone: String):
	var last: Array = []
	for k in range(9):
		var t := (k-4)*.392
		var ring: Array=[]
		for j in 16:
			var a:= TAU*j/16.
			ring.append(pos+r*Vector3(cos(a)*cos(t),sin(t),sin(a)*cos(t)))
		if k:band(ring,last,tone)
		last=ring

func cylinder_path(path: Array, r: float, tone: String):
	var last: Array=[]
	for i in path.size():
		var along: Vector3=(path[mini(path.size()-1,i+1)]-path[maxi(0,i-1)]).normalized()
		var radius:=along.cross(Vector3(.316,.207,.772)).normalized()*r
		var ring: Array=[]
		for j in 10:
			ring.append(path[i]+radius.rotated(along,j*TAU/10.))
		if i:band(ring,last,tone)
		last=ring

func staves():
	for i in 3:
		var base:=Vector3((i-1)*.105,.009,-.17+.027*i)
		var end:=Vector3((i-1)*.105,.905+.044*i,.05)
		var wood: String=["ca8144","84452e","b36b33"][i]
		var route=[base,end]
		for j in 15:
			var t:=PI*j/14.
			route.append(end+Vector3(0,.054*sin(t),.049*(cos(t)-1.)))
		route.remove_at(1)
		cylinder_path(route,.015,wood)
		dot_shape(route.back(),Vector3.ONE*.015,wood)
		cylinder_path([base,base.lerp(end,.067)],.018,"393240")
		dot_shape(base,Vector3(.018,.009,.018),"342738")
		for j in 8:
			var start:=.816+j*.02
			cylinder_path([base.lerp(end,start),base.lerp(end,start+.017)],.018,"d79949" if j%2 else "8f6637")
	# Short wall cleat keeps the crooks from toppling onto the door leaf.
	for x in [-.156,.156]:
		cylinder_path([Vector3(x,.748,.10),Vector3(x,.748,-.063)],.017,"735243")
	cylinder_path([Vector3(-.156,.748,-.063),Vector3(.156,.748,-.063)],.02,"a46736")

func cord(t: float) -> Vector3:
	return Vector3(.13,-.069*(1.-t*t),.794*t)

func gloves():
	var rope: Array=[]
	for i in 19:rope.append(cord((i-9)/9.))
	cylinder_path(rope,.006,"ac7b44")
	for side in [-1.,1.]:
		var anchor:=cord(side)
		cylinder_path([anchor,anchor-Vector3(.14,0,0)],.012,"80523a")
		dot_shape(anchor,Vector3.ONE*.021,"c99250")
	for i in 10:
		var color: String=["b73f45","3a9c96","e29b3b","4e708f","b16c82"][i>>1]
		var hand:=1. if i%2 else -1.
		var pin:=cord((i-4.5)*.21+.013*hand)
		var w:=.90+.13*cos(i*.8)
		cylinder_path([pin+Vector3(.016,-.035,0),pin+Vector3(.012,.029,0)],.009,"c89a58")
		var last: Array=[]
		var rows: Array=[[-.005,.029],[.023,.035],[.034,.034],[.055,.032],[.089,.047],[.155,.045],[.181,.029],[.187,.002]]
		for k in rows.size():
			var ring: Array=[]
			for j in 12:
				var a:=TAU*j/12.
				ring.append(pin+w*Vector3(.51*rows[k][1]*cos(a),-rows[k][0],rows[k][1]*sin(a)+.17*hand*rows[k][0]))
			if k:band(ring,last,"f9dca9" if k in [2,4] else color)
			last=ring
		var thumb:=pin+w*Vector3(.008,-.113,.066*hand)
		cylinder_path([pin+w*Vector3(.002,-.073,.035*hand),thumb],.016*w,color)
		dot_shape(thumb,Vector3.ONE*.016*w,color)

func cups():
	for i in 2:
		var base:=Vector3(.03*i,0,.151*i)
		var color: String=["468397","b25542"][i]
		var last: Array=[]
		for row in [Vector2(.035,0),Vector2(.046,.013),Vector2(.05,.086),Vector2(.051,.096),Vector2(.046,.098),Vector2(.041,.016),Vector2(.001,.016)]:
			var ring: Array=[]
			for j in 24:
				var a:=j*TAU/24.
				ring.append(base+Vector3(cos(a)*row.x,row.y,sin(a)*row.x))
			if last:band(ring,last,color if row.y<.09 else "fff3ce")
			last=ring
		var grip: Array=[]
		for j in 13:
			var t:=j*PI/12.
			grip.append(base+Vector3(.041+.019*sin(t),.052+.031*cos(t),(.017+.034*sin(t))*(1.-2.*i)))
		cylinder_path(grip,.007,color)

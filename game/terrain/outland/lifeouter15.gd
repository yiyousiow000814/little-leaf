extends RefCounted
## Static traces attached to the same room as the furniture, in its metre frame.
## Only emit on a verified furniture layout. No extra walk or hinge surfaces.
const ROUTES := {
	"9881": [Vector2(-2.75,6.245), Vector2(-2.90,4.22), Vector2(-2.88,5.59), 6],
	"9907": [Vector2(-4.85,.845), Vector2(-2.52,.95), Vector2(-3.64,1.05), 5],
	"9921": [Vector2(-2.205,6.85), Vector2(-3.70,4.85), Vector2(-2.91,6.34), 7],
}
const INK := preload("res://terrain/outland/lifeouter15.gdshader")

static func mark(kind: int):
	var mat := ShaderMaterial.new()
	mat.shader = INK
	mat.set_shader_parameter("kind",kind)
	return mat

static func install(house: Node3D, id: String, model: String, item: MeshInstance3D):
	if id in ROUTES and model.begins_with("单人矮床_"):
		var info: Array = ROUTES[id]
		if Vector2(item.position.x,-item.position.z).distance_to(info[0])<.01:
			steps(house,info)
	if id in ["13254","13288"] and model.begins_with("长饭桌和长凳_"):
		# Paint the existing wood. An extra flat mesh at seat height flickers.
		item.material_overlay = mark(1)
	if id=="13514" and model=="长饭桌和长凳_C@叶":
		var fish := new()
		fish.catch_tray()
		fish.mount(item,"Catch",Vector3(0.,.001,.576))
	if id=="13317" and model=="锻炉_B@城" and abs(item.position.z+6.67)<.01:
		var iron := new()
		iron.shoe()
		iron.mount(house,"ForgedShoe",Vector3(-16.662,1.51,-5.12))

	if id=="13293" and model=="单人床_A":
		var pebbles := new()
		pebbles.stones()
		pebbles.mount(item,"Collection",Vector3(.28,0,0))
	if id=="13163" and model=="木长凳_C":
		var sticks := new()
		sticks.staves()
		sticks.mount(house,"Staves",Vector3(.934,.004,-.33))
	if id=="16592" and model=="瓷砖炉_C@叶":
		var line := new()
		line.gloves()
		line.mount(house,"Drying",Vector3(-3.75,1.67,-3.))
	if id=="13105" and model=="望远镜_B":
		var pair := new()
		pair.cups()
		pair.mount(house,"Stargazers",Vector3(-1.762,.004,-4.36))

static func steps(house: Node3D, route: Array):
	var start: Vector2 = route[1]
	var finish: Vector2 = route[2]
	var count: int = route[3]
	var dir := start.direction_to(finish)
	var side := Vector2(dir.y,-dir.x)
	var pen := SurfaceTool.new()
	pen.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in count:
		var foot := 1. if k%2 else -1.
		var t := float(k)/(count-1)
		var p := start.lerp(finish,t) + side*(foot*.063-.059*sin(PI*t))
		var heading := dir.rotated(foot*(-.1-.037*cos(k*7.))+.15*cos(PI*t))
		var across := Vector2(heading.y,-heading.x)
		for corner in [Vector2(-1,-1),Vector2(-1,1),Vector2(1,1),Vector2(-1,-1),Vector2(1,1),Vector2(1,-1)]:
			var v: Vector2 = p+heading*.104*corner.y+across*.064*corner.x
			pen.set_uv(Vector2(foot*corner.x,corner.y))
			pen.set_uv2(Vector2(t,k))
			pen.set_normal(Vector3.UP)
			pen.add_vertex(Vector3(v.x,.0055,-v.y))
	var print_set := MeshInstance3D.new()
	print_set.name="LittleSteps"
	print_set.mesh=pen.commit()
	print_set.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	print_set.material_override=mark(0)
	house.add_child(print_set)

var tool := SurfaceTool.new()

func _init():
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)

func mount(parent: Node3D, label: String, offset: Vector3):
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

func shoe():
	# Riveted crescent with chamfered edges, suspended on a capped peg.
	var last: Array=[]
	for k in 45:
		var angle := (k-22)*.098
		var radial := Vector3(0,cos(angle),sin(angle))
		var crown := radial*(.101+.006*sin(3.*angle))
		crown.y-=.10*pow(absf(k-22)/22.,5.)
		var ring: Array=[]
		for v in [Vector2(.002,-.012),Vector2(.002,.012),Vector2(.006,.016),Vector2(.018,.016),Vector2(.023,.012),Vector2(.023,-.012),Vector2(.019,-.016),Vector2(.006,-.016)]:
			ring.append(crown+Vector3.RIGHT*v.x+radial*v.y)
		if k:
			for j in 8:
				quad(last[j-1],ring[j-1],ring[j],last[j],["6d5650","3a3642","91745b","b68a67","665354","3a3442","9f7755","665354"][j])
		if k==0 or k==44:
			quad(ring[0],ring[1],ring[4],ring[5],"665354")
		last=ring
		if k in [4,9,14,30,35,40]:
			dot_shape(crown+Vector3(.023,0,0),Vector3(.003,.006,.006),"282333")
	cylinder_path([Vector3(-.096,.075,0),Vector3(.024,.075,0)],.012,"895234")
	dot_shape(Vector3(.015,.075,0),Vector3(.029,.011,.011),"977453")
	dot_shape(Vector3(.038,.075,0),Vector3(.008,.02,.02),"c39466")

func catch_tray():
	# Thin turned rim, two dark bands and a woven straw base.
	var last: Array=[]
	for v in [Vector2(.001,.002),Vector2(.79,.002),Vector2(.94,.024),Vector2(1,.07),Vector2(.982,.074),Vector2(.953,.069),Vector2(.90,.032),Vector2(.75,.014),Vector2(.001,.014)]:
		var ring: Array=[]
		for j in 52:
			var a:=TAU*j/52.
			ring.append(Vector3(.337*v.x*cos(a),v.y,.119*v.x*sin(a)))
		if last:
			for j in 52:
				var tone: String="a56538" if j%2 else "c68b4e"
				if v.y>.069:tone="e1b368"
				elif v.y<.024:tone="955935"
				quad(last[j-1],ring[j-1],ring[j],last[j],tone)
		last=ring
	for k in 3:
		var stripe: Array=[]
		for j in 53:
			var a:=TAU*j/52.
			var o:=Vector3(.337*cos(a),0,.119*sin(a))
			var base:=o*(.953+.018*k)+Vector3.UP*(.029+k*.013+.002*cos(26*a))
			if j:quad(stripe[0],stripe[1],base+.005*Vector3.UP,base,"895132")
			stripe=[base,base+.005*Vector3.UP]
	# One arched fish resting on its side. Pale belly faces the room.
	var hues:=["435961","55787b","72978c","90afa1","c2be96","f0d3a0","f0d6ad","d7b999","b68e72","73999e","466778","33536c"]
	last=[]
	for j in 25:
		var t:=j/24.
		var r:=.032+.97*pow(sin(PI*pow(t,.8)),.79)+.108*t
		var ring: Array=[]
		for k in 12:
			var a:=k*TAU/12.
			ring.append(Vector3(-.227+.393*t,.055+.038*r*sin(a),-.068*r*cos(a)+.023*t*t))
		if j:
			for k in 12:
				quad(last[k-1],ring[k-1],ring[k],last[k],hues[k])
		last=ring
	for s in [-1.,1.]:
		quad(Vector3(.155,.056,.013),Vector3(.171,.057,.024),Vector3(.253,.053,.024+s*.044),Vector3(.21,.064,.021),"61819a")
	quad(Vector3(-.092,.055,-.049),Vector3(-.03,.064,-.092),Vector3(.039,.062,-.085),Vector3(.061,.052,-.043),"50778b")
	dot_shape(Vector3(-.177,.081,-.013),Vector3(.015,.005,.014),"e8b65f")
	dot_shape(Vector3(-.177,.085,-.013),Vector3(.009,.004,.009),"19293d")
	dot_shape(Vector3(-.18,.089,-.016),Vector3(.003,.002,.003),"fff6dd")
	var gill: Array=[]
	for j in 13:
		var a:=j*PI/12.
		gill.append(Vector3(-.14+.029*sin(a),.055+.035*sin(a),.054*cos(a)))
	cylinder_path(gill,.0027,"766353")
	quad(Vector3(-.102,.093,.002),Vector3(-.082,.097,.026),Vector3(-.018,.093,.041),Vector3(-.038,.098,.013),"ad9268")
	for j in 10:
		var t:=.28+j*.048
		var r:=.032+.97*pow(sin(PI*pow(t,.8)),.79)+.108*t
		dot_shape(Vector3(-.227+.393*t,.055+.033*r,-.031*r+.023*t*t),Vector3(.005,.0025,.004),"cee6ce")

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

func stones():
	for i in 10:
		var x := .012*cos(i*37.)
		var z := (i-4.5)*.16
		var h := .030+.013*cos(i*1.91)
		var tone: String=["a78e74","968978","bc9f83","847461","978d83","a46d4f"][i%6]
		var last: Array=[]
		for m in 9:
			var phi := -.93+m*.309
			var ring: Array=[]
			for j in 16:
				var angle:=j*TAU/16.
				var rim:=cos(phi)*(1.+.128*sin(angle*3.+i*1.7)+.078*sin(angle*2.+phi+i))
				var y:=h*(sin(phi)+.806)*(1.+rim*.34*cos(angle+float(i)*1.54))
				ring.append(Vector3(x+(.068+.011*cos(i*4.))*rim*cos(angle),y,z+.066*rim*sin(angle)))
			if m:band(ring,last,"b59884" if i%4==0 and m==5 else tone)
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

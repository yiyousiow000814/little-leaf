extends RefCounted
## 灯河步道 at night: no lamp posts. Light hides under the coping of the river
## wall and in both kerbs; the river wall is lit from under its coping.
const Rig = preload("res://night/rig.gd")
const EDGE = preload("res://night/edge.gdshader")
var w
var q: Dictionary

func at(p, up := 0.) -> Vector3: return Vector3(p[0],Rig.ground(w,p[0],p[1])+up,p[1])

class Evening extends "res://look/style.gd":
	# Without lamp posts the sky light steps back a little, so hidden light reads.
	func at(hour: float) -> Array:
		var c := super.at(hour)
		var t := fposmod(hour,24.)
		var night := smoothstep(18.6,19.8,t)+1.-smoothstep(4.75,6.25,t)
		c[7] *= lerpf(1.,.80,night); c[9] *= lerpf(1.,.82,night)
		return c

func build(world):
	w = world
	Rig.dark(w)
	var was = w.daylight_style
	w.daylight_style = Evening.new()
	w.daylight_style.setup(w.sky,w.district)
	w.daylight_style.panes = was.panes
	q = JSON.parse_string(FileAccess.get_file_as_string("res://night/quay.json"))
	# the light now hides under the handrail, so it starts at the railing
	for i in q.par.size():
		var a := Vector2(q.par[i][0],q.par[i][1]); var n := (a-Vector2(q.road[i][0],q.road[i][1])).normalized()
		q.par[i] = [a.x+n.x*.35,a.y+n.y*.35]
	var lines: Array[Vector4] = []
	var side: Array[float] = []
	for row in [["par",1.],["k2",-1.]]:
		var l: Array = q[row[0]]
		var i := 0
		while i+4 < l.size() and lines.size() < 60:
			lines.append(Vector4(l[i][0],l[i][1],l[i+4][0],l[i+4][1])); side.append(row[1]); i += 4
	var pass2 := ShaderMaterial.new()
	pass2.shader = EDGE
	pass2.set_shader_parameter("count",lines.size())
	while lines.size() < 60: lines.append(Vector4.ZERO); side.append(0.)
	pass2.set_shader_parameter("lines",lines)
	pass2.set_shader_parameter("side",side)
	pass2.set_shader_parameter("grain",w.grain); pass2.set_shader_parameter("power",.6)
	for key in ["Asphalt","OldPavers","Paving","Sidewalk","Path","Kerb","Stone","Drain"]:
		if w.mats.has(key): w.mats[key].next_pass = pass2
	lights()
	wall_wash()
	railing()
	stairs()

# Lamps under the coping, on the water side: the river wall and the water
# take the light, the lamp itself is never seen. Both banks.
func wall_wash():
	var ring: Array = q.canal[0]
	var gone := 0.
	for i in ring.size():
		var a := Vector2(ring[i][0],ring[i][1]); var b := Vector2(ring[(i+1)%ring.size()][0],ring[(i+1)%ring.size()][1])
		var l := a.distance_to(b)
		var d := (b-a)/maxf(l,.01)
		var side := Vector2(-d.y,d.x)
		var pts := PackedVector2Array(); for p in ring: pts.append(Vector2(p[0],p[1]))
		if not Geometry2D.is_point_in_polygon((a+b)*.5+side*.5,pts): side = -side
		var t := 4.5-gone
		while t < l:
			var p := a+d*t+side*3.0
			var by_stairs: bool = p.x > TOP-2. and p.x < TOP+19. and p.y > 13140.
			if p.distance_to(Vector2(23630.,13150.)) < 150. and not by_stairs:
				lamp(Vector3(p.x,q.level-.95,p.y),"ffb468",2.4,6.5)
			t += 9.
		gone = fmod(l-(4.5-gone),9.) if l > 4.5-gone else gone+l




func lamp(p: Vector3, c: String, e: float, r: float):
	var l := OmniLight3D.new()
	l.position = p; l.light_color = Color(c); l.light_energy = e; l.omni_range = r
	l.omni_attenuation = 1.3; l.light_specular = 0.
	w.add_child(l)

func lights():
	for i in range(2,q.par.size()-2,4):
		var p: Array = q.par[i]; var c: Array = q.road[i]
		var away := Vector2(p[0]-c[0],p[1]-c[1]).normalized()
		lamp(Vector3(p[0],q.level+.95,p[1]),"ffca8c",.45,7.)
		var k: Array = q.k2[i]
		lamp(at([k[0]+away.x*.5,k[1]+away.y*.5],.35),"ffb870",.55,6.)



# ---- railing on both banks, 1.10 m, light under the handrail; stairs to the water
var tone := Color.WHITE
const TOP := 23582.  # x where the stairs begin
var iron := StandardMaterial3D.new()
var stone := StandardMaterial3D.new()

func bar(st: SurfaceTool, a: Vector3, b: Vector3, wide: float, high: float):
	var f := (b-a).normalized(); var r := f.cross(Vector3.UP)
	if r.length() < .01: r = Vector3.RIGHT
	r = r.normalized(); var u := r.cross(f).normalized()
	var c := []
	for p in [a,b]: for k in [[-1,-1],[1,-1],[1,1],[-1,1]]: c.append(p+r*wide*.5*k[0]+u*high*.5*k[1])
	for k in 4:
		var m := (k+1)%4
		var n: Vector3 = (c[k]+c[m]-c[0]-c[2]).normalized()
		for i in [k,m,m+4,k,m+4,k+4]: st.set_color(tone); st.set_normal(n); st.add_vertex(c[i])
	for e in [[0,1,2,0,2,3,-f],[4,6,5,4,7,6,f]]:
		for i in 6: st.set_color(tone); st.set_normal(e[6]); st.add_vertex(c[e[i]])

func add(st: SurfaceTool, m: Material):
	var o := MeshInstance3D.new(); o.mesh = st.commit(); o.material_override = m; w.add_child(o)

# distance from the canal outline to the railing line
func rim(off: float) -> PackedVector2Array:
	var ring := PackedVector2Array(); for p in q.canal[0]: ring.append(Vector2(p[0],p[1]))
	var best := PackedVector2Array()
	for r in Geometry2D.offset_polygon(ring,-off,Geometry2D.JOIN_MITER): if r.size() > best.size(): best = r
	return best

func open_here(p: Vector2, landside: bool) -> bool:
	for c in q.cross:
		var n := Geometry2D.get_closest_point_to_segment(p,Vector2(c[0],c[1]),Vector2(c[2],c[3]))
		if n.distance_to(p) < c[4]+.5: return true
	return landside and p.x > TOP-.2 and p.x < TOP+1.5

func railing():
	iron.albedo_color = Color("27303a"); iron.roughness = .55
	stone.albedo_color = Color("858a9c"); stone.roughness = .95
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ring := rim(1.62); var pts := []; var t := 0.
	for i in ring.size():
		var a := ring[i]; var b := ring[(i+1)%ring.size()]; var l := a.distance_to(b)
		while t < l: pts.append(a.lerp(b,t/l)); t += 1.9
		t -= l
	for i in pts.size():
		var a: Vector2 = pts[i]; var b: Vector2 = pts[(i+1)%pts.size()]
		if a.distance_to(Vector2(23630.,13150.)) > 170. or a.distance_to(b) > 3.: continue
		var land: bool = a.y > 13150.-(a.x-23600.)*.28-8.
		var ya: float = q.level; var yb: float = q.level
		if open_here(a,land): continue
		var A := Vector3(a.x,ya,a.y); var B := Vector3(b.x,yb,b.y)
		bar(st,A,A+Vector3(0,1.12,0),.055,.055)
		bar(st,A,A+Vector3(0,.10,0),.14,.14)
		if open_here(b,land): bar(st,B,B+Vector3(0,1.12,0),.055,.055); 
		if open_here((a+b)*.5,land): continue
		bar(st,A+Vector3(0,1.12,0),B+Vector3(0,1.12,0),.10,.06)
		for h in [.18,.98]: bar(st,A+Vector3(0,h,0),B+Vector3(0,h,0),.03,.03)
		for k in range(1,14): var p := A.lerp(B,k/14.); bar(st,p+Vector3(0,.18,0),p+Vector3(0,.98,0),.018,.018)
	add(st,iron)

var wall_stone: Material
var wall_tone := Color.WHITE
# The stairs are built of the river wall's own stone: same material, same colour.
func find_wall(o: Node):
	for c in o.get_children():
		if wall_stone: return
		if c is MeshInstance3D and c.mesh is ArrayMesh and c.mesh.get_surface_count():
			var b: AABB = c.global_transform*c.get_aabb()
			if b.position.x < 23600. and b.end.x > 23600. and b.position.z < 13154. and b.end.z > 13154. and b.position.y < 0. and b.end.y > 6.:
				var a: Array = c.mesh.surface_get_arrays(0); var v: PackedVector3Array = a[0]; var idx = a[Mesh.ARRAY_INDEX]
				var n: int = idx.size() if idx != null and idx.size() else v.size()
				for i in range(0,n,3):
					var t := [i,i+1,i+2] if n == v.size() else [idx[i],idx[i+1],idx[i+2]]
					var lo := 1e9; var hi := -1e9; var ok := true; var x0 := 1e9; var x1 := -1e9
					for k in t:
						var p: Vector3 = c.global_transform*v[k]; lo = minf(lo,p.y); hi = maxf(hi,p.y); x0 = minf(x0,p.x); x1 = maxf(x1,p.x)
						if absf(p.z-13154.+(p.x-23600.)*.3) > 1.2: ok = false
					if ok and hi-lo > 2. and x0 < 23608. and x1 > 23592.:
						wall_stone = c.material_override if c.material_override else c.mesh.surface_get_material(0)
						if a[Mesh.ARRAY_COLOR] != null: wall_tone = a[Mesh.ARRAY_COLOR][t[0]]
						print("WALL ",wall_tone," ",wall_stone)
						return
		find_wall(c)

func stairs():
	find_wall(w)
	tone = Color(wall_tone.r*1.4,wall_tone.g*1.38,wall_tone.b*1.36)
	var ring := rim(1.93)
	# direction of the wall at the top of the stairs
	var at0 := Vector2(TOP,13160.); var best := 1e9; var dir := Vector2.RIGHT
	for i in ring.size():
		var a := ring[i]; var b := ring[(i+1)%ring.size()]
		var p := Geometry2D.get_closest_point_to_segment(Vector2(TOP,13162.),a,b)
		if p.distance_to(Vector2(TOP,13162.)) < best: best = p.distance_to(Vector2(TOP,13162.)); at0 = p; dir = (b-a).normalized()
	if dir.x < 0.: dir = -dir
	var out := Vector2(dir.y,-dir.x) # towards the water
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ir := SurfaceTool.new(); ir.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pos := func(s: float, o: float, y: float) -> Vector3: var p: Vector2 = at0+dir*s+out*o; return Vector3(p.x,y,p.y)
	var block := func(s0: float, s1: float, y: float):
		bar(st,pos.call(s0,.70,(y-1.2)*.5),pos.call(s1,.70,(y-1.2)*.5),1.5,y+1.2)
	# three flights of eleven steps with landings, the last landing lies 0.55 m above the water
	var y: float = q.level; var s := 0.
	block.call(-.1,1.5,y); s = 1.5
	var rail := [[-.1,y],[1.5,y]]
	for flight in 3:
		for k in 11:
			y -= .1788; block.call(s,s+.29,y); s += .29
		rail.append([s,y])
		var land := 1.3 if flight < 2 else 2.6
		block.call(s,s+land,y); s += land
		rail.append([s,y])
		lamp(pos.call(s-land*.5,.15,y+.95),"ffbe78",1.4,4.6)
	for k in 5: y -= .1788; block.call(s,s+.29,y); s += .29 # on into the water, for low tide
	for i in rail.size()-2:
		var a: Vector3 = pos.call(rail[i][0],1.36,rail[i][1]); var b: Vector3 = pos.call(rail[i+1][0],1.36,rail[i+1][1])
		bar(ir,a+Vector3(0,1.,0),b+Vector3(0,1.,0),.07,.05); bar(ir,a+Vector3(0,.5,0),b+Vector3(0,.5,0),.03,.03)
		var n := maxi(1,int(a.distance_to(b)/1.2))
		for k in n+1: var p := a.lerp(b,float(k)/n); bar(ir,p,p+Vector3(0,1.,0),.045,.045)
	bar(ir,pos.call(-.1,0.,q.level+1.),pos.call(-.1,1.36,q.level+1.),.07,.05)
	lamp(pos.call(4.,3.2,5.2),"ffb468",1.3,6.5); lamp(pos.call(10.,3.2,3.6),"ffb468",1.3,6.5)
	add(st,wall_stone if wall_stone else stone); add(ir,iron)
	# life ring on the railing beside the opening
	var ringm := TorusMesh.new(); ringm.inner_radius = .20; ringm.outer_radius = .34
	var red := StandardMaterial3D.new(); red.albedo_color = Color("e0603f")
	var o := MeshInstance3D.new(); o.mesh = ringm; o.material_override = red
	o.position = pos.call(-1.1,-.58,q.level+.66); o.basis = Basis(Vector3(dir.x,0,dir.y),Vector3(out.x,0,out.y),Vector3.UP); w.add_child(o)

extends RefCounted
## 深夜食堂街, west stretch: the lamp posts stay. The picture signs, paper lanterns
## and shop windows light the street with them. No house, door or road is moved.
const Rig = preload("res://night/rig.gd")
const NORTH := 10576.; const SOUTH := 10584.
var w
var masks
var icons: Array
var glows := []   # position, colour, strength, width: also used for the wet ground

# x, side, bottom, width, height, pictures, board, strength
const SIGNS := [
	[25025.6,-1,3.3,.95,3.6,"串在签子上的丸子","酒杯","ffb06a",1.35],
	[25035.4,-1,3.6,.7,1.5,"小瓶子","小瓶子","a9e4d6",.75],
	[25045.2,-1,3.1,.62,1.3,"茶壶","茶壶","ffe3b4",1.0],
	[25076.6,-1,3.2,.8,2.4,"三角饭团","酱油瓶","ffeccb",1.25],
	[25085.4,-1,3.2,1.0,3.9,"冒热气的碗","冒热气的碗","ff8a5c",1.35],
	[25024.2,1,3.4,.6,1.2,"五瓣花","五瓣花","ffd3d0",.7],
	[25034.9,1,3.2,.95,2.85,"叉子和盘子","煎蛋","ffe9c2",1.3],
	[25046.4,1,4.4,.7,2.1,"酒杯","酒杯","ff9f7a",1.05],
	[25056.2,1,3.4,.62,1.25,"摇杆","摇杆","9fd3ea",.6],
	[25062.4,1,3.1,.9,2.7,"煎蛋","串在签子上的丸子","ffd488",1.3],
	[25071.9,1,3.5,.6,1.2,"五瓣花","五瓣花","ffd3d0",.7],
	[25084.1,1,3.2,.8,2.4,"杯子","面包","ffdfae",1.15],
]
# boards flat on the wall: x, side, bottom, width, height, picture, board, strength
const FLAT := [
	[25030.3,-1,2.95,4.6,.72,"串在签子上的丸子","ffc489",1.05],
	[25040.6,1,2.95,3.0,.66,"叉子和盘子","fff0d2",1.0],
	[25079.9,-1,2.95,4.4,.62,"三角饭团","fff2da",1.1],
]
# rows of paper lanterns: x0, x1, side, height, colour
const ROWS := [[25025.8,25035.,-1,2.62,"ffb169"],[25035.6,25046.,1,2.62,"ffe2b0"],[25062.2,25070.,1,2.6,"ff9a62"],[25085.6,25094.6,-1,2.6,"ff9a62"]]
# shop windows: x, side, width, colour, strength
const SHOPS := [[25030.3,-1,10.,"ffcf95",2.6],[25039.6,-1,5.2,"e9fff4",1.3],[25079.9,-1,8.,"fff1d8",2.6],[25089.9,-1,9.,"ffc07e",2.4],
	[25028.3,1,9.,"ffe0c8",1.5],[25040.,1,10.,"ffd9a2",2.6],[25051.9,1,6.,"b9dcff",1.0],[25066.,1,8.,"ffc588",2.5],[25077.2,1,9.,"ffe0c8",1.4],[25088.5,1,9.,"ffd9a6",2.3]]

func y(x: float, z: float) -> float: return Rig.ground(w,x,z)
func wall(side: int, x := 0.) -> float:
	if side > 0 and x > 25061.5 and x < 25071.: return 10586.6 # this shop stands further back
	return NORTH if side<0 else SOUTH

class Evening extends "res://town/star.gd".StarLight:
	func at(hour: float) -> Array:
		var c := super.at(hour)
		var t := fposmod(hour,24.)
		var night := smoothstep(18.6,19.8,t)+1.-smoothstep(4.75,6.25,t)
		c[7] *= lerpf(1.,.45,night); c[9] *= lerpf(1.,.62,night)
		return c

func build(world):
	w = world
	Rig.dark(w)
	var was = w.daylight_style
	w.daylight_style = Evening.new()
	w.daylight_style.setup(w.sky,w.district)
	w.daylight_style.panes = was.panes
	icons = JSON.parse_string(FileAccess.get_file_as_string("res://town/star/marks.json")).icons
	for c in w.get_children():
		if c.get("strips") != null:
			masks = c.material.get_shader_parameter("masks")
			for p in c.get_children():
				if p is MeshInstance3D: clear(p)
	var boxes := []
	for k in seen: if seen[k].end.y-seen[k].position.y>.6: boxes.append(AABB(seen[k].position-Vector3(.3,1.15,.8),seen[k].size+Vector3(.6,2.3,1.6)))
	bare(w,boxes)
	more_lamps()
	for s in SIGNS: sign_out(s)
	for s in FLAT: sign_flat(s)
	for r in ROWS: row(r)
	for s in SHOPS:
		var z: float = wall(s[1],s[0])+s[1]*2.2
		for k in [-.25,.25]: light(Vector3(s[0]+k*s[2],y(s[0],wall(s[1],s[0]))+2.5,z),s[3],s[4]*1.0,7.)
		var g := ShaderMaterial.new(); g.shader = load("res://night/shopglow.gdshader")
		var warm: bool = s[3] in ["ffcf95","ffc588","ffc07e"]
		g.set_shader_parameter("tint",Color(s[3]).lerp(Color("ffb35e"),.45 if warm else .12)); g.set_shader_parameter("power",.95 if warm else .55+.12*s[4]); g.set_shader_parameter("paper",warm)
		var pane := QuadMesh.new(); pane.size = Vector2(s[2]-.5,2.75)
		put(pane,Vector3(s[0],y(s[0],wall(s[1],s[0]))+1.42,wall(s[1],s[0])+s[1]*.42),g)
		glows.append([Vector3(s[0],y(s[0],wall(s[1],s[0]))+1.4,wall(s[1],s[0])),Color(s[3]),s[4]*.10,1.6])
	steam(Vector3(25085.4,y(25085.4,NORTH)+7.2,NORTH+.75),"ffb98a")
	steam(Vector3(25030.3,y(25030.3,NORTH)+3.0,NORTH+.5),"ffc79a")
	wet()

# The signs already on these fronts are replaced here, not doubled.
var seen := {}
func clear(o: MeshInstance3D):
	var box := o.get_aabb()
	if box.position.x>25098. or box.end.x<25015. or box.position.z>10588. or box.end.z<10572.: return
	var a: Array = o.mesh.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	for i in range(0,v.size(),3):
		var p := (v[i]+v[i+1]+v[i+2])/3.
		if p.x>25016. and p.x<25095.6 and p.z>10573.6 and p.z<10586.9:
			var cell := "%.1f %.1f"%[p.x,p.z]
			if not seen.has(cell): seen[cell] = AABB(p,Vector3.ZERO)
			seen[cell] = seen[cell].expand(p)
			v[i] = Vector3(p.x,-50.,p.z); v[i+1] = v[i]; v[i+2] = v[i]
	a[Mesh.ARRAY_VERTEX] = v
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a); o.mesh = m

# The west end has no lamp on the map. Copies of the street's own lamp at
# (25068, 10582.7) stand at the places in food_lamps.json.
const MODEL := Vector2(25068.,10582.7)
func more_lamps():
	if OS.has_environment("LAMP4"): return
	var parts := {}
	gather(w,parts)
	var base := y(MODEL.x,MODEL.y)
	print("LAMP ",parts.size())
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://night/food_lamps.json")):
		if p[0] > 25130.: continue
		var off := Vector3(p[0]-MODEL.x,y(p[0],p[1])-base,p[1]-MODEL.y)
		for m in parts:
			var o := MeshInstance3D.new(); o.mesh = parts[m]; o.material_override = m; o.position = off; w.add_child(o)
		for l in w.lamps.duplicate():
			if Vector2(l.x,l.z).distance_to(MODEL) < 1.2: w.lamps.append(l+off)
	w.last = Vector3.INF
func gather(o: Node, parts: Dictionary):
	for c in o.get_children():
		if c is MeshInstance3D and c.mesh is ArrayMesh and c.mesh.get_surface_count():
			var b: AABB = c.global_transform*c.get_aabb()
			if b.position.x < MODEL.x and b.end.x > MODEL.x and b.position.z < MODEL.y and b.end.z > MODEL.y:
				var a: Array = c.mesh.surface_get_arrays(0); var v: PackedVector3Array = a[0]; var idx = a[Mesh.ARRAY_INDEX]
				var many: bool = idx != null and idx.size() > 0
				var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var got := 0
				var ground := y(MODEL.x,MODEL.y)
				for i in range(0,idx.size() if many else v.size(),3):
					var t := [idx[i],idx[i+1],idx[i+2]] if many else [i,i+1,i+2]
					var keep := true; var top := -1e9
					for k in t:
						var p: Vector3 = c.global_transform*v[k]; top = maxf(top,p.y)
						if absf(p.x-MODEL.x) > .7 or absf(p.z-MODEL.y) > .7: keep = false
					if not keep or top < ground+.2: continue
					got += 1
					for k in t:
						if a[Mesh.ARRAY_NORMAL] != null: st.set_normal(c.global_transform.basis*a[Mesh.ARRAY_NORMAL][k])
						if a[Mesh.ARRAY_COLOR] != null: st.set_color(a[Mesh.ARRAY_COLOR][k])
						if a[Mesh.ARRAY_TEX_UV] != null: st.set_uv(a[Mesh.ARRAY_TEX_UV][k])
						if a[Mesh.ARRAY_TEX_UV2] != null: st.set_uv2(a[Mesh.ARRAY_TEX_UV2][k])
						st.add_vertex(c.global_transform*v[k])
				if got: parts[c.material_override if c.material_override else c.mesh.surface_get_material(0)] = st.commit(); print("PART ",c.name," ",got)
		gather(c,parts)

# The dark cases of the replaced signs go too.
func bare(o: Node, boxes: Array):
	for c in o.get_children():
		if c is MeshInstance3D and c.mesh is ArrayMesh and c.visible and c.mesh.get_surface_count():
			var box: AABB = c.global_transform*c.get_aabb()
			var hit := boxes.filter(func(b): return b.intersects(box))
			if hit.size(): strip(c,hit)
		bare(c,boxes)
func strip(c: MeshInstance3D, boxes: Array):
	var m := ArrayMesh.new(); var cut := 0
	for s in c.mesh.get_surface_count():
		var a: Array = c.mesh.surface_get_arrays(s)
		var v: PackedVector3Array = a[0]; var idx = a[Mesh.ARRAY_INDEX]
		var n: int = idx.size() if idx != null else v.size()
		for i in range(0,n,3):
			var t := [i,i+1,i+2] if idx == null else [idx[i],idx[i+1],idx[i+2]]
			for b in boxes:
				if b.has_point(c.global_transform*v[t[0]]) and b.has_point(c.global_transform*v[t[1]]) and b.has_point(c.global_transform*v[t[2]]):
					cut += 1
					if idx == null: v[t[1]] = v[t[0]]; v[t[2]] = v[t[0]]
					else: idx[i+1] = idx[i]; idx[i+2] = idx[i]
					break
		a[0] = v; a[Mesh.ARRAY_INDEX] = idx
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		m.surface_set_material(s,c.mesh.surface_get_material(s))
	if cut: c.mesh = m; print("CUT ",c.name," ",cut)

func light(p: Vector3, c: String, e: float, r: float):
	var l := OmniLight3D.new(); l.position = p; l.light_color = Color(c); l.light_energy = e*1.15; l.omni_range = r; l.omni_attenuation = 1.25
	w.add_child(l)

func plain(c: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_color = Color(c); m.roughness = .8; return m

func put(mesh: Mesh, p: Vector3, m: Material, turn := 0.) -> MeshInstance3D:
	var o := MeshInstance3D.new(); o.mesh = mesh; o.material_override = m; o.position = p; o.rotation.y = turn
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	w.add_child(o); return o

func board(a: String, b: String, c: String, e: float, cells: Vector2) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://night/sign.gdshader")
	m.set_shader_parameter("masks",masks); m.set_shader_parameter("board",Color(c)); m.set_shader_parameter("energy",e*.62)
	m.set_shader_parameter("icon_a",icons.find(a)); m.set_shader_parameter("icon_b",icons.find(b)); m.set_shader_parameter("cells",cells)
	return m

func sign_out(s: Array):
	var z: float = wall(s[1])-s[1]*(.28+s[3]*.5)
	var p := Vector3(s[0],y(s[0],wall(s[1]))+s[2]+s[4]*.5,z)
	var body := BoxMesh.new(); body.size = Vector3(.24,s[4]+.1,s[3]+.1)
	put(body,p,plain("2b2630"))
	var face := QuadMesh.new(); face.size = Vector2(s[3],s[4])
	var m := board(s[5],s[6],s[7],s[8],Vector2(1.,maxf(1.,roundf(s[4]/s[3]))))
	put(face,p+Vector3(.125,0.,0.),m,PI/2.)
	put(face,p-Vector3(.125,0.,0.),m,-PI/2.)
	for k in [-.36,.36]:
		var arm := BoxMesh.new(); arm.size = Vector3(.05,.05,.34)
		put(arm,p+Vector3(0.,k*s[4],s[1]*(s[3]*.5+.14)),plain("2b2630"))
	for d in [-1.,1.]: light(p+Vector3(d*1.1,-.3,-s[1]*.9),s[7],s[8]*.42*sqrt(s[4]/2.5),8.)
	glows.append([p,Color(s[7]),s[8]*.55,s[3]*.55])

func sign_flat(s: Array):
	var p := Vector3(s[0],y(s[0],wall(s[1]))+s[2]+s[4]*.5,wall(s[1])-s[1]*.16)
	var body := BoxMesh.new(); body.size = Vector3(s[3]+.12,s[4]+.12,.2)
	put(body,p,plain("2b2630"))
	var face := QuadMesh.new(); face.size = Vector2(s[3],s[4])
	put(face,p-Vector3(0.,0.,s[1]*.105),board(s[5],s[5],s[6],s[7],Vector2(roundf(s[3]/s[4]/1.5),1.)),0. if s[1]<0 else PI)
	light(p-Vector3(0.,.2,s[1]*.8),s[6],s[7]*.5,6.)
	glows.append([p,Color(s[6]),s[7]*.35,s[3]*.4])

func row(r: Array):
	var n := int((r[1]-r[0])/.92)
	var ball := SphereMesh.new(); ball.radius = .17; ball.height = .40; ball.radial_segments = 14; ball.rings = 8
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color(r[4])*.92
	var cap := CylinderMesh.new(); cap.top_radius = .07; cap.bottom_radius = .07; cap.height = .05
	for i in n+1:
		var x: float = r[0]+i*(r[1]-r[0])/n
		var p := Vector3(x,y(x,wall(r[2],r[0]))+r[3]-.03*sin(i*2.1),wall(r[2],r[0])-r[2]*.55)
		put(ball,p,m); put(cap,p+Vector3(0.,.2,0.),plain("2b2630")); put(cap,p-Vector3(0.,.2,0.),plain("2b2630"))
		if i%3==1:
			light(p+Vector3(0.,-.25,-r[2]*.25),r[4],.42,4.6)
			glows.append([p,Color(r[4]),.28,.35])
	var rod := BoxMesh.new(); rod.size = Vector3(r[1]-r[0]+.4,.03,.03)
	put(rod,Vector3((r[0]+r[1])/2.,y(r[0],wall(r[2],r[0]))+r[3]+.27,wall(r[2],r[0])-r[2]*.55),plain("2b2630"))

func steam(p: Vector3, c: String):
	var m := ShaderMaterial.new(); m.shader = load("res://night/puff.gdshader")
	m.set_shader_parameter("grain",w.grain); m.set_shader_parameter("low_col",Color(c)); m.set_shader_parameter("top_col",Color(c).darkened(.35)); m.set_shader_parameter("density",.34)
	for k in 3:
		var q := QuadMesh.new(); q.size = Vector2(1.3+.3*k,1.5)
		put(q,p+Vector3(.12*k,.55*k,.05*k),m)

func wet():
	var a: Array[Vector4] = []; var b: Array[Vector4] = []
	for g in glows:
		if a.size() == 40: break
		var c: Color = g[1].srgb_to_linear()
		a.append(Vector4(g[0].x,g[0].y,g[0].z,g[3])); b.append(Vector4(c.r,c.g,c.b,g[2]))
	var m := ShaderMaterial.new(); m.shader = load("res://night/wet.gdshader")
	m.set_shader_parameter("count",a.size())
	while a.size()<40: a.append(Vector4.ZERO); b.append(Vector4.ZERO)
	m.set_shader_parameter("spot",a); m.set_shader_parameter("hue",b); m.set_shader_parameter("grain",w.grain); m.set_shader_parameter("power",1.55)
	soak(w,m)

func soak(o: Node, m: Material):
	for c in o.get_children():
		if c is MeshInstance3D and c.mesh and c.mesh.get_surface_count() and c.visible:
			var a = c.material_override if c.material_override else c.mesh.surface_get_material(0)
			if a is ShaderMaterial and a.shader:
				var f: String = a.shader.resource_path.get_file()
				var b: AABB = c.global_transform*c.get_aabb()
				if b.position.x<25060. and b.end.x>25030. and b.position.z<10580. and b.end.z>10579.: print("AT ",c.name," ",f," ",b.position.y," ",b.end.y)
				if f in ["road.gdshader","ground.gdshader"]: c.material_overlay = m
		soak(c,m)

extends RefCounted
## Homes built from their design numbers and one shared kit of parts (town/homes/meshes).
## The place stream calls take() for every archive row on its worker thread. The rows of a
## listed home are left out and the new body goes into the same cell, so walking, shadows,
## far shells and unloading all work as they do for every other house.
## House frame: u to the right seen from the street, y up, v into the house. Origin: front centre, ground floor.
const DIR := "res://town/homes/"
const OAK := Color("7d6146")
const STONE := Color("cdbfa2")
const PLASTER := 0
const RUBBLE := 1
const DRESSED := 2
const IRON := 3
const BRICK := 4
const BOARD := 5
const SLAB := 6
const KERB := 7
const LEAVES := 8
const EAVE := .35      # overhang along the eaves
const VERGE := .18     # and at the gables
const THICK := .10     # roof surface above the wall plate
var homes := {}
var rows := {}
var touch := {}
var gates := PackedVector2Array()
var reach := 0.
var slot := -1
var kit := {}
var paints := {}
var leaf_arrays := {}

func _init():
	var table = JSON.parse_string(FileAccess.get_file_as_string(DIR+"leaf.json"))
	homes = table["homes"]
	for source in table["replace"]:
		rows[source] = {}
		for offset in table["replace"][source]:
			var row = table["replace"][source][offset]
			rows[source][int(offset)] = [str(int(row[0])),row[1]]

	for source in table["touch"]:
		touch[source] = {}
		for offset in table["touch"][source]:touch[source][int(offset)] = table["touch"][source][offset]
	reach = table["reach"]
	for id in homes:gates.append(Vector2(homes[id]["at"][0],homes[id]["at"][2]))

func image(path: String) -> Texture2D:
	return load("res://town/station/textures/"+path+".png")

func paint(key: String, shader: String, values := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(shader)
	for k in values:m.set_shader_parameter(k,values[k])
	paints[key] = m
	return m

## Main thread, before the worker starts.
func reserve(materials: Array):
	slot = materials.size()
	var shop := "res://town/station/shaders/"
	var grain := {"wood":image("wood"),"rock":image("stone")}
	materials.append(paint("wall",DIR+"shaders/wall.gdshader",grain))
	materials.append(paint("tiles",DIR+"shaders/tiles.gdshader",{"rock":grain["rock"]}))
	materials.append(paint("leafy",DIR+"shaders/leafy.gdshader",{"tex":image("leaf_spray")}))
	materials.append(paint("trim",shop+"trim.gdshader",grain))
	materials.append(paint("glass",shop+"glass.gdshader"))
	paint("glow",DIR+"shaders/glow.gdshader")
	paint("soft",shop+"soft.gdshader")
	paint("thin",shop+"soft.gdshader",{"through":.5})
	paint("dark",shop+"dark.gdshader")
	paint("cloth",shop+"curtain.gdshader",{"through":0.,"fill":.40,"gathered":1.,"vent":0.})
	for file in ResourceLoader.list_directory(DIR+"meshes"):
		var name_key := file.get_basename()
		kit[name_key] = load(DIR+"meshes/"+file)
	for k in ["curtain","dark","leaves","flowers"]:kit["window_"+k] = load("res://town/station/meshes/window_"+k+".res")
	for k in ["a","b","c"]:
		for part in ["door_"+k,"door_"+k+"_glass"]:leaf_arrays[part] = kit[part].surface_get_arrays(0)

func covers(source: String, offset: int) -> bool:
	return rows.has(source) and rows[source].has(offset)

## Worker thread. raw = [positions, normals, colours] of the archive row.
func take(source: String, offset: int, raw: Array, meshes: Array, built: Dictionary):
	var row: Array = rows[source][offset]
	var id: String = row[0]
	if not built.has(id):
		built[id] = true
		_house(id,meshes)
	if row[1] == "Stone":_steps(id,raw,meshes)

func dresses(source: String, offset: int) -> bool:
	return touch.has(source) and touch[source].has(offset)

## Hedges get leaves over a dark core, pavements their slabs, kerbs their stones.
## raw keeps the triangles that belong to other gardens.
func dress(source: String, offset: int, raw: Array, meshes: Array):
	var kind: String = touch[source][offset]
	var points: PackedVector3Array = raw[0].to_vector3_array()
	var normals: PackedVector3Array = raw[1].to_vector3_array()
	var colours: PackedColorArray = raw[2].to_color_array()
	var rest := [PackedVector3Array(),PackedVector3Array(),PackedColorArray()]
	var body := Body.new()
	var green := Body.new()
	var origin := Vector3.INF
	var dice := RandomNumberGenerator.new()
	dice.seed = offset
	var home: Dictionary = homes.values()[0]
	var along := Vector3(home["right"][0],0.,home["right"][1]).normalized()
	var square := along.cross(Vector3.UP)
	for i in range(0,points.size(),3):
		var a := points[i]
		var b := points[i+1]
		var c := points[i+2]
		var area := (b-a).cross(c-a).length()*.5
		var middle := Vector2(a.x+b.x+c.x,a.z+b.z+c.z)/3.
		var mine := kind!="Shrubs" or area>.04
		if mine:
			mine = false
			for g in gates:
				if middle.distance_squared_to(g)<reach*reach:
					mine = true
					break
		if not mine:
			for j in range(i,i+3):
				rest[0].append(points[j])
				rest[1].append(normals[j])
				rest[2].append(colours[j])
			continue
		if origin==Vector3.INF:origin = a.floor()
		var n := normals[i]
		if kind=="Shrubs":
			_hedge([a-origin,b-origin,c-origin],n,area,body,green,dice)
			continue
		var stone := kind=="Kerb"
		for j in range(i,i+3):
			var p := points[j]
			var rel := p-Vector3(8900.,0.,7200.)
			var flat := Vector2(rel.dot(along),rel.dot(square))
			if absf(n.y)<.6:flat.y = p.y
			body.corner(p-origin,normals[j],flat,KERB if stone else SLAB,ink("c3b8a4") if stone else ink("cfc3ad"),1.)
	if origin==Vector3.INF:return
	raw[0] = rest[0].to_byte_array()
	raw[1] = rest[1].to_byte_array()
	raw[2] = rest[2].to_byte_array()
	if not body.v.is_empty():meshes.append([body.arrays(),slot,null,origin])
	if not green.v.is_empty():meshes.append([green.arrays(),slot+2,null,origin])

func _hedge(t: Array, n: Vector3, area: float, body: Body, green: Body, dice):
	var low := minf(t[0].y,minf(t[1].y,t[2].y))
	var tall := maxf(.3,maxf(t[0].y,maxf(t[1].y,t[2].y))-low)
	for p in t:body.corner(p-n*.05,n,Vector2(p.x+p.z,p.y) if absf(n.y)<.6 else Vector2(p.x,p.z),LEAVES,Color.WHITE,lerpf(.35,.8,clampf((p.y-low)/tall,0.,1.)))
	if n.y<-.5:return
	var count := area*46.
	var whole := int(count)+(1 if dice.randf()<count-int(count) else 0)
	for i in whole:
		var u: float = sqrt(dice.randf())
		var w: float = dice.randf()
		var p: Vector3 = t[0]*(1.-u)+t[1]*u*(1.-w)+t[2]*u*w
		var high := 1. if n.y>.6 else clampf((p.y-low)/tall,0.,1.)
		spray(green,p-n*dice.randf_range(-.01,.045),n,dice.randf_range(.18,.27)*(1. if n.y<.6 else .72),lerpf(.28,.86,high)*dice.randf_range(.7,1.),dice,.30 if n.y<.6 else .12)

## One spray of leaves standing on a surface with the outward direction n.
static func spray(green: Body, p: Vector3, n: Vector3, size: float, shade: float, dice, lean := .75):
	var wild := Vector3(dice.randf_range(-1.,1.),dice.randf_range(-.5,1.) if n.y<.6 else dice.randf_range(-.4,.5),dice.randf_range(-1.,1.))
	var up := (n*lean+wild*.8).normalized()
	# mostly face on to whoever looks at the hedge, turned a little either way
	var side_ := up.cross(n+wild*.45).normalized()*size*.27
	var soft := (n*.75+Vector3.UP*.30+wild*.30).normalized()
	var cell := Vector2(float(dice.randi()%4)*.25,float(dice.randi()%2)*.5)
	var tone_: float = dice.randf()
	var tint := Color(tone_*tone_*.75,dice.randf()*.6,0.)
	var q := [p-side_,p+side_,p+side_+up*size,p-side_+up*size]
	var at := [cell+Vector2(.005,.495),cell+Vector2(.245,.495),cell+Vector2(.245,.005),cell+Vector2(.005,.005)]
	for k in [0,1,2,0,2,3]:
		green.corner(q[k],soft,at[k],0.,tint,shade*(.75 if k<2 else 1.))
		if k>=2:green.uv2[-1] = Vector2(1.,0.)

# ---------------------------------------------------------------- one house
class Body:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var c := PackedColorArray()
	func corner(p: Vector3, normal: Vector3, at: Vector2, kind: float, ink: Color, shade: float):
		v.append(p);n.append(normal);uv.append(at);uv2.append(Vector2(kind,0.));ink.a = shade;c.append(ink)
	## Convex outline in either order: a face seen from behind would have its normal turned by the renderer
	## and take the sun from the wrong side, so the outline is put in order here.
	func face(points: Array, normal: Vector3, at: Array, kind: float, ink: Color, shades: Array):
		var turned: bool = (points[1]-points[0]).cross(points[2]-points[0]).dot(normal)>0.
		for i in range(1,points.size()-1):
			for k in ([0,i+1,i] if turned else [0,i,i+1]):corner(points[k],normal,at[k],kind,ink,shades[k])
	func box(lo: Vector3, hi: Vector3, kind: float, ink: Color, shade := 1.):
		for axis in 3:
			var a := (axis+1)%3
			var b := (axis+2)%3
			for side in 2:
				var normal := Vector3.ZERO
				normal[axis] = 1. if side else -1.
				var points := []
				var at := []
				for q in [[0,0],[1,0],[1,1],[0,1]]:
					var p := Vector3.ZERO
					p[axis] = hi[axis] if side else lo[axis]
					p[a] = hi[a] if q[0] else lo[a]
					p[b] = hi[b] if q[1] else lo[b]
					points.append(p)
					at.append(Vector2(p.z if axis==0 else p.x,p.y if axis!=1 else p.z))
				face(points,normal,at,kind,ink,[shade,shade,shade,shade])
	func arrays() -> Array:
		var out := []
		out.resize(Mesh.ARRAY_MAX)
		out[Mesh.ARRAY_VERTEX] = v
		out[Mesh.ARRAY_NORMAL] = n
		out[Mesh.ARRAY_TEX_UV] = uv
		out[Mesh.ARRAY_TEX_UV2] = uv2
		out[Mesh.ARRAY_COLOR] = c
		return out

static func ink(hex: String) -> Color:
	return root(Color(hex))
# The station shaders square the vertex colour, so parts and faces carry its root.
static func root(c: Color) -> Color:
	var l := c.srgb_to_linear()
	return Color(sqrt(l.r),sqrt(l.g),sqrt(l.b))

static func frame(h: Dictionary) -> Transform3D:
	var right := Vector3(h["right"][0],0,h["right"][1]).normalized()
	# local z points to the street, so v = -z
	return Transform3D(Basis(right,Vector3.UP,right.cross(Vector3.UP)),Vector3(h["at"][0],h["at"][1],h["at"][2]))

static func p3(u: float, y: float, v: float) -> Vector3:
	return Vector3(u,y,-v)

func _house(id: String, meshes: Array):
	var h: Dictionary = homes[id]
	var at := frame(h)
	var body := Body.new()
	var roof := Body.new()
	var parts := {}        # kit name -> [[Transform3D, Color], ...]
	var dice := RandomNumberGenerator.new()
	dice.seed = int(id)*7919
	var hw: float = h["width"]*.5
	var main := [-hw,0.,hw,float(h["depth"])]
	var wall := ink(h["wall"])
	var tile := ink(h["tile"])
	var low: float = float(h["low"])-.35
	# the main house, then its side blocks
	var volumes := [{"box":main,"eave":float(h["eave"]),"ridge":float(h["ridge"]),"across":h["along"],"hip":float(h["hip"]),"skip":""}]
	for b in h["blocks"]:
		var box: Array = b["box"]
		var skip := "E" if box[2]<=-hw+.02 else ("W" if box[0]>=hw-.02 else ("S" if box[1]>=main[3]-.02 else ""))
		volumes.append({"box":box,"eave":float(b["eave"]),"ridge":float(b["eave"])+float(b["rise"]),"across":b["across"],"hip":0.,"skip":skip})
	for k in volumes.size():
		_walls(h,volumes[k],k,low,wall,body,parts,dice)
		_roof(volumes[k],volumes if k>0 else [],tile,body,roof,parts,dice,low)
	# doors
	var form: String = ["a","b","c"][door_form(id)]
	for d in h["doors"]:
		var s := side(d[0],main)
		var t := on_wall(s,d[1],0.)
		add(parts,"door_frame",t.scaled_local(Vector3(d[2]/1.05,d[3]/2.2,1.)))
		if d[0]!="S":
			var leaf: Transform3D = t*Transform3D(Basis.from_scale(Vector3(d[2]/1.05,d[3]/2.2,1.)),Vector3(-.478*d[2]/1.05,0.,-.09))
			add(parts,"door_c",leaf,ink(h["door"]))
			add(parts,"door_c_glass",leaf)
	var front: float = h["doors"][0][1]
	# the bed of the threshold, from the top step to where the room's own floor begins
	body.box(p3(front-.52,-.16,.45),p3(front+.52,-.012,-.06),DRESSED,ink("cdbfa2"))
	if h["canopy"]>0.:
		var t := Transform3D(Basis(),p3(front,float(h["canopy"])+.10,0.))
		add(parts,"canopy_wood",t)
		add(parts,"canopy_tile",t,tile)
	if not h["lamp"].is_empty():
		var t := Transform3D(Basis(),p3(h["lamp"][0],h["lamp"][1],0.))
		add(parts,"lamp",t)
		add(parts,"lamp_glow",t)
	var green := Body.new()
	for spot in h["pots"]:
		var stand := p3(spot[0],spot[1],-.30)
		add(parts,"pot",Transform3D(Basis().scaled(Vector3.ONE*1.15),stand))
		_ball(green,body,stand+Vector3.UP*.57,.25,dice)
	if h.get("climber"):_climb(h,wall,green,body,dice)
	if not green.v.is_empty():meshes.append([_turn(green,at.basis),slot+2,null,at.origin])
	for c in h["chimneys"]:
		body.box(p3(c[0]-.30,float(h["eave"])-.4,c[1]+.30),p3(c[0]+.30,c[2]-.15,c[1]-.30),BRICK,ink("b98a72"))
		add(parts,"chimney",Transform3D(Basis(),p3(c[0],c[2],c[1])))
	for list in [[body,slot],[roof,slot+1]]:
		meshes.append([_turn(list[0],at.basis),list[1],null,at.origin])
	meshes.append(["homes",at,parts,id,null])

func _ball(green: Body, body: Body, at: Vector3, r: float, dice):
	for i in 6:
		for j in 8:
			var q := []
			for k in [[i,j],[i+1,j],[i+1,j+1],[i,j+1]]:
				var a: float = PI*k[0]/6.
				var b: float = TAU*k[1]/8.
				q.append(at+Vector3(sin(a)*cos(b),cos(a),sin(a)*sin(b))*r*.72)
			body.face(q,(q[0]+q[2]-at*2.).normalized(),[Vector2(0,0),Vector2(0,.15),Vector2(.15,.15),Vector2(.15,0)],LEAVES,Color.WHITE,[.5,.5,.5,.5])
	for i in 190:
		var y := 1.-2.*(i+.5)/190.
		var a := i*2.39996
		var d := Vector3(cos(a)*sqrt(1.-y*y),y,sin(a)*sqrt(1.-y*y))
		spray(green,at+d*r*dice.randf_range(.62,.86),d,dice.randf_range(.12,.18),clampf(.55+.45*y,.25,1.)*dice.randf_range(.8,1.),dice,1.1)

## A climber on the front: one root, branches that keep off the windows and the door.
func _climb(h: Dictionary, _paint: Color, green: Body, body: Body, dice):
	var hw: float = h["width"]*.5
	var keep := []
	for w in h["windows"]:
		if w[0]=="S" and int(w[5])==0:keep.append(Rect2(w[1]-w[3]*.5-(.62 if w[6] else .14),w[2]-(.36 if w[7] else .12),w[3]+(1.24 if w[6] else .28),w[4]+(.48 if w[7] else .26)))
	for d in h["doors"]:
		if d[0]=="S":keep.append(Rect2(d[1]-d[2]*.5-.2,-1.,d[2]+.4,d[3]+1.25))
	var twigs := [[Vector2(float(h["climber"])*(hw-.35),float(h["low"])*.6),Vector2(0.,1.),0,.028]]
	var steps := 0
	while not twigs.is_empty() and steps<900:
		var t: Array = twigs.pop_back()
		var p: Vector2 = t[0]
		var dir: Vector2 = t[1]
		var life := 52 if t[2]==0 else (24 if t[2]==1 else 11)
		for i in life:
			steps += 1
			dir = (dir+Vector2(dice.randf_range(-.35,.35),dice.randf_range(-.12,.24))).normalized()
			var next := p+dir*.14
			var blocked := next.x<-hw+.12 or next.x>hw-.12 or next.y>float(h["eave"])-.35
			for r in keep:
				if r.has_point(next):blocked = true
			if blocked:
				dir = Vector2(-signf(h["climber"])*absf(dir.y)-dir.x*.2,dir.x*.3+.05).normalized()
				next = p+dir*.14
				var still := next.y>float(h["eave"])-.35 or absf(next.x)>hw-.12
				for r in keep:
					if r.has_point(next):still = true
				if still:break
			var wide: float = t[3]*(1.-.6*i/life)
			var s := Vector2(-dir.y,dir.x)*wide
			body.face([p3(p.x-s.x,p.y-s.y,-.03),p3(p.x+s.x,p.y+s.y,-.03),p3(next.x+s.x,next.y+s.y,-.03),p3(next.x-s.x,next.y-s.y,-.03)],Vector3.BACK,[Vector2(),Vector2(),Vector2(),Vector2()],DRESSED,ink("6b5642"),[.8,.8,.8,.8])
			p = next
			if t[2]<2 and i>2 and dice.randf()<(.42 if t[2]==0 else .26):
				twigs.push_front([p,dir.rotated(dice.randf_range(.5,1.25)*(-signf(h["climber"]) if dice.randf()<.72 else signf(h["climber"]))*-1.),t[2]+1,wide*.6])
			if t[2]==0 and i<7:continue
			for k in 20:
				var q := p+Vector2(dice.randfn(0.,.15),dice.randfn(0.,.15))
				var hit := false
				for r in keep:
					if r.grow(-.04).has_point(q):hit = true
				if hit or absf(q.x)>hw or q.y>float(h["eave"])-.2:continue
				var depth: float = dice.randf()
				spray(green,p3(q.x,q.y,-.02-.10*depth),Vector3(0.,.10,1.),dice.randf_range(.15,.23),lerpf(.12,.66,depth*depth),dice,.25)

static func door_form(id: String) -> int:
	return (int(id)*31+int(id)/7)%3

## Bring a body into the world's directions. Its node stands at the house origin.
static func _turn(body: Body, turn: Basis) -> Array:
	var t := Transform3D(turn,Vector3.ZERO)
	body.v = t*body.v
	body.n = t*body.n
	return body.arrays()

static func add(parts: Dictionary, name_key: String, at: Transform3D, tint := Color.WHITE):
	if not parts.has(name_key):parts[name_key] = []
	parts[name_key].append([at,tint])

## A wall of a volume: [origin of its measure, direction along it seen from outside, outward, length from, length to]
## SKIN keeps the wall in front of the floor slabs of the rooms, which end at the surveyed line.
const SKIN := .02
static func side(face: String, box: Array) -> Array:
	match face:
		"S":return [p3(0,0,box[1]-SKIN),Vector3.RIGHT,Vector3.BACK,box[0],box[2],1.]
		"N":return [p3(0,0,box[3]+SKIN),Vector3.LEFT,Vector3.FORWARD,box[0],box[2],-1.]
		"W":return [p3(box[0]-SKIN,0,0),Vector3.BACK,Vector3.LEFT,box[1],box[3],-1.]
	return [p3(box[2]+SKIN,0,0),Vector3.FORWARD,Vector3.RIGHT,box[1],box[3],1.]

## Where a part belongs that is measured along the wall by the design's own coordinate.
static func on_wall(s: Array, along: float, y: float) -> Transform3D:
	return Transform3D(Basis(s[1],Vector3.UP,s[2]),s[0]+s[1]*along*s[5]+Vector3.UP*y)

func _walls(h: Dictionary, vol: Dictionary, number: int, low: float, paint_: Color, body: Body, parts: Dictionary, dice):
	var box: Array = vol["box"]
	var id_style := int(h["at"][0]*10.)
	var style: String = ["l","p","b"][(id_style/3)%3]
	for face in ["S","E","N","W"]:
		if face==vol["skip"]:continue
		var s := side(face,box)
		var from: float = s[3]
		var to: float = s[4]
		var holes := []
		for w in h["windows"]:
			if w[0]!=face or int(w[5])!=number:continue
			holes.append([w[1]-w[3]*.5,w[1]+w[3]*.5,w[2],w[2]+w[4]])
			_window(on_wall(s,w[1],w[2]),w,h,style,parts,dice)
		if number==0:
			for d in h["doors"]:
				if d[0]==face:holes.append([d[1]-d[2]*.5,d[1]+d[2]*.5,0.,d[3]])
		var gabled: bool = vol["hip"]==0. and (face in ["S","N"])!=bool(vol["across"])
		var middle := (from+to)*.5
		var top: float = vol["ridge"] if gabled else vol["eave"]
		var slope: float = (vol["ridge"]-vol["eave"])/((to-from)*.5)
		var xs := [from-.0205,to+.0205,middle]
		var ys := [low,-.02,.35,vol["eave"]-.55,vol["eave"],top]
		for q in holes:
			xs.append_array([q[0],q[1]])
			ys.append_array([q[2],q[3]])
		xs = cuts(xs)
		ys = cuts(ys)
		for i in xs.size()-1:
			for j in ys.size()-1:
				var a: float = xs[i]
				var b: float = xs[i+1]
				var c: float = ys[j]
				var d: float = ys[j+1]
				var open := false
				for q in holes:
					if a>q[0]-.001 and b<q[1]+.001 and c>q[2]-.001 and d<q[3]+.001:open = true
				if open:continue
				var stone := d<=.351
				var out_ := .035 if stone else 0.
				var outline := PackedVector2Array([Vector2(a,c),Vector2(b,c),Vector2(b,d),Vector2(a,d)])
				if gabled and d>vol["eave"]+.001:
					# keep what lies under the two slopes of the gable
					var peak := PackedVector2Array([Vector2(from-.0205,low),Vector2(to+.0205,low),Vector2(to+.0205,vol["eave"]),Vector2(middle,vol["ridge"]),Vector2(from-.0205,vol["eave"])])
					var kept := Geometry2D.intersect_polygons(outline,peak)
					if kept.is_empty():continue
					outline = kept[0]
				var points := []
				var at := []
				var shades := []
				for q in outline:
					# the plinth stands out, so its ends reach further to close the corner
					var x: float = q.x+(signf(q.x-middle)*out_ if q.x<from or q.x>to else 0.)
					points.append(s[0]+s[1]*x*s[5]+Vector3.UP*q.y+s[2]*out_)
					at.append(Vector2(q.x+box[0]*3.+float(number)*7.,q.y-.35))
					var under: float = vol["ridge"]-slope*absf(q.x-middle) if gabled else vol["eave"]
					shades.append(lerpf(.50,1.,clampf((under-q.y)/.55,0.,1.))*lerpf(.72,1.,clampf((q.y-low-.35)/.45,0.,1.)))
				body.face(points,s[2],at,RUBBLE if stone else PLASTER,ink("c6b797") if stone else paint_,shades)
		# the plinth's weathered top edge, broken at the door
		var gaps := []
		for q in holes:
			if q[2]<.1:gaps.append(q)
		var run := from-.07
		for q in gaps+[[to+.07,to+.07]]:
			if q[0]-run>.05:
				var p0: Vector3 = s[0]+s[1]*run*s[5]+Vector3.UP*.35
				var p1: Vector3 = s[0]+s[1]*q[0]*s[5]+Vector3.UP*.35
				body.face([p0,p1,p1+s[2]*.05-Vector3.UP*.025,p0+s[2]*.05-Vector3.UP*.025],(Vector3.UP+s[2]*.4).normalized(),[Vector2(run,0),Vector2(q[0],0),Vector2(q[0],.06),Vector2(run,.06)],DRESSED,ink("d6cab0"),[1.,1.,1.,1.])
				body.face([p0+s[2]*.05-Vector3.UP*.025,p1+s[2]*.05-Vector3.UP*.025,p1+s[2]*.05-Vector3.UP*.075,p0+s[2]*.05-Vector3.UP*.075],s[2],[Vector2(run,.06),Vector2(q[0],.06),Vector2(q[0],.11),Vector2(run,.11)],DRESSED,ink("d6cab0"),[1.,1.,.8,.8])
			run = q[1]

static func cuts(list: Array) -> Array:
	list.sort()
	var out := []
	for x in list:
		if out.is_empty() or x-out.back()>.004:out.append(x)
	return out

func _window(at: Transform3D, w: Array, h: Dictionary, style: String, parts: Dictionary, dice):
	var wide: float = w[3]
	var high: float = w[4]
	var form := "a"
	var size := Vector2(1.,1.45)
	if high<.9:
		form = "e" if wide>.7 else "d"
		size = Vector2(1. if wide>.7 else .6,.75)
	elif high<1.3:
		form = "b"
		size = Vector2(.8,1.15)
	elif wide<.7:
		form = "c"
		size.x = .6
	var fit := at.scaled_local(Vector3(wide/size.x,high/size.y,1.))
	add(parts,"win_"+form,fit)
	add(parts,"win_"+form+"_glass",fit)
	var room := at.scaled_local(Vector3(wide,high/1.45,1.))
	add(parts,"window_dark",room)
	if high>.9:add(parts,"window_curtain",room)
	if w[6]:
		for e in [-1,1]:
			var ang := deg_to_rad(dice.randf_range(2.5,6.5))
			add(parts,"shut_"+style+("L" if e<0 else "R"),at*Transform3D(Basis(Vector3.UP,-ang*e).scaled_local(Vector3(wide,high/1.45,1.)),Vector3(e*(wide*.5+.016),.016,.046)),ink(h["shutter"]))
	if w[7]:
		for part in ["fbox","window_leaves","window_flowers"]:add(parts,part,at)

func _roof(vol: Dictionary, others: Array, tile: Color, body: Body, roof: Body, parts: Dictionary, dice, low: float):
	var box: Array = vol["box"]
	var across: bool = vol["across"]          # ridge runs along u
	# r = along the ridge, s = square to it
	var r0: float = box[0] if across else box[1]
	var r1: float = box[2] if across else box[3]
	var s0: float = box[1] if across else box[0]
	var s1: float = box[3] if across else box[2]
	var mid := (s0+s1)*.5
	var half := (s1-s0)*.5
	var rise: float = vol["ridge"]-vol["eave"]
	var tan_: float = rise/half
	var hip: float = vol["hip"]
	var skip: String = vol["skip"]
	var lost_low := (skip=="W") if across else (skip=="S")       # an end that leans on the main house
	var lost_high := (skip=="E") if across else (skip=="N")
	var end_out := EAVE*tan_*hip/rise if hip>0. else VERGE
	var a := r0-(0. if lost_low else end_out)
	var b := r1+(0. if lost_high else end_out)
	var put := func(r: float, s: float, y: float) -> Vector3:
		return p3(r,y,s) if across else p3(s,y,r)
	var up_top: float = vol["ridge"]+THICK
	var eave_y: float = vol["eave"]-EAVE*tan_+THICK
	for e in [-1.,1.]:
		var closed := (skip==("S" if e<0 else "N")) if across else (skip==("W" if e<0 else "E"))
		var reach := 0. if closed else EAVE
		var foot_s: float = mid+e*(half+reach)
		var foot_y: float = vol["eave"]-reach*tan_+THICK
		var length := Vector2(half+reach,up_top-foot_y).length()
		var outward: Vector3 = (put.call(0.,e,0.)-put.call(0.,0.,0.)).normalized()
		var normal := (outward*tan_+Vector3.UP).normalized()
		var outline := [[a,foot_s,foot_y,0.],[b,foot_s,foot_y,0.],[r1-hip if hip>0. else b,mid,up_top,length],[r0+hip if hip>0. else a,mid,up_top,length]]
		_slope(outline,put,normal,tile,roof,body)
		if not closed:_eave(put.call(a,foot_s,foot_y),put.call(b,foot_s,foot_y),outward,normal,tile,parts,dice,vol,low)
		if hip==0.:
			for g in [[a,-1.,lost_low],[b,1.,lost_high]]:
				if g[2]:continue
				var end_dir: Vector3 = (put.call(1.,0.,0.)-put.call(0.,0.,0.))*g[1]
				_verge(put.call(g[0],foot_s,foot_y),put.call(g[0],mid,up_top),end_dir,normal,tile,roof,body)
	if hip>0.:
		var tan_end: float = rise/hip
		var length := Vector2(hip+end_out,up_top-eave_y).length()
		for e in [-1.,1.]:
			var foot := a if e<0 else b
			var outward: Vector3 = (put.call(e,0.,0.)-put.call(0.,0.,0.)).normalized()
			var normal := (outward*tan_end+Vector3.UP).normalized()
			var apex := r0+hip if e<0 else r1-hip
			_slope([[foot,mid-half-EAVE,eave_y,0.],[foot,mid+half+EAVE,eave_y,0.],[apex,mid,up_top,length]],put,normal,tile,roof,body)
			_eave(put.call(foot,mid-half-EAVE,eave_y),put.call(foot,mid+half+EAVE,eave_y),outward,normal,tile,parts,dice,vol,low)
			for q in [-1.,1.]:_caps(put.call(foot,mid+q*(half+EAVE),eave_y),put.call(apex,mid,up_top),tile,parts,dice)
	_caps(put.call(r0+hip if hip>0. else a,mid,up_top),put.call(r1-hip if hip>0. else b,mid,up_top),tile,parts,dice)

func _slope(outline: Array, put: Callable, normal: Vector3, tile: Color, roof: Body, body: Body):
	var points := []
	var under := []
	var at := []
	for q in outline:
		var p: Vector3 = put.call(q[0],q[1],q[2])
		points.append(p)
		under.append(p-normal*.10)
	var along: Vector3 = (points[1]-points[0]).normalized()
	for i in outline.size():at.append(Vector2((points[i]-points[0]).dot(along)+outline[0][0],outline[i][3]))
	roof.face(points,normal,at,0.,tile,[1.,1.,1.,1.])
	body.face(under,-normal,at,BOARD,root(OAK),[.62,.62,.35,.35])

## Everything that hangs along one eave: first course of tiles, rafter ends, gutter and rain pipe.
func _eave(p0: Vector3, p1: Vector3, outward: Vector3, normal: Vector3, tile: Color, parts: Dictionary, dice, vol: Dictionary, low: float):
	var along := (p1-p0).normalized()
	if along.cross(normal).dot(outward)<0.:
		var swap := p0
		p0 = p1
		p1 = swap
		along = -along
	var length := p0.distance_to(p1)
	var turn := Basis(along,normal,along.cross(normal))
	var count := maxi(1,roundi(length/1.08))
	for i in count:
		add(parts,"eave_tile",Transform3D(turn.scaled_local(Vector3(length/count/1.08,1.,1.)),p0+along*length*(i+.5)/count),tone(tile,dice,.035))
	var level := Basis(along,Vector3.UP,along.cross(Vector3.UP))
	var beams := maxi(2,roundi((length-.5)/.62))
	for i in beams+1:
		var foot: Vector3 = p0+along*(.25+(length-.5)*i/beams)-normal*.10-turn.z*.36
		add(parts,"rafter",Transform3D(turn,foot))
	var pieces := maxi(1,roundi(length))
	var hang := p0+outward*.065-Vector3.UP*.045
	for i in pieces:
		add(parts,"gutter",Transform3D(level.scaled_local(Vector3(length/pieces,1.,1.)),hang+along*length*(i+.5)/pieces))
	# one pipe near the end that is further from the front door
	var corner := hang+along*(length-.62)-Vector3.UP*.05
	add(parts,"pipe_head",Transform3D(level,corner))
	var top := corner-Vector3.UP*.44-outward*.25
	var drop := top.y-low-.05
	add(parts,"pipe",Transform3D(level.scaled_local(Vector3(1.,drop,1.)),top-Vector3.UP*drop))
	for y in [.5,2.2,4.1]:
		if y<top.y-.2:add(parts,"pipe_clip",Transform3D(level,Vector3(top.x,y,top.z)))

static func tone(c: Color, dice, by: float) -> Color:
	var k: float = 1.+dice.randf_range(-by,by)
	return Color(c.r*k,c.g*k,c.b*k)

func _caps(p0: Vector3, p1: Vector3, tile: Color, parts: Dictionary, dice):
	var length := p0.distance_to(p1)
	if length<.2:return
	var along := (p1-p0)/length
	var across := Vector3.UP.cross(along).normalized()
	var turn := Basis(along,along.cross(-across).normalized(),across)
	if turn.y.y<0.:turn = Basis(along,-turn.y,-across)
	var count := maxi(1,roundi(length/.36))
	for i in count:
		add(parts,"ridge_tile",Transform3D(turn.scaled_local(Vector3(length/count/.36,1.,1.)),p0+along*length*(i+.5)/count+turn.y*.02),tone(tile,dice,.05))

## The sloping edge at a gable: tile ends over a board.
func _verge(p0: Vector3, p1: Vector3, out_: Vector3, normal: Vector3, tile: Color, roof: Body, body: Body):
	var length := p0.distance_to(p1)
	var lift := normal*.022
	var at := [Vector2(0,0),Vector2(length,0),Vector2(length,.06),Vector2(0,.06)]
	roof.face([p0+lift,p1+lift,p1-normal*.05,p0-normal*.05],out_,at,0.,tile.darkened(.10),[1.,1.,.85,.85])
	var edge := out_*.028
	var a := [p0-normal*.045+edge,p1-normal*.045+edge,p1-normal*.215+edge,p0-normal*.215+edge]
	var wide := [Vector2(0,0),Vector2(length,0),Vector2(length,.115),Vector2(0,.115)]
	body.face(a,out_,wide,BOARD,root(OAK),[.8,.8,1.,1.])
	body.face([a[0],a[1],a[1]-edge*2.,a[0]-edge*2.],normal,wide,BOARD,root(OAK),[1.,1.,1.,1.])
	body.face([a[3],a[2],a[2]-edge*2.,a[3]-edge*2.],-normal,wide,BOARD,root(OAK),[.7,.7,.6,.6])
	body.face([a[2]-edge*2.,a[3]-edge*2.,a[0]-edge*2.,a[1]-edge*2.],-out_,wide,BOARD,root(OAK),[.5,.5,.5,.5])

## The surveyed front steps and hand rails stay, in the new stone.
func _steps(id: String, raw: Array, meshes: Array):
	var h: Dictionary = homes[id]
	var at := frame(h)
	var back := at.affine_inverse()
	var points: PackedVector3Array = raw[0].to_vector3_array()
	var normals: PackedVector3Array = raw[1].to_vector3_array()
	var colours: PackedColorArray = raw[2].to_color_array()
	var body := Body.new()
	var door: float = h["doors"][0][1]
	for i in range(0,points.size(),3):
		var q := [back*points[i],back*points[i+1],back*points[i+2]]
		var far := maxf(q[0].z,maxf(q[1].z,q[2].z))
		var near := minf(q[0].z,minf(q[1].z,q[2].z))
		var high := maxf(q[0].y,maxf(q[1].y,q[2].y))
		if far<.12 or near<-.05 or high>1.25 or absf(q[0].x-door)>2.2:continue
		if high>.3 and far<.2:continue
		var metal := colours[i].g>colours[i].r or colours[i].g<.45
		var n: Vector3 = back.basis*normals[i]
		for p in q:
			var uv := Vector2(p.x,p.z) if absf(n.y)>.7 else (Vector2(p.x,p.y) if absf(n.z)>.7 else Vector2(p.z,p.y))
			body.corner(p,n,uv,IRON if metal else DRESSED,ink("4b4a50") if metal else ink("cdbfa2"),1. if absf(n.y)>.7 or metal else .82)
	if not body.v.is_empty():meshes.append([_turn(body,at.basis),slot,null,at.origin])

## The moving front door, authored about its hinge like every other leaf.
func leaf(gate: Array) -> Array:
	var id := str(gate[0])
	var h: Dictionary = homes[id]
	var name_key: String = "door_"+["a","b","c"][door_form(id)]
	var turn := frame(h).basis
	var out := []
	for k in 2:
		var source: Array = leaf_arrays[name_key+("" if k==0 else "_glass")]
		var data := source.duplicate()
		data[Mesh.ARRAY_VERTEX] = Transform3D(turn,Vector3.ZERO)*(source[Mesh.ARRAY_VERTEX] as PackedVector3Array)
		data[Mesh.ARRAY_NORMAL] = Transform3D(turn,Vector3.ZERO)*(source[Mesh.ARRAY_NORMAL] as PackedVector3Array)
		if k==0:
			var tint := ink(h["door"])
			var c: PackedColorArray = source[Mesh.ARRAY_COLOR].duplicate()
			for i in c.size():c[i] = Color(c[i].r*tint.r,c[i].g*tint.g,c[i].b*tint.b,c[i].a)
			data[Mesh.ARRAY_COLOR] = c
		out.append([data,slot+3+k])
	return out

# ---------------------------------------------------------------- main thread
const NEAR := {"fbox":70.,"window_leaves":70.,"window_flowers":70.,"rafter":60.,"pipe_clip":45.,"window_curtain":80.,"lamp":90.}
const FINISH := {"window_dark":"dark","window_curtain":"cloth","window_leaves":"soft","window_flowers":"thin","lamp_glow":"glow"}
func mount(parent: Node3D, item: Array, quality):
	var node := Node3D.new()
	node.name = "Home_"+item[3]
	node.transform = item[1]
	parent.add_child(node)
	for key in item[2]:
		if not kit.has(key):
			push_error("homes kit has no "+key)
			continue
		var list: Array = item[2][key]
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_colors = true
		many.mesh = kit[key]
		many.instance_count = list.size()
		for i in list.size():
			many.set_instance_transform(i,list[i][0])
			many.set_instance_color(i,list[i][1])
		var shown := MultiMeshInstance3D.new()
		shown.name = key
		shown.multimesh = many
		shown.material_override = paints["glass" if key.ends_with("_glass") else FINISH.get(key,"trim")]
		if key.ends_with("_glass") or key in ["window_dark","window_curtain","lamp_glow"]:shown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if NEAR.has(key):quality.distance(shown,"scenery",0.,NEAR[key],4.)
		node.add_child(shown)

const NOON_AIR := Vector3(.188,.267,.657)
const NOON_SUN := 2.55
var suns := []
var seen := Vector3(-1,-1,-1)
var seen_sun := -1.
## The same reading of sun and air as town/station/street.gd.
func daylight(host: Node3D, cam: Camera3D):
	var e: Environment = cam.environment if cam.environment else host.get_world_3d().environment
	if e==null:return
	if suns.is_empty() or not is_instance_valid(suns[0]):suns = host.get_tree().root.find_children("*","DirectionalLight3D",true,false)
	var air := StationStreet.bright(e.ambient_light_color,e.ambient_light_energy)
	var s := Vector3.ZERO
	for l in suns:
		if is_instance_valid(l) and l.visible:s += StationStreet.bright(l.light_color,l.light_energy)
	var lum := s.dot(Vector3(.3,.6,.1))
	if air.distance_to(seen)<.002 and absf(lum-seen_sun)<.004:return
	seen = air
	seen_sun = lum
	var a := (air/NOON_AIR).clamp(Vector3.ZERO,Vector3.ONE*1.3)
	var k := clampf(lum/NOON_SUN,0.,1.)
	var sky := a*.45+Vector3.ONE*.55*k
	var ground := a*.35+(s/maxf(lum,.001)).lerp(Vector3.ONE,.4)*.65*k
	var dusk := 1.-smoothstep(.22,.62,sky.dot(Vector3(.3,.6,.1)))
	for m in paints.values():
		m.set_shader_parameter("day_sky",sky)
		m.set_shader_parameter("day_ground",ground)
		m.set_shader_parameter("evening",dusk)

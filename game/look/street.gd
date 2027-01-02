extends RefCounted
## 码头路三巷, dressed. Lane frame: s metres down from the top, r metres to the
## right when walking down, y above the paving. No house or road is moved.
var w                      # district
const O := Vector2(6796.5,11562.9)
const D := Vector2(-.9120,.4102)
var R := Vector2(-D.y,D.x)
const LINE := [[0.,8.0],[9.3,7.1],[18.6,6.1],[27.9,5.14],[37.2,4.23],[46.5,3.3],[55.8,2.65],[56.6,2.5],[65.1,2.5]]
var rng := RandomNumberGenerator.new()
var parts := {}
const Grove = preload("res://look/grove.gd")
var leaves: SurfaceTool
var bulbs := []

func ground(s: float, r: float) -> float:
	var y: float = LINE[-1][1]
	if s <= 0.: y = 8.0
	else:
		for i in LINE.size()-1:
			if s <= LINE[i+1][0]:
				y = lerpf(LINE[i][1],LINE[i+1][1],(s-LINE[i][0])/(LINE[i+1][0]-LINE[i][0])); break
	if absf(r) > 3.75:
		var p := O+D*s+R*r
		var i := int(p.x-w.info.origin[0]); var j := int(p.y-w.info.origin[1])
		return w.height_samples[j*(int(w.info.size[0])+1)+i]
	return y+(.12 if absf(r) > 1.7 else 0.)

func P(s: float, r: float, y := 0.) -> Vector3:
	var p := O+D*s+R*r
	return Vector3(p.x,ground(s,r)+y,p.y)

func dir(s: float, r: float) -> Vector3:
	var p := D*s+R*r
	return Vector3(p.x,0.,p.y)

func tri(key: String, a: Vector3, b: Vector3, c: Vector3, n: Vector3, col: Color):
	if not parts.has(key): parts[key] = [PackedVector3Array(),PackedVector3Array(),PackedColorArray()]
	var area := (c-a).cross(b-a)
	if area.length_squared() < 1.0e-15: return # Lathe caps share one vertex.
	if area.dot(n) < 0.:
		var t := b; b = c; c = t
	for v in [a,b,c]:
		parts[key][0].append(v); parts[key][1].append(n); parts[key][2].append(col)

func box(key: String, at: Vector3, x: Vector3, y: Vector3, z: Vector3, col: Color):
	# at = centre, x y z = half axes
	for f in [[x,y,z],[y,z,x],[z,x,y]]:
		for g in [1.,-1.]:
			var c: Vector3 = at+f[0]*g
			var n: Vector3 = f[0].normalized()*g
			tri(key,c-f[1]-f[2],c+f[1]-f[2],c+f[1]+f[2],n,col)
			tri(key,c-f[1]-f[2],c+f[1]+f[2],c-f[1]+f[2],n,col)

func tube(key: String, a: Vector3, b: Vector3, r0: float, r1: float, col: Color, n := 7):
	var ax := (b-a).normalized()
	var u := ax.cross(Vector3.RIGHT if absf(ax.x) < .8 else Vector3.UP).normalized()
	for i in n:
		var p := u.rotated(ax,TAU*i/n); var q := u.rotated(ax,TAU*(i+1)/n)
		var m := (p+q).normalized()
		tri(key,a+p*r0,a+q*r0,b+q*r1,m,col); tri(key,a+p*r0,b+q*r1,b+p*r1,m,col)

func lathe(key: String, at: Vector3, prof: Array, col: Color, n := 12, squash := Vector3.ONE):
	for i in prof.size()-1:
		for j in n:
			var a := TAU*j/n; var b := TAU*(j+1)/n; var m := (a+b)*.5
			var p0 := at+Vector3(cos(a)*prof[i][0],prof[i][1],sin(a)*prof[i][0])*squash
			var p1 := at+Vector3(cos(b)*prof[i][0],prof[i][1],sin(b)*prof[i][0])*squash
			var q0 := at+Vector3(cos(a)*prof[i+1][0],prof[i+1][1],sin(a)*prof[i+1][0])*squash
			var q1 := at+Vector3(cos(b)*prof[i+1][0],prof[i+1][1],sin(b)*prof[i+1][0])*squash
			var dy: float = prof[i+1][1]-prof[i][1]; var dr: float = prof[i+1][0]-prof[i][0]
			var nn := Vector3(cos(m)*dy,-dr,sin(m)*dy).normalized()
			tri(key,p0,p1,q1,nn,col); tri(key,p0,q1,q0,nn,col)

func ball(key: String, at: Vector3, rad: Vector3, col: Color, n := 12):
	var pr := []
	for i in n/2+1:
		var a := PI*i/(n/2)
		pr.append([sin(a),-cos(a)])
	lathe(key,at,pr,col,n,rad)

const GREEN := ["3f6b35","5f8d3a","8bb045","b9cf58"]
const PINK := ["9a4468","c25f86","e08fae","f3c3d3"]
const WHITE := ["c9d2df","e9ebf2","fffaf4","ffffff"]
const LEMON := ["d99a24","f0bb35","fbd65a","ffe88c"]
const LAV := ["6a62b4","8a80d2","aba3ea","cbc5f7"]

func puff(at: Vector3, rad: Vector3, count: int, half: float, tones: Array, flower: Array = [], share := .0, up := Vector3.UP):
	count = int(count*1.9); half *= .62
	for i in count:
		var y := 1.-1.8*(i+.5)/count
		var q := sqrt(maxf(0.,1.-y*y)); var a := 2.39996*i+at.x*7.
		var d := Vector3(cos(a)*q,y,sin(a)*q)
		var p := at+d*rad*rng.randf_range(.7,1.06)
		var t := clampf(1.5+d.dot(up)*1.4+rng.randf_range(-.7,.7),0.,3.)
		var set: Array = flower if rng.randf() < share else tones
		var c := Color(set[int(t)])
		c.a = clampf(.62+.38*d.y,.2,1.)
		Grove.card(leaves,p,(d+up*.35).normalized(),half*rng.randf_range(.7,1.15),rng.randf()*TAU,c)

func pot(at: Vector3, size: float, clay: String, tones: Array, share: float, tall := 1.):
	lathe("Props",at,[[.0,.0],[.62*size,.0],[.86*size,1.05*size],[1.0*size,1.07*size],[1.0*size,1.3*size],[.86*size,1.3*size],[.8*size,1.12*size],[0.,1.12*size]],Color(clay))
	puff(at+Vector3.UP*(1.35*size+.45*size*tall),Vector3(1.25,1.05*tall,1.25)*size,int(46*tall),.52*size,GREEN,tones,share)

func wall(s0: float, s1: float, r: float, h: float, bloom: Array, share: float, lush: float):
	var n := int(ceil((s1-s0)/2.))
	for i in n:
		var a := lerpf(s0,s1,i/float(n)); var b := lerpf(s0,s1,(i+1)/float(n))
		var lo := minf(P(a,r).y,P(b,r).y)-.5
		var p := P(a,r); var q := P(b,r)
		var mid := (p+q)*.5
		var top := (P(a,signf(r)*3.7).y+P(b,signf(r)*3.7).y)*.5+h
		var half := (dir(b-a,0.))*.5
		box("Stone",Vector3(mid.x,(lo+top)*.5,mid.z),half,Vector3.UP*(top-lo)*.5,dir(0.,.17),Color("cdbf9f"))
		box("Walls",Vector3(mid.x,top+.045,mid.z),half*1.004,Vector3.UP*.05,dir(0.,.235),Color("efe3c8"))
		var m := int(2.*lush*rng.randf_range(.5,1.4)+.4)
		for k in m:
			var t := rng.randf_range(.12,.88)
			var at := p.lerp(q,t); at.y = top+rng.randf_range(-.05,.28)
			puff(at+dir(0.,rng.randf_range(.0,.42)*signf(r)),Vector3(rng.randf_range(.45,.85),rng.randf_range(.30,.5),.42),40,.23,GREEN,bloom,share)
			if rng.randf() < .55:
				puff(at+dir(0.,-.20*signf(r))-Vector3.UP*.34,Vector3(.36,.42,.16),22,.19,GREEN,bloom,share)

func climber(s: float, r: float, up_to: float, side: Vector3, wide: float, bloom: Array):
	# One woody stem straight up the corner; young shoots reach along the wall.
	var foot := P(s,r)
	var last := foot
	var n := 12
	for i in n:
		var t := (i+1)/float(n)
		var at := foot+Vector3.UP*up_to*t+side*(.12*sin(t*6.)+.10)
		tube("Timber",last,at,.055*(1.1-t*.7),.055*(1.-t*.7),Color("6b4c3a"),6)
		last = at
		var reach := wide*(.22+.78*pow(sin(clampf(t*1.12,0.,1.)*PI*.62),1.6))*(1.-.35*smoothstep(.86,1.,t))
		for k in 2+int(reach*5.):
			var u := rng.randf()
			var q := at+side*(reach*u-.1)+Vector3.UP*rng.randf_range(-.34,.34)
			puff(q,Vector3(.30,.30,.30)*rng.randf_range(.75,1.25)*(1.15-.5*u),30,.20,GREEN,bloom,.18+.42*smoothstep(.1,.6,t)*rng.randf_range(.4,1.2))

func line_of_washing(a: Vector3, b: Vector3, sag: float, cloths: Array):
	var n := 22
	var pt := func(t: float) -> Vector3: return a.lerp(b,t)-Vector3.UP*sag*4.*t*(1.-t)
	for i in n: tube("Iron",pt.call(i/float(n)),pt.call((i+1)/float(n)),.011,.011,Color("4a4a50"),4)
	var along := (b-a).normalized()
	for c in cloths:
		var at: Vector3 = pt.call(c[0]); var hw: float = c[1]*.5; var h: float = c[2]
		var nrm := along.cross(Vector3.UP).normalized()
		var cols := 6; var rows := 6
		var f := func(i: int,j: int) -> Vector3:
			var u: float = i/float(cols)*2.-1.; var v: float = j/float(rows)
			return at+along*u*hw*(1.-.05*v)-Vector3.UP*(v*h)+nrm*(.09*sin(u*4.+c[0]*20.)*v+.15*v*v)
		for i in cols: for j in rows:
			var p0: Vector3 = f.call(i,j); var p1: Vector3 = f.call(i+1,j); var p2: Vector3 = f.call(i+1,j+1); var p3: Vector3 = f.call(i,j+1)
			var m := nrm
			tri("Props",p0,p1,p2,m,Color(c[3])); tri("Props",p0,p2,p3,m,Color(c[3]))

func lights_on_wire(a: Vector3, b: Vector3, sag: float, n: int):
	for i in 24:
		var t := i/24.; var u := (i+1)/24.
		tube("Iron",a.lerp(b,t)-Vector3.UP*sag*4.*t*(1.-t),a.lerp(b,u)-Vector3.UP*sag*4.*u*(1.-u),.012,.012,Color("3b3a40"),4)
	for i in n:
		var t := (i+.5)/n
		var at := a.lerp(b,t)-Vector3.UP*(sag*4.*t*(1.-t)+.10)
		tube("Iron",at+Vector3.UP*.10,at+Vector3.UP*.04,.022,.028,Color("3b3a40"),6)
		ball("PorchLight",at,Vector3(.055,.07,.055),Color("fff0cf"),8)
		if i%3 == 1: bulbs.append([at-Vector3.UP*.1,1.1,5.5])

func lantern(at: Vector3, out: Vector3):
	tube("Iron",at,at+out*.55,.022,.022,Color("33353c"),6)
	tube("Iron",at-Vector3.UP*.38,at+out*.42,.016,.016,Color("33353c"),6)
	var c := at+out*.55-Vector3.UP*.34
	lathe("Iron",c+Vector3.UP*.2,[[.17,.0],[.05,.13],[.02,.16]],Color("33353c"),6)
	lathe("PorchLight",c-Vector3.UP*.12,[[.08,.0],[.125,.32]],Color("ffeabf"),6)
	lathe("Iron",c-Vector3.UP*.15,[[.0,-.02],[.09,.0],[.09,.03]],Color("33353c"),6)
	bulbs.append([c+out*.22,3.2,9.])

func crate(at: Vector3, turn: float, col: String):
	var x := Vector3(cos(turn),0,sin(turn)); var z := Vector3(-sin(turn),0,cos(turn))
	for i in 3:
		var y := .07+i*.12
		for g in [1.,-1.]:
			box("Timber",at+Vector3.UP*y+z*.2*g,x*.3,Vector3.UP*.045,z*.012,Color(col))
			box("Timber",at+Vector3.UP*y+x*.3*g,x*.012,Vector3.UP*.045,z*.2,Color(col))
	box("Timber",at+Vector3.UP*.03,x*.29,Vector3.UP*.015,z*.19,Color(col).darkened(.2))

func bench(at: Vector3, x: Vector3, z: Vector3, col: String):
	for i in 3: box("Timber",at+Vector3.UP*.45+z*(-.14+.14*i),x*.75,Vector3.UP*.02,z*.06,Color(col))
	for i in 2: box("Timber",at+Vector3.UP*(.66+.17*i)-z*.24,x*.75,Vector3.UP*.06,z*.018,Color(col))
	for g in [-.62,.62]:
		box("Timber",at+Vector3.UP*.22+x*g+z*.12,x*.03,Vector3.UP*.22,z*.03,Color(col).darkened(.15))
		box("Timber",at+Vector3.UP*.45+x*g-z*.22,x*.03,Vector3.UP*.45,z*.03,Color(col).darkened(.15))

func bicycle(at: Vector3, x: Vector3, lean: Vector3, col: String):
	var up := (Vector3.UP+lean*.16).normalized()
	var hub := [at+up*.33-x*.52,at+up*.33+x*.52]
	for h in hub:
		for i in 20:
			var a := TAU*i/20; var b := TAU*(i+1)/20
			tube("Iron",h+(x*cos(a)+up*sin(a))*.32,h+(x*cos(b)+up*sin(b))*.32,.018,.018,Color("2f3036"),5)
			if i%4 == 0: tube("Iron",h,h+(x*cos(a)+up*sin(a))*.32,.004,.004,Color("b9bcc4"),3)
	var crank: Vector3 = at+up*.30-x*.06; var seat: Vector3 = at+up*.80-x*.2; var head: Vector3 = at+up*.82+x*.33
	for e in [[hub[0],crank],[crank,seat],[seat,head],[crank,head],[hub[0],seat],[head,hub[1]],[head,head+up*.15-x*.03]]:
		tube("Paint",e[0],e[1],.017,.017,Color(col),6)
	var side := x.cross(up).normalized()
	tube("Iron",head+up*.15-side*.25,head+up*.15+side*.25,.013,.013,Color("8b8f99"),6)
	ball("Timber",seat+up*.05,Vector3(.11,.035,.11),Color("5a3b2c"),8)
	crate(at+up*.62+x*.62,atan2(x.z,x.x),"b98a55")

func gull(at: Vector3, x: Vector3, bank: float, span: float):
	var z := x.cross(Vector3.UP).normalized().rotated(x.normalized(),bank)
	for g in [-1.,1.]:
		var a := at+x*.12; var b := at-x*.12
		var e: Vector3 = at+z*g*span*.45+Vector3.UP*.16*span; var t: Vector3 = at+z*g*span-x*.10+Vector3.UP*.04
		tri("Props",a,b,e,Vector3.UP,Color("ffffff")); tri("Props",e+x*.07,b,t,Vector3.UP,Color("e6ebf5"))
	ball("Props",at,Vector3(.09,.08,.09)+x.abs()*.17,Color("ffffff"),6)

func clear_fence():
	# The garden wall takes the line of the old rail fence between s = -1 and 27.
	for o in w.get_children():
		if not o is MeshInstance3D or not (o.mesh is ArrayMesh): continue
		if not o.material_override in [w.mats.get("Timber"),w.mats.get("Props")]: continue
		if not o.mesh.get_aabb().intersects(AABB(Vector3(6770.,-5.,11560.),Vector3(30.,30.,22.))): continue
		var a = o.mesh.surface_get_arrays(0)
		var v: PackedVector3Array = a[0]
		var idx = a[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		var total: int = v.size() if idx == null else idx.size()
		for i in range(0,total,3):
			var i0: int = i if idx == null else idx[i]
			var q := Vector2(v[i0].x,v[i0].z)-O
			var s := q.dot(D); var r := q.dot(R)
			if s > -1.5 and s < 27.4 and r < (-3.2 if s < 4.6 else -2.4) and r > -5.2 and not (s > 11. and s < 12.4) and not (s > 17.5 and s < 18.9) and v[i0].y < ground(s,-3.)+1.7: continue
			for k in 3: keep.append(i+k if idx == null else idx[i+k])
		if keep.size() == total: continue
		a[Mesh.ARRAY_INDEX] = keep
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		o.mesh = m

func fluff():
	# Leaf cards over the plain hedges and shrubs near the lane.
	for o in w.get_children():
		if not o is MeshInstance3D or not (o.mesh is ArrayMesh): continue
		if o.material_override == null or not o.material_override in [w.mats.get("Shrubs"),w.mats.get("Vegetation")]: continue
		var a = o.mesh.surface_get_arrays(0)
		var v: PackedVector3Array = a[0]; var idx = a[Mesh.ARRAY_INDEX]
		var total: int = v.size() if idx == null else idx.size()
		for i in range(0,total,3):
			var p: Vector3 = v[i if idx == null else idx[i]]
			var q := Vector2(p.x,p.z)-O
			if q.length_squared() > 3000.: continue
			var b: Vector3 = v[i+1 if idx == null else idx[i+1]]; var c: Vector3 = v[i+2 if idx == null else idx[i+2]]
			var cr := (b-p).cross(c-p); var area := cr.length()*.5
			var n := -cr.normalized()
			if n.y < -.3: continue
			var want := area*13.
			var count := int(want)+(1 if rng.randf() < fmod(want,1.) else 0)
			for k in mini(count,60):
				var x := rng.randf(); var y := rng.randf()
				if x+y > 1.: x = 1.-x; y = 1.-y
				var col := Color(GREEN[clampi(int(1.2+n.y*1.4+rng.randf_range(-.8,.8)),0,3)]); col.a = .55+.4*n.y
				Grove.card(leaves,p+(b-p)*x+(c-p)*y+n*.03,(n+Vector3.UP*.4).normalized(),rng.randf_range(.13,.21),rng.randf()*TAU,col)

func tufts():
	# Small growth where walls and kerbs meet the ground, thick in corners, absent elsewhere.
	for i in 150:
		var s := rng.randf_range(-3.,44.)
		var r: float = [-3.55 if s < 4.6 else -2.72,3.66,3.62][rng.randi()%3]
		if r > 0. and s > 5. and s < 14.4: continue
		if sin(s*1.7)+sin(s*.61+2.) < .25: continue
		puff(P(s,r+rng.randf_range(-.05,.05),.05),Vector3(.12,.11,.12),6,.095,GREEN,[WHITE,LEMON,LAV][int(absf(s)*.35)%3],.16)

func build(world):
	w = world
	rng.seed = 77
	leaves = Grove.begin()

	clear_fence()
	fluff()
	tufts()
	# Left: garden wall in front of the two houses, open at their gates.
	wall(-1.2,4.9,-3.86,.92,PINK,.30,1.1)
	box("Stone",P(4.9,-3.42,.2),dir(.17,0.),Vector3.UP*.85,dir(0.,.44),Color("cdbf9f"))
	box("Walls",P(4.9,-3.42,1.09),dir(.235,0.),Vector3.UP*.05,dir(0.,.5),Color("efe3c8"))
	wall(4.9,10.9,-2.98,.92,PINK,.30,1.0)
	wall(12.5,17.4,-2.98,.92,WHITE,.35,.9)
	wall(19.0,27.,-2.98,.86,LAV,.32,1.0)
	for s in [10.9,12.5,17.4,19.0]:
		var at := P(s,-2.98)
		box("Stone",at+Vector3.UP*.45,dir(.22,0.),Vector3.UP*.85,dir(0.,.22),Color("d6c8a8"))
		box("Walls",at+Vector3.UP*1.34,dir(.28,0.),Vector3.UP*.05,dir(0.,.28),Color("efe3c8"))
	pot(P(10.9,-2.98,1.39),.17,"b8613f",LEMON,.5)
	pot(P(19.0,-2.98,1.39),.17,"3f7f9c",PINK,.6)
	# Right, before the orange house: low wall, climbing plant, blue bench, net floats.
	wall(-1.2,4.4,4.02,.72,WHITE,.16,.9)
	climber(5.42,2.95,6.6,dir(0.,1.),1.25,PINK)
	bench(P(5.18,5.3),dir(0.,1.),dir(-1.,0.),"3f7f9c")
	for i in 3: pot(P(4.9+.25*i,[3.55,7.0,7.65][i]),[.24,.27,.2][i],["b8613f","c9bca0","3f7f9c"][i],[LEMON,PINK,WHITE][i],.45,[1.2,1.7,1.][i])
	# Doorway pots, and the fisherman's things further down.
	for e in [[7.1,2.56,.13,"b8613f",PINK,1.85],[7.65,2.54,.11,"3f7f9c",LEMON,1.15],[12.2,2.56,.13,"c9bca0",WHITE,2.3],[12.85,2.54,.12,"b8613f",LAV,1.2]]:
		pot(P(e[0],e[1]),e[2],e[3],e[4],.5,e[5])
	var by := P(16.4,3.2)
	crate(by,.2,"c29a63"); crate(by+Vector3.UP*.4,.45,"9fb6b4"); crate(P(17.2,3.25),-.3,"c98f57")
	for i in 5: ball("Props",P(16.8+.23*(i%3),2.9+.17*(i/2),.13),Vector3.ONE*.125,Color(["e2603a","f0e6d2","2f7f9a","e2603a","f2b53a"][i]))
	bicycle(P(21.6,3.25),(P(22.12,3.25)-P(21.08,3.25)).normalized(),dir(0.,1.),"2f8f97")
	for i in 7: pot(P(23.4+i*.62+rng.randf_range(-.1,.1),3.35+rng.randf_range(-.12,.1)),rng.randf_range(.13,.22),["b8613f","c9bca0","3f7f9c","b8613f"][i%4],[PINK,LEMON,WHITE,LAV][i%4],.5,rng.randf_range(.8,1.7))
	for i in 5: pot(P(29.5+i*.9,-2.7),rng.randf_range(.15,.23),["c9bca0","b8613f"][i%2],[LEMON,LAV,PINK][i%3],.45,rng.randf_range(.8,1.5))
	# Across the lane: one line of washing, two wires of small lamps.
	var pole := func(s: float, h: float) -> Vector3:
		tube("Timber",P(s,-3.32),P(s,-3.32,h),.06,.045,Color("8d5f42"),7)
		return P(s,-3.32,h-.08)
	line_of_washing(P(8.2,2.62,5.0),pole.call(9.6,4.9),.32,[[.16,.75,.8,"f6efe0"],[.31,.5,.62,"d9583c"],[.44,.85,.95,"8fb9cc"],[.60,.42,.55,"f3c04e"],[.72,.7,.85,"fbf6ea"],[.86,.45,.6,"3f7f9c"]])
	lights_on_wire(P(14.0,2.62,4.4),pole.call(17.9,4.2),.42,9)
	lights_on_wire(P(14.4,2.8,4.6),pole.call(26.6,4.3),.6,12)
	lantern(P(5.6,2.66,3.05),dir(0.,-1.))
	lantern(P(13.6,2.62,2.9),dir(0.,-1.))
	var solids := PackedVector3Array()
	for k in parts: solids.append_array(parts[k][0])
	w.solid(w,solids)
	if OS.get_cmdline_user_args().has("--check-lane"):
		var file = FileAccess.open(OS.get_environment("CAFE_OUT").path_join("lane.bin"),FileAccess.WRITE)
		file.store_buffer(solids.to_byte_array())
		file.close()
	for i in 7: gull(P(150.+i*9.,-22.+i*6.5+4.*sin(i*3.),24.+5.*sin(i*2.1)),dir(.5,.86),.5*sin(i*1.9),1.1)
	for k in parts:
		var o = w.attach(w,k,parts[k][0],parts[k][1],parts[k][2])
		o.name = "Dress_"+k
	var o := MeshInstance3D.new()
	o.mesh = leaves.commit()
	o.material_override = Grove.material()
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	w.add_child(o)
	for b in bulbs:
		var l := OmniLight3D.new()
		l.position = b[0]; l.light_color = Color("ffb765"); l.omni_range = b[2]; l.omni_attenuation = 1.3
		w.add_child(l)
		w.sky.register_light(l,b[1])
	w.sky.advance(0.)

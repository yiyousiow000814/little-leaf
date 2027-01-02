extends RefCounted
## Local metres in the source GLB: +X bow, +Y up, Y=0 waterline.
## Profiles are [x, top, half-beam]. Neither oars nor outboard equipment
## define the walkable width. One pooled mesh per hull survives LOD changes.

const AUTHOR_FERRY_RAILS=preload("res://terrain/boats/ferry_rail_faces.gd")
const AUTHOR_COLLISION=preload("res://terrain/boats/collision_faces.gd")
static var _forms: Dictionary = {}


static func attach(parent: Node3D, model: String) -> void:
	if parent.has_node("DeckPhysics"):
		return
	if not _forms.has(model):
		var builder := Sections.new()
		builder.build(model)
		if model in ["共用_渡轮","共用_小渡轮"]:
			builder.faces.append_array(AUTHOR_FERRY_RAILS.faces(model))
		if builder.faces.is_empty():
			push_warning("Unknown boat deck: "+model)
			return
		var shell := ConcavePolygonShape3D.new()
		shell.set_faces(builder.faces)
		shell.backface_collision = true
		_forms[model] = shell
	var body := AnimatableBody3D.new()
	body.name = "DeckPhysics"
	body.collision_layer = 8
	body.collision_mask = 0
	# Wave motion is inherited from the hull, never from the LOD node.
	body.sync_to_physics = false
	var hit := CollisionShape3D.new()
	hit.shape = _forms[model]
	body.add_child(hit)
	parent.add_child(body)


class Sections:
	var faces := PackedVector3Array()

	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3):
		faces.append_array(PackedVector3Array([a,b,c,a,c,d]))

	func deck(profile: Array, depth := 0.11, floor_y := -INF):
		var prev := PackedVector3Array()
		for i in range(0, profile.size(), 3):
			var x: float = profile[i]
			var h: float = profile[i+1]
			var w: float = profile[i+2]
			var lo := h-depth if is_inf(floor_y) else floor_y
			var cur := PackedVector3Array([Vector3(x,h,-w),Vector3(x,h,w),
				Vector3(x,lo,w),Vector3(x,lo,-w)])
			if i == 0:
				quad(cur[0],cur[1],cur[2],cur[3])
			else:
				for k in 4:
					var j := (k+1)%4
					quad(prev[k],cur[k],cur[j],prev[j])
			prev = cur
		quad(prev[3],prev[2],prev[1],prev[0])

	# A single board, seat, or cabin wall with optional lateral displacement.
	func slab(x0: float, x1: float, lo: float, hi: float, w: float, z := 0.0):
		var start := faces.size()
		deck([x0,hi,w,x1,hi,w],hi-lo)
		if z != 0.0:
			for i in range(start, faces.size()):
				faces[i] += Vector3(0,0,z)

	# Closed cabin walls from exact source half-perimeters in cabins4.py
	# and rescuecabin.py. Windows are fixed; the solid plane follows their
	# authored wall line and glass recess is 18mm (no new operable rooms).
	func ring(a:Array,b:Array,lo:float,hi:float):
		var aa:=PackedVector3Array()
		var bb:=PackedVector3Array()
		for k in a.size():
			aa.append(Vector3(a[k][0],lo,a[k][1]))
			bb.append(Vector3(b[k][0],hi,b[k][1]))
		for k in range(a.size()-1,-1,-1):
			aa.append(Vector3(a[k][0],lo,-a[k][1]))
			bb.append(Vector3(b[k][0],hi,-b[k][1]))
		for k in aa.size():
			var n:=(k+1)%aa.size()
			quad(aa[k],aa[n],bb[n],bb[k])

	func ice_cabin_v3():
		var a:=[[-4.05,.94],[-3.93,1.08],[-2.08,1.08],[-1.72,.70]]
		var h:=[[-4.05,.94],[-3.93,1.08],[-1.96,1.08],[-1.58,.68]]
		ring(a,a,.44,1.80)
		ring(a,h,1.80,2.56)
		ring(h,h,2.56,3.0)
		# Author explicitly requests the winch collision box reach 1.70m.
		# Measured actual source envelope in X/Z and actual base at .90m.
		slab(2.1505,2.5495,.90,1.70,.42)

	func tug_cabin_v3():
		var a:=[[-2.60,1.82],[-2.42,2.00],[2.30,2.00],[3.35,1.10]]
		var h:=[[-2.60,1.82],[-2.42,2.00],[2.20,2.00],[3.12,1.05]]
		ring(a,a,1.0,2.02)
		ring(a,h,2.02,2.78)
		ring(h,h,2.78,3.36)
		var u:=[[.28,1.00],[.84,1.56],[2.28,1.56],[2.84,1.00]]
		var v:=[[.10,1.06],[.74,1.70],[2.40,1.70],[3.04,1.06]]
		var t:=[[.50,.84],[1.00,1.34],[2.14,1.34],[2.64,.84]]
		ring(u,u,3.47,4.02)
		ring(u,v,4.02,5.36)
		ring(v,t,5.40,5.78)

	func fire_cabin_v3():
		var a:=[[-3.60,1.83],[-3.46,1.95],[2.00,1.95],[2.95,1.15]]
		var h:=[[-3.60,1.83],[-3.46,1.95],[1.86,1.95],[2.72,1.10]]
		ring(a,a,1.35,2.18)
		ring(a,h,2.18,3.06)
		ring(h,h,3.06,3.56)
		var u:=[[-.62,1.38],[-.48,1.52],[1.40,1.52],[1.98,.90]]
		var v:=[[-.62,1.36],[-.48,1.50],[1.66,1.50],[2.30,.86]]
		ring(u,u,3.67,4.38)
		ring(u,v,4.38,5.38)

	func rescue_cabin_v3():
		var a:=[[-1.70,1.02],[-1.60,1.12],[1.30,1.12],[1.80,.62]]
		var h:=[[-1.70,.94],[-1.60,1.03],[1.50,1.03],[2.02,.55]]
		ring(a,a,.93,1.72)
		ring(a,h,1.72,2.62)

	func cargo_cabin_v3():
		var l0:=[[-45.3,7.0],[-45.1,7.2],[-33.1,7.2],[-32.6,6.7]]
		var l1:=[[-45.0,6.0],[-44.8,6.2],[-33.4,6.2],[-32.9,5.7]]
		var yy:=[5.38,8.10,10.85,13.60,16.35]
		for i in 4:
			var row:Array=l0 if i==0 else l1
			ring(row,row,yy[i],yy[i+1])
		var a:=[[-41.0,4.4],[-40.7,4.7],[-37.0,4.7],[-37.0,7.7],[-33.9,7.7],[-33.0,6.9]]
		var h:=[[-41.0,4.4],[-40.7,4.7],[-37.0,4.7],[-37.0,7.7],[-33.65,7.7],[-32.55,6.7]]
		ring(a,a,16.53,17.48)
		ring(a,h,17.48,18.83)
		ring(h,h,18.83,19.25)
		# Actual source tread centres are 0.33m apart, each board 0.30m
		# long. Native ground() uses a centre ray, not the capsule rim.
		# Close the 30mm centre-ray gap with 15mm support on each side,
		# retaining the original exact tread height, width and visual mesh.
		# At the platform / beveled deck seam the source gap is 40mm;
		# interpolate only between those measured two existing surfaces.
		for i in 4:
			var first:float=1.65 if i%2 else -1.65
			var last:float=-first
			var y0:float=yy[i]+(.16 if i else .02)
			var y1:float=yy[i+1]+.16
			for j in 10:
				var z:float=lerpf(first,last,(j+.5)/10.)
				var y:float=lerpf(y0,y1,(j+.5)/10.)+.025
				for side in [-1.,1.]:
					var u:float=z+.15*float(side)
					var v:float=z+.165*float(side)
					quad(Vector3(-47.02,y,u),Vector3(-46.22,y,u),Vector3(-46.22,y,v),Vector3(-47.02,y,v))
			var z0:float=last
			var z1:float=last+(1.10 if last>0. else -1.10)
			quad(Vector3(-46.10,y1-.01,z0),Vector3(-46.06,y1,z0),Vector3(-46.06,y1,z1),Vector3(-46.10,y1-.01,z1))

	func seat(x0: float, x1: float, h: float, w: float, z := 0.0):
		slab(x0,x1,h-.052,h,w,z)

	# Dec 30 ferry. The walkable crown is a little higher than the deck edge.
	# Take the camber across each section, including the narrowing foredeck.
	func ferry_hull():
		# x, centre Y, outer Y, half width
		var sections := [
			[-9.063,1.400,1.350,2.191],[-8.152,1.393,1.341,2.348],
			[-7.241,1.384,1.335,2.461],[-6.786,1.381,1.332,2.485],
			[-6.40,1.378,1.330,2.498],[-5.16,1.373,1.325,2.534],
			[-3.145,1.366,1.321,2.560],[.496,1.376,1.327,2.561],
			[1.871,1.429,1.380,2.561],[3.723,1.556,1.510,2.552],
			[5.130,1.684,1.635,2.315],[5.600,1.732,1.683,2.158],
			[6.080,1.794,1.745,1.985],[6.56,1.87,1.82,1.80],
			[7.049,1.957,1.907,1.555],[7.544,2.053,2.003,1.25],
			[8.55,2.264,2.216,.545],[9.059,2.342,2.328,.117]]
		for s in [-1.,1.]:
			var last := PackedVector3Array()
			for row in sections:
				var p := Vector3(row[0],row[1],0.)
				var q := Vector3(row[0],row[2],s*row[3])
				var mid := p.lerp(q,.5)+Vector3.UP*.01
				if not last.is_empty():
					quad(last[0],p,mid,last[1])
					quad(last[1],mid,q,last[2])
					# Boarding breaks through the rail on each side.
					if p.x <= -6.4 or last[0].x >= -5.16:
						var a:Vector3 = last[2]-Vector3.BACK*s*.07
						var b:Vector3 = q-Vector3.BACK*s*.07
						quad(a,b,b+Vector3.UP*.89,a+Vector3.UP*.89)
				last = PackedVector3Array([p,mid,q])
			slab(-6.4,-5.16,1.36,1.56,.20,2.34*s)
			slab(-6.33,-5.25,1.35,1.58,.10,2.05*s)
		slab(-9.015,-8.985,1.37,2.249,1.98)
		# Separate white rails on the interior mesh stand just inboard.
		for y in [1.81,2.11,2.41]:
			slab(-8.95,-8.92,y-.012,y+.012,2.)

	func ferry_cabin():
		# Clear openings match the unrotated wall cutouts. Door leaves are
		# attached to their own pivots by cabin.gd, never duplicated here.
		slab(-6.55,4.18,1.5,1.58,1.95)
		slab(-6.65,-6.55,1.36,1.56,.475,-.92)
		slab(-6.65,-6.55,1.36,3.86,.2775,-1.6725)
		slab(-6.65,-6.55,1.36,3.86,1.1975,.7525)
		slab(-6.65,-6.55,3.6,3.86,.475,-.92)
		slab(4.18,4.28,1.58,3.86,1.95)
		ferry_soffit(-6.55,4.18,3.815,3.9)
		for s in [-1.,1.]:
			slab(-6.65,-6.33,1.35,3.92,.05,2*s)
			slab(-5.25,4.28,1.35,3.92,.05,2*s)
			slab(-6.33,-5.25,3.6,3.92,.05,2*s)
			for x in [-4.365,-.325,1.715]:
				slab(x-.013,x+.013,1.58,3.815,.015,.64*s)
			# Three facing pairs, followed by two rows facing the bow.
			for row in [[-3.92,-4.275],[-2.72,-2.365],[-1.92,-2.275],
					[-.72,-.365],[.08,-.275],[1.28,1.635],[2.13,1.775],[3.15,2.795]]:
				var x:float = row[0]
				var back:float = row[1]
				slab(x-.18,x+.18,1.58,1.88,.545,1.325*s)
				slab(x-.25,x+.25,1.88,2.029,.605,1.315*s)
				slab(back-.022,back+.022,1.92,2.608,.616,1.302*s)
				var cushion := lerpf(back,x,.215)
				slab(cushion-.06,cushion+.06,2.029,2.538,.583,1.305*s)
			for x in [-3.32,-1.32,.68]:
				slab(x-.268,x+.268,2.28,2.308,.489,1.442*s)
				slab(x-.03,x+.03,1.58,2.28,.03,1.31*s)
				slab(x-.12,x+.12,1.58,1.61,.12,1.31*s)
		slab(-6.55,-6.09,1.58,1.98,.965,.985)
		slab(-6.535,-6.084,1.98,2.085,.923,.977)
		slab(3.95,4.17,2.21,2.24,1.94)
		for i in 7:
			var x := -6.0+1.457*i
			ferry_soffit(x-.03,x+.03,3.777,3.83)

	func ferry_soffit(x0:float,x1:float,centre:float,top:float):
		# The underside drops 72 mm from the centre to each window.
		# Carry the curve through all seven beams to preserve headroom.
		for i in range(-4,4):
			var z0 := i*1.95/4.
			var z1 := (i+1)*1.95/4.
			var y0 := centre-.072*i*i/16.
			var y1 := centre-.072*(i+1)*(i+1)/16.
			var a := Vector3(x0,y0,z0)
			var b := Vector3(x1,y0,z0)
			var c := Vector3(x1,y1,z1)
			var d := Vector3(x0,y1,z1)
			quad(a,b,c,d)
			quad(a,d,Vector3(x0,top,z1),Vector3(x0,top,z0))
			quad(b,Vector3(x1,top,z0),Vector3(x1,top,z1),c)

	func ferry_stairs():
		# The starboard stairwell is cut into the deck. The last tread
		# overlaps the landing by 13 cm in plan and sits only 4 mm lower.
		slab(-6.65,4.45,3.92,4.02,2.3)
		slab(-7.,-6.65,3.92,4.02,1.55,-.75)
		for i in 12:
			var x := -8.85+.19*i
			var y := 1.673+.213*i
			slab(x,x+.24,y-.035,y,.515,1.415)
		for z in [.87,1.96]:
			slab(-8.868,-8.832,1.5,2.4,.016,z)
			quad(Vector3(-8.85,1.5,z),Vector3(-6.62,3.97,z),
				Vector3(-6.62,4.97,z),Vector3(-8.85,2.4,z))
		slab(-6.92,-6.88,4.02,5.04,1.50,-.70)
		for s in [-1.,1.]:
			slab(-6.55 if s>0 else -6.9,1.,4.02,5.04,.024,2.2*s)
			for i in 4:
				var x := -4.45+1.25*i
				slab(x-.2,x+.2,4.4,4.46,.65,1.35*s)
				slab(x-.27,x-.22,4.50,4.916,.65,1.35*s)
				for z in [.86,1.84]:
					slab(x-.035,x+.035,4.02,4.40,.024,z*s)

	func ferry_helm():
		# The model's painted sill stands 35 mm above the cabin floorboards.
		slab(1.15,3.74,4.02,4.055,1.365)
		slab(.8,4.12,6.26,6.38,1.70)
		slab(1.17,3.75,6.14,6.23,1.38)
		slab(3.75,3.83,4.02,6.26,1.38)
		slab(1.07,1.17,6.02,6.26,.44)
		for s in [-1.,1.]:
			slab(1.07,1.17,4.02,6.26,.47,.91*s)
			slab(1.07,3.83,4.02,6.26,.045,1.425*s)
		for x in [1.83,2.78]:
			slab(x-.03,x+.03,6.095,6.15,1.38)
		# Chart table and helm are separate so the aisle stays open.
		slab(1.19,1.79,4.055,4.85,.42,-.94)
		slab(3.13,3.75,4.055,4.895,1.35)
		slab(3.456,3.65,4.895,5.03,1.25)
		slab(2.39,2.55,4.055,4.625,.085)
		slab(2.234,2.709,4.625,4.736,.249)
		slab(2.165,2.295,4.747,5.255,.229)

	# Round tables, stools and end seats. A box around their corners would
	# narrow the measured passages at the forward seats.
	func drum(x:float,z:float,lo:float,hi:float,r:float):
		var a := Vector3(x,lo,z)
		var b := Vector3(x,hi,z)
		for i in 12:
			var u := Vector3.RIGHT.rotated(Vector3.UP,TAU*i/12.)*r
			var v := Vector3.RIGHT.rotated(Vector3.UP,TAU*(i+1)/12.)*r
			quad(a+u,a+v,b+v,b+u)
			faces.append_array(PackedVector3Array([b,b+u,b+v,a,a+v,a+u]))

	func waterbus():
		deck([-9.2,1.446,2.34,-8.9,1.45,2.495,-7.,1.45,2.60,
			2.,1.45,2.62,5.,1.45,2.49,7.35,1.45,2.19,8.8,1.387,1.67,9.21,1.26,.85])
		slab(-6.6,6.9,1.43,1.48,2.26)
		slab(-8.96,-8.93,1.45,2.418,2.32)
		slab(-6.68,-6.60,3.46,3.81,.63)
		for s in [-1.,1.]:
			slab(-8.94,-7.,1.45,2.42,.02,2.47*s)
			slab(-6.68,-6.60,1.45,3.81,.81,1.44*s)
			slab(-5.99,-4.68,3.46,3.81,.10,1.94*s)
			for z in [1.02,1.56]:
				slab(-6.53,-6.13,1.91,1.97,.23,z*s)
				slab(-6.54,-6.46,1.97,2.32,.225,z*s)
			drum(3.10,1.32*s,1.48,1.82,.208)
			drum(3.10,1.32*s,1.82,1.943,.28)
			slab(2.76,2.846,1.87,2.14,.27,1.32*s)
		# Inclined side glass and the dropping roof ahead of the pilot.
		# Each row is station, roof underside, half-beam of the window base.
		var sections := [[-6.68,3.695,2.26],[-5.99,3.718,2.26],[-4.68,3.75,2.26],
			[0.,3.79,2.26],[2.,3.709,2.26],[3.35,3.55,2.24],[3.8,3.49,2.18],
			[4.65,3.14,2.09],[5.9,2.55,1.80],[6.9,2.04,1.48]]
		for i in range(1,sections.size()):
			var p:Array=sections[i-1]
			var q:Array=sections[i]
			for s in [-1.,1.]:
				var a:=Vector3(p[0],p[1],0)
				var b:=Vector3(q[0],q[1],0)
				var c:=Vector3(q[0],q[1],(q[2]-.395)*s)
				var d:=Vector3(p[0],p[1],(p[2]-.395)*s)
				quad(a,b,c,d)
				quad(a+Vector3.UP*.15,b+Vector3.UP*.15,c+Vector3.UP*.15,d+Vector3.UP*.15)
				if i==2:continue # side doors
				var u:=Vector3(p[0],1.78,p[2]*s)
				var v:=Vector3(q[0],1.78,q[2]*s)
				quad(d,c,v,u)
				quad(u,v,v-Vector3.UP*.33,u-Vector3.UP*.33)
		slab(6.85,6.90,1.45,2.04,1.48)
		drum(4.15,0.,1.48,1.94,.22)
		drum(4.15,0.,1.94,2.06,.245)
		slab(4.72,5.56,1.48,2.20,1.27)
		for end in [[-3.70,-.004],[2.75,.046]]:
			drum(end[0],end[1],1.48,2.00,.36)
		# Back-to-back curved cushions. Preserve the wider shoulder space.
		var spine := [[-3.34,.062],[-3.,.105],[-2.,.166],[-1.,.067],
			[0.,-.094],[1.,-.168],[2.,-.078],[2.40,-.012]]
		for i in range(1,spine.size()):
			var p:Array=spine[i-1]
			var q:Array=spine[i]
			for strip in [[1.48,1.72,.401],[1.72,1.933,.58],[1.933,2.39,.111]]:
				var first:=faces.size()
				slab(p[0],q[0],strip[0],strip[1],strip[2])
				for j in range(first,faces.size()):
					faces[j].z+=p[1] if faces[j].x<(p[0]+q[0])*.5 else q[1]

	func car_ferry():
		# Ramp hinge, aft vehicle deck, garage and curved bow. The moving
		# ramp and turntable belong to cabin.gd, not these fixed sections.
		slab(-16.74,-16.43,2.55,2.62,2.95)
		slab(-16.43,-13.40,2.54,2.596,3.48)
		slab(-13.4,8.05,2.46,2.62,3.8)
		deck([8.05,2.62,3.8,11.,3.074,3.66,12.,3.46,3.48,14.,4.24,2.80,15.8,4.71,1.5,16.3,4.819,.64])
		slab(8.05,8.24,2.62,5.35,3.8)
		slab(-13.51,-13.4,4.94,5.35,3.8)
		for s in [-1.,1.]:
			slab(-16.69,-16.51,2.62,4.72,.09,2.95*s)
			slab(-16.54,-13.40,2.60,3.55,.04,3.45*s)
			slab(-13.5,-13.4,2.62,4.94,.425,3.375*s)
			slab(-13.5,8.3,2.62,5.35,.075,3.875*s)
			slab(-13.8,8.7,5.5,6.58,.024,4.12*s)
		# Stair opening goes through the underside of the lounge as well
		# as its finished flooring. Beam ends land at the stair stringer.
		for i in 19:
			var x := -12.6+i*1.1
			var right := 2.08 if i>=3 and i<=5 else 3.8
			slab(x-.03,x+.03,5.12,5.24,(right+3.8)*.5,(right-3.8)*.5)
		for zone in [[-13.99,-9.56,-4.24,4.24],[-9.56,-6.19,-4.24,2.07],
				[-9.56,-6.19,3.275,4.24],[-6.19,8.9,-4.24,4.24]]:
			var x0:float=zone[0]
			var x1:float=zone[1]
			var z0:float=zone[2]
			var z1:float=zone[3]
			slab(x0,x1,5.35,5.50,(z1-z0)*.5,(z0+z1)*.5)
			var lo:=maxf(z0,-3.8)
			var hi:=minf(z1,3.8)
			slab(maxf(x0,-13.4),minf(x1,8.05),5.24,5.35,(hi-lo)*.5,(hi+lo)*.5)
			if z0>=3.25:continue
			lo=maxf(z0,-3.25)
			hi=minf(z1,3.25)
			slab(maxf(x0,-10.1),minf(x1,6.32),5.5,5.55,(hi-lo)*.5,(hi+lo)*.5)
		# The inner plywood landing projects 60 mm past the exterior
		# cutout, underneath the last 36 mm of tread fourteen.
		slab(-6.25,-6.19,5.47,5.519,.55,2.66)
		for i in 14:
			var x := -9.50+.232*i
			var y := 2.829+.209*i
			slab(x,x+.27,y-.035,y,.54,2.66)
		for z in [2.09,3.23]:
			quad(Vector3(-9.60,2.62,z),Vector3(-6.18,5.48,z),
				Vector3(-6.18,6.50,z),Vector3(-9.60,3.64,z))
		slab(-9.52,-6.38,5.55,6.52,.018,2.10)
		slab(-9.52,-9.48,5.55,6.52,.55,2.65)
		# Main lounge, exterior rail and closed bridge above.
		slab(-13.82,-13.78,5.5,6.60,4.12)
		slab(-10.90,7.2,8.,8.16,3.75)
		slab(-10.25,6.54,7.88,8.,3.35)
		slab(-10.25,-10.1,5.50,7.88,3.25)
		slab(6.32,6.54,5.5,7.88,3.25)
		for s in [-1.,1.]:
			slab(-10.25,-10.02,5.50,7.88,.05,3.30*s)
			slab(-9.24,6.54,5.50,7.88,.05,3.30*s)
			slab(-10.02,-9.24,7.58,7.88,.05,3.30*s)
		for i in 10:
			var x := -9.3+15.1*i/9.
			slab(x-.045,x+.045,7.805,7.88,3.25)
		slab(1.60,5.47,8.16,10.60,2.35)
		slab(1.107,5.993,10.60,10.74,2.743)
		# Bar, raised carpet, sofas, paired armchairs and window counter.
		slab(-8.75,-5.55,5.55,6.57,.825,-2.375)
		for x in [-8.20,-7.30,-6.40]:
			drum(x,-1.18,5.55,6.18,.067)
			drum(x,-1.18,6.18,6.296,.175)
		slab(-5.05,.55,5.55,5.885,1.09,-2.14)
		slab(-5.05,-3.75,5.55,5.71,.20,-.83)
		drum(-2.6,-2.1,5.885,6.22,.374)
		for x in [-4.81,-2.79,-1.61,.41]:
			slab(x-.41,x+.41,5.65,6.004,.875,2.18)
			var back:float=x+(-.365 if x< -4. or (x> -2. and x<0) else .365)
			slab(back-.055,back+.055,6.004,6.49,.875,2.18)
		for x in [-3.8,-.60]:drum(x,2.25,5.55,6.132,.39)
		slab(-2.45,-1.95,5.55,6.385,.965,2.265)
		for s in [-1.,1.]:
			for x in [2.55,4.30]:
				for z in [1.45,2.55]:
					var centre:float=s*(z if x<3 else z-.10)
					drum(x,centre,5.55,6.006,.303)
					var back:float=x-.30 if x<3 else x+.18
					slab(back-.076,back+.076,5.80,6.39,.32,centre)
		slab(5.9,6.32,5.55,6.085,3.25)
		slab(6.27,6.32,6.085,6.12,3.25)

	# Closed cabins have solid walls. Open cabins have separate side panels
	# and roofs, to avoid blocking their interiors and companionways.
	func build(model: String):
		match model:
			"共用_渡轮":car_ferry()
			"星川_水上巴士":waterbus()
			"北角渔港_拖网渔船":
				deck([-5.92,.56,1.42,-4.5,.55,1.65,-1,.55,1.8,2.5,.55,1.38,3.5,.82,.98,4.5,1.24,.54,5.64,2.21,.16])
				slab(.25,2.95,2.9,3.02,1.17)
				slab(.2,.29,.55,2.95,1.16)
				slab(2.83,2.92,.55,2.95,1.16)
				for side in [-1,1]:
					slab(.8,2.86,.55,2.95,.045,side*1.18)
					slab(.29,.8,.55,.75,.045,side*1.18)
					slab(.29,.8,2.72,2.95,.045,side*1.18)
			"千层湾_稻船":
				deck([-2.73,.14,.46,-2.48,.05,.56,-.8,.05,.66,1.18,.05,.45,1.85,.2,.25,2.35,.3,.08])
				seat(-2.7,-1.97,.49,.62)
				seat(-.66,-.57,.46,.94)
				seat(.72,.82,.54,.86)
			"小叶镇_划桨小船":
				deck([-1.92,0,.34,-1.3,0,.44,-.25,0,.5,.62,0,.41,1.27,0,.24,1.7,.11,.09],.07)
				seat(-1.83,-1.44,.28,.47)
				slab(-1.82,-1.45,.28,.35,.33)
				seat(-.25,-.03,.28,.63)
				seat(1,1.21,.28,.4)
			"小叶镇_天鹅船":
				deck([-1.03,.1,.52,-.81,.1,.59,.36,.1,.59,.54,.1,.5])
				slab(-.98,-.52,.1,.28,.58)
				slab(-.97,-.57,.28,.4,.53)
			"旧城区_木帆船":
				deck([-4.17,.78,.68,-3,.71,.94,-1,.65,1.15,.6,.73,1.21,1.44,.8,1.1,2.17,.84,.92,3.63,1.04,.31])
				slab(-2.7,-1.23,.6,.92,.67)
				slab(-1.05,1.10,.6,1.19,.55)
			"极光湾_冰海渔船":
				deck([-4.43,.45,1.19,-3.07,.45,1.43,-.12,.45,1.54,1.77,.45,1.38,3.2,.82,.94,4.45,1.58,.27])
				var source_faces:=AUTHOR_COLLISION.faces(model)
				if source_faces.is_empty():
					slab(-3.96,-1.73,.45,2.95,.99)
				else:
					ice_cabin_v3()
					faces.append_array(source_faces)
			"樱花小镇_赏花船":
				deck([-5.14,.16,.92,-3.7,.16,1.31,-1,.16,1.47,2.95,.16,1.17,4.99,.16,.38])
				slab(-3.69,3.09,.16,.24,1.01)
				# Crosswise arched roof. Keep standing height over the centre.
				var first := faces.size()
				deck([-1.39,1.88,3.56,-.84,2.07,3.56,0,2.24,3.56,.84,2.07,3.56,1.39,1.88,3.56],.07)
				for i in range(first,faces.size()):
					var p := faces[i]
					faces[i] = Vector3(p.z-.3,p.y,-p.x)
				for side in [-1,1]:
					seat(-3.57,3,.31,.19,.77*side)
					slab(-3.67,3.05,.32,1.85,.038,1.27*side)
				for x in [-2.4,-.3,1.8]:
					seat(x-.54,x+.54,.57,.35)
			"海边小镇_小渔船":
				deck([-2.29,.12,.45,-1.52,.12,.75,-.31,.12,1.03,.6,.12,.93,1.8,.12,.55,2.39,.12,.24])
				seat(-1.74,-1.5,.55,.9)
				seat(.56,.79,.55,1.12)
				slab(-.78,.13,.12,.67,.36)
			"渡口村_竹排":
				deck([-4.55,.26,1.51,-3.53,.08,1.72,3.5,.08,1.72,4.25,.23,1.54,4.57,.28,.24],.14)
				seat(-1.89,1.89,.63,.18,1.2)
			"湖尾村_小渔船":
				deck([-2.4,.18,.42,-1.86,-.02,.53,-.6,-.02,.6,1.1,-.02,.58,1.88,-.02,.5,2.48,.22,.28],.06)
				seat(-.78,-.56,.29,.66)
				seat(.43,.65,.29,.66)
			"灯河港_点灯人的船":
				deck([-3.34,.02,.45,-2,.02,.62,-.5,.02,.7,1.4,.02,.62,2.34,.02,.38,3,.02,.13])
				seat(-3.08,-2.42,.45,.51)
				slab(-2.95,-2.47,.45,.52,.47)
				slab(.7,1.04,.02,.3,.17,.51)
			"热带岛屿_带浮木的窄船":
				deck([-2.59,.18,.055,-2.14,.02,.14,-.87,.02,.25,.8,.02,.25,1.9,.02,.13,2.5,.22,.045],.07)
				seat(-2.02,-1.85,.44,.22)
				seat(-.57,-.4,.4,.32)
				seat(1.73,1.9,.48,.22)
			"盐湾_运盐帆船":
				deck([-4.5,.3,.69,-3.38,.3,1.05,-1.36,.3,1.34,-.3,.3,1.34,1.8,.3,.76,3,.3,.32,3.95,.63,.12])
				slab(-1.54,-1.37,.7,.79,1.5)
				slab(.34,.51,.7,.79,1.43)
			"西湾村_正在造的船":
				# No finished deck. Only the exposed keel and the builder's staging.
				slab(-4.29,3.89,.45,.55,.385,2.655)
				slab(-2.91,1.8,-.89,-.74,.24)
			"风渡村_帆船":
				deck([-3.74,.37,.51,-2.96,.16,.73,-1.14,.16,.98,.41,.16,.97,2.21,.16,.69,3,.16,.39,3.62,1.06,.15])
				seat(-3.01,-2.74,.67,.89)
				seat(-1.38,-1.11,.67,1.13)
				seat(.41,.68,.67,1.14)
			"共用_小渡轮":
				ferry_hull()
				ferry_cabin()
				ferry_stairs()
				ferry_helm()
			"共用_拖船":
				deck([-8,1.05,2.55,-6,1.05,2.95,-3.6,1.06,3.04,1.9,1.1,3.04,3.7,1.88,2.62,5.7,2.32,1.87,7.65,2.74,.36])
				var source_faces:=AUTHOR_COLLISION.faces(model)
				if source_faces.is_empty():
					slab(-2.45,3.35,1.05,3.35,1.85)
					slab(-2.95,3.85,3.35,3.47,2.25)
					slab(.34,3.04,3.47,5.75,1.48)
					slab(-.05,3.55,5.75,5.88,1.9)
				else:
					tug_cabin_v3()
					faces.append_array(source_faces)
			"共用_救援船":
				deck([-4.71,.99,1.35,-3.41,.98,1.52,1.1,.99,1.53,2.45,1.22,1.45,3.52,1.48,1.03,4.62,1.74,.31])
				var source_faces:=AUTHOR_COLLISION.faces(model)
				if source_faces.is_empty():
					slab(-1.58,1.16,.96,2.75,.96)
					slab(-1.91,1.21,2.75,2.84,1.06)
				else:
					rescue_cabin_v3()
					faces.append_array(source_faces)
			"共用_消防船":
				deck([-9,1.42,2.19,-6.6,1.42,2.49,2.21,1.43,2.54,4.3,1.67,2.43,6.52,1.99,1.79,8.7,2.49,.41])
				var source_faces:=AUTHOR_COLLISION.faces(model)
				if source_faces.is_empty():
					slab(-3.45,3.18,1.39,3.55,1.8)
					slab(-3.95,3.45,3.55,3.67,2.15)
					slab(-.64,2.24,3.67,5.55,1.46)
					slab(-.95,2.55,5.55,5.67,1.75)
				else:
					fire_cabin_v3()
					faces.append_array(source_faces)
			"共用_货轮":
				deck([-50.6,5.77,6.68,-43,5.45,7.63,-30,5.50,7.65,25,5.45,7.66,33.3,6.25,6.48,42,8.62,2.87,50.3,10.8,.62],.32)
				for x in [-27.5,-8.5,10.5]:
					slab(x,x+15,5.45,7,5.7)
				var source_faces:=AUTHOR_COLLISION.faces(model)
				if source_faces.is_empty():
					for i in 4:
						slab(-46.45+.35*i,-31.65-.21*i,5.45+2.75*i,8.26+2.75*i,8.05-.5*i)
					slab(-40.7,-33.1,16.51,19.4,4.9)
					slab(-41.42,-32.18,19.4,19.6,7.92)
				else:
					cargo_cabin_v3()
					faces.append_array(source_faces)
			"共用_驳船":
				deck([-14.68,1.56,1.33,-13.6,1.56,3.18,13.6,1.56,3.18,14.68,1.56,1.33])
				slab(-14.16,-12.45,1.56,3.3,.95)
				slab(-14.32,-12.23,3.3,3.4,1.12)
				# Tapered loose cargo aft, packed cargo forward, free side decks.
				deck([-10.8,2.05,2.37,-6,2.27,2.37,-.12,1.83,2.37],0.,1.56)
				deck([-10,2.35,1.38,-6,3.52,1.24,-.25,1.91,1.24],0.,1.58)
				slab(.31,10.6,1.56,3.16,1.98)

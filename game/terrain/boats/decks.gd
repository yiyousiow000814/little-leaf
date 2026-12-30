extends RefCounted
## Local metres in the source GLB: +X bow, +Y up, Y=0 waterline.
## Profiles are [x, top, half-beam]. Neither oars nor outboard equipment
## define the walkable width. One pooled mesh per hull survives LOD changes.

static var _forms: Dictionary = {}


static func attach(parent: Node3D, model: String) -> void:
	if parent.has_node("DeckPhysics"):
		return
	if not _forms.has(model):
		var builder := Sections.new()
		builder.build(model)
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

	# Closed cabins have solid walls. Open cabins have separate side panels
	# and roofs, to avoid blocking their interiors and companionways.
	func build(model: String):
		match model:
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
				slab(-3.96,-1.73,.45,2.95,.99)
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
				slab(-2.45,3.35,1.05,3.35,1.85)
				slab(-2.95,3.85,3.35,3.47,2.25)
				slab(.34,3.04,3.47,5.75,1.48)
				slab(-.05,3.55,5.75,5.88,1.9)
			"共用_救援船":
				deck([-4.71,.99,1.35,-3.41,.98,1.52,1.1,.99,1.53,2.45,1.22,1.45,3.52,1.48,1.03,4.62,1.74,.31])
				slab(-1.58,1.16,.96,2.75,.96)
				slab(-1.91,1.21,2.75,2.84,1.06)
			"共用_消防船":
				deck([-9,1.42,2.19,-6.6,1.42,2.49,2.21,1.43,2.54,4.3,1.67,2.43,6.52,1.99,1.79,8.7,2.49,.41])
				slab(-3.45,3.18,1.39,3.55,1.8)
				slab(-3.95,3.45,3.55,3.67,2.15)
				slab(-.64,2.24,3.67,5.55,1.46)
				slab(-.95,2.55,5.55,5.67,1.75)
			"共用_货轮":
				deck([-50.6,5.77,6.68,-43,5.45,7.63,-30,5.50,7.65,25,5.45,7.66,33.3,6.25,6.48,42,8.62,2.87,50.3,10.8,.62],.32)
				for x in [-27.5,-8.5,10.5]:
					slab(x,x+15,5.45,7,5.7)
				for i in 4:
					slab(-46.45+.35*i,-31.65-.21*i,5.45+2.75*i,8.26+2.75*i,8.05-.5*i)
				slab(-40.7,-33.1,16.51,19.4,4.9)
				slab(-41.42,-32.18,19.4,19.6,7.92)
			"共用_驳船":
				deck([-14.68,1.56,1.33,-13.6,1.56,3.18,13.6,1.56,3.18,14.68,1.56,1.33])
				slab(-14.16,-12.45,1.56,3.3,.95)
				slab(-14.32,-12.23,3.3,3.4,1.12)
				# Tapered loose cargo aft, packed cargo forward, free side decks.
				deck([-10.8,2.05,2.37,-6,2.27,2.37,-.12,1.83,2.37],0.,1.56)
				deck([-10,2.35,1.38,-6,3.52,1.24,-.25,1.91,1.24],0.,1.58)
				slab(.31,10.6,1.56,3.16,1.98)

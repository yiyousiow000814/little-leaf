extends RefCounted
## Surveyed kerb chains. U follows the stone face, V is signed across it.
## Keep the source triangles for collision and split the render batch only.
const BEND = Rect2(8864.,7024.,47.,50.)
const CROSSING=Rect2(9120.,6906.,40.,38.)
const EAST=Rect2(24083.,13193.,33.,40.)
const EAST_MARKET=Rect2(10643.,6859.,109.,30.)
const TEA_STREET=Rect2(7745.,4996.,58.,78.)
const LAKE=Rect2(5849.,5784.,107.,144.)
const LANDING=Rect2(10080.,8586.,40.,125.)
const BANK = {
	"wheat/dukou/village.bin":[[2463484],[4369314],[3353914]],
	"terrain/places/junctions.bin":[[2613153],[],[]],
	"wheat/huwei/village.bin":[[],[3755095],[3044097]],
	"wheat/qiaotou/village.bin":[[2089094],[3562761],[2799965]],
	"wheat/dongcha/village.bin":[[3319747],[5777829],[4662570,3679528,4656956]],
	"town/fogport/streets00.bin":[[624169,6934199],[3317010,3835042],[9144219,11272626]],
	"town/leaf/streets00.bin":[
		[1103852,1152330,3700549,3758046,6053842,6078418,1462602,4380087,6527840],
		[8912920,8974397,10818557,10870952,12910904,12988575,16499430,16567159,9268860,9536052,11232652,13354429,13948313,16904750,17278585],
		[24152500,24212635,26425007,26514355,29176698,29232572,32431833,32515452,24534147,24807971,26937011,27392522,29541299,30215455,32825157,33279358]],
	"town/leaf/streets01.bin":[[],[],[1592039,1639248,4208732,5615911,1962318,2422482,4503075,4928482,5673148,5758903]]
}
const CURVES = [
	[Vector2(10095.26,8600),Vector2(10095.97,8606),Vector2(10096.56,8612),Vector2(10096.97,8618),Vector2(10097.22,8624),Vector2(10097.30,8630),Vector2(10097.14,8636),Vector2(10096.74,8642),Vector2(10096.15,8648),Vector2(10095.41,8654),Vector2(10094.44,8660),Vector2(10093.20,8663),Vector2(10082.09,8665),Vector2(10082.14,8671),Vector2(10089.,8677),Vector2(10090.27,8680),Vector2(10089.42,8686),Vector2(10088.6,8689),Vector2(10081.,8711)],
	[Vector2(10107.26,8600),Vector2(10107.97,8606),Vector2(10108.56,8612),Vector2(10108.97,8618),Vector2(10109.22,8624),Vector2(10109.30,8630),Vector2(10109.14,8636),Vector2(10108.74,8642),Vector2(10108.15,8648),Vector2(10107.41,8654),Vector2(10106.44,8660),Vector2(10105.42,8668),Vector2(10105.31,8671),Vector2(10106.9,8677),Vector2(10106.5,8680),Vector2(10102.11,8686),Vector2(10101.04,8689),Vector2(10094.,8711)],
	[Vector2(5938.19,5784),Vector2(5931,5792),Vector2(5923.67,5800),Vector2(5916.71,5808),Vector2(5910,5816),Vector2(5904,5824),Vector2(5899.84,5832),Vector2(5896.46,5840),Vector2(5893.57,5848),Vector2(5891.24,5856),Vector2(5889.09,5864),Vector2(5887.05,5872),Vector2(5883.53,5880),Vector2(5879.13,5888),Vector2(5874.7,5896),Vector2(5870.36,5904),Vector2(5866,5912),Vector2(5861.69,5920),Vector2(5857.42,5928)],
	[Vector2(5949,5784),Vector2(5941,5792),Vector2(5933.4,5800),Vector2(5926.2,5808),Vector2(5919.58,5816),Vector2(5913.43,5824),Vector2(5908,5832),Vector2(5904.27,5840),Vector2(5901.17,5848),Vector2(5898.71,5856),Vector2(5896.54,5864),Vector2(5894.48,5872),Vector2(5891.17,5880),Vector2(5886.45,5888),Vector2(5882.,5896),Vector2(5877.64,5904),Vector2(5873.29,5912),Vector2(5869,5920),Vector2(5865,5928)],
	[Vector2(7744,5012.4),Vector2(7750,5017.28),Vector2(7754,5020.63),Vector2(7758,5024.18),Vector2(7762,5027.91),Vector2(7766,5031.76),Vector2(7770,5035.69),Vector2(7774,5039.75),Vector2(7778,5044.),Vector2(7782,5048.25),Vector2(7786,5052.74),Vector2(7790,5057.44),Vector2(7794,5062.14),Vector2(7798,5066.74),Vector2(7804,5074.)],
	[Vector2(7744,4998.),Vector2(7750,5002.09),Vector2(7754,5004.21),Vector2(7766,5014.51),Vector2(7770,5018.96),Vector2(7774,5022.8),Vector2(7778,5026.72),Vector2(7782,5030.77),Vector2(7786,5034.94),Vector2(7790,5039.2),Vector2(7794,5043.62),Vector2(7804,5055.)],
	[Vector2(10640,6872.348),Vector2(10643,6871.853),Vector2(10646,6871.303),Vector2(10649,6870.708),Vector2(10652,6870.100),Vector2(10655,6869.453),Vector2(10658,6868.806),Vector2(10661,6868.126),Vector2(10664,6867.441),Vector2(10667,6866.756),Vector2(10670,6866.071),Vector2(10673,6865.386),Vector2(10676,6864.744),Vector2(10679,6864.128),Vector2(10682,6863.527),Vector2(10685,6862.988),Vector2(10688,6862.458),Vector2(10691,6862.016),Vector2(10694,6861.602),Vector2(10697,6861.303),Vector2(10700,6861.068),Vector2(10703,6860.936),Vector2(10706,6860.904),Vector2(10709,6860.946),Vector2(10712,6861.110),Vector2(10715,6861.333),Vector2(10718,6861.762),Vector2(10721,6862.230),Vector2(10724,6862.936),Vector2(10727,6863.646),Vector2(10730,6864.439),Vector2(10733,6865.325),Vector2(10736,6866.211),Vector2(10739,6867.192),Vector2(10742,6868.205),Vector2(10745,6869.216),Vector2(10748,6870.252),Vector2(10751,6871.297),Vector2(10754,6872.342)],
	[Vector2(10640,6884.558),Vector2(10643,6884.059),Vector2(10646,6883.516),Vector2(10649,6882.941),Vector2(10652,6882.345),Vector2(10655,6881.728),Vector2(10658,6881.081),Vector2(10661,6880.433),Vector2(10664,6879.749),Vector2(10667,6879.064),Vector2(10670,6878.379),Vector2(10673,6877.694),Vector2(10676,6877.010),Vector2(10679,6876.377),Vector2(10682,6875.761),Vector2(10685,6875.180),Vector2(10688,6874.640),Vector2(10691,6874.143),Vector2(10694,6873.704),Vector2(10697,6873.358),Vector2(10700,6873.073),Vector2(10703,6872.948),Vector2(10706,6872.896),Vector2(10709,6872.960),Vector2(10712,6873.262),Vector2(10715,6873.564),Vector2(10718,6873.866),Vector2(10721,6874.168),Vector2(10724,6874.695),Vector2(10727,6875.756),Vector2(10730,6876.954),Vector2(10733,6877.840),Vector2(10736,6878.846),Vector2(10739,6879.858),Vector2(10742,6880.870),Vector2(10745,6881.914),Vector2(10748,6882.957),Vector2(10751,6884.000),Vector2(10754,6885.000)],
	[Vector2(8859,7035.33),Vector2(8895.44,7038.67),Vector2(8895.94,7038.60),Vector2(8896.38,7038.45),Vector2(8896.94,7038.14),Vector2(8897.62,7037.47),Vector2(8897.91,7036.97),Vector2(8898.22,7035.97),Vector2(8898.30,7020)],
	[Vector2(8859,7040.96),Vector2(8895.65,7044.41),Vector2(8896.41,7044.68),Vector2(8897.02,7045.06),Vector2(8897.42,7045.45),Vector2(8897.68,7045.81),Vector2(8897.94,7046.36),Vector2(8898.06,7046.89),Vector2(8897.79,7076)],
	[Vector2(8904.09,7020),Vector2(8903.65,7076)],
	[Vector2(9128.9,6906),Vector2(9142.10,6928.1),Vector2(9142.36,6928.9),Vector2(9142.39,6929.52),Vector2(9142.2,6930.7),Vector2(9141.9,6931.2),Vector2(9141.5,6931.6),Vector2(9120,6946.4)],
	[Vector2(9135.4,6906),Vector2(9146.8,6924.9),Vector2(9147.4,6925.4),Vector2(9148.3,6925.8),Vector2(9149.7,6925.8),Vector2(9151.6,6924.8),Vector2(9165.,6915.7)],
	[Vector2(9129,6947.1),Vector2(9151.07,6932.),Vector2(9165,6922.6)],
	[Vector2(24098.65,13195.9),Vector2(24109.44,13233.2)],
	[Vector2(24091.56,13205.88),Vector2(24099.95,13233.2)]
]
var slot: int
var lines := []
var packets := {}

func reserve(materials:Array, maps):
	slot=materials.size()
	var paint:=ShaderMaterial.new()
	paint.shader=preload("res://terrain/places/street_stone.gdshader")
	paint.set_shader_parameter("maps",maps)
	materials.append(paint)
	for path in BANK:
		packets[path]={}
		for kind in 3:
			for key in BANK[path][kind]:packets[path][key]=kind
	for curve in CURVES:
		var line := Curve2D.new()
		line.bake_interval=.15
		for p in curve:line.add_point(p)
		lines.append(line)

func project(p: Vector2, line: Curve2D) -> Vector2:
	var s := line.get_closest_offset(p)
	return Vector2(s,p.distance_to(line.sample_baked(s)))

func take(source:String,offset:int,geo:Array,forest:Dictionary):
	if not packets.has(source) or not packets[source].has(offset):return
	var kind:int=packets[source][offset]
	var vs:PackedVector3Array=geo[0].to_vector3_array()
	var ns:PackedVector3Array=geo[1].to_vector3_array()
	var cs:PackedColorArray=geo[2].to_color_array()
	var v:=PackedVector3Array()
	var n:=PackedVector3Array()
	var c:=PackedColorArray()
	var uv:=PackedVector2Array()
	var write:=0
	for i in range(0,vs.size(),3):
		var mid:Vector3=(vs[i]+vs[i+1]+vs[i+2])/3.
		var p:=Vector2(mid.x,mid.z)
		var alley=offset==3679528 or offset==4656956
		if (alley and (p.x<10707. or p.x>10724. or p.y<6872.)) or not BEND.has_point(p) and not CROSSING.has_point(p) and not EAST.has_point(p) and not EAST_MARKET.has_point(p) and not TEA_STREET.has_point(p) and not LAKE.has_point(p) and not LANDING.has_point(p):
			for j in range(i,i+3):
				vs[write]=vs[j]
				ns[write]=ns[j]
				cs[write]=cs[j]
				write+=1
			continue
		# The two straight port kerbs finish inside the pavement. Clamping
		# UVs to a curve endpoint collapsed entire triangles onto grout.
		var port:=EAST.has_point(p) and kind!=0
		var line:Curve2D=lines[0]
		if not port:
			var best:=INF
			for candidate in lines:
				var d:=p.distance_squared_to(candidate.get_closest_point(p))
				if d<best:
					best=d
					line=candidate
		for j in range(i,i+3):
			var pt:=vs[j]
			var st:Vector2
			if port:
				var tangent:=Vector2(8.39,27.32).normalized()
				var local:=Vector2(pt.x-24091.56,pt.z-13205.88)
				st=Vector2(local.dot(tangent),local.dot(Vector2(tangent.y,-tangent.x)))
			else:
				st=project(Vector2(pt.x,pt.z),line)
			v.append(pt)
			var up:=ns[j]
			if kind==0:up=Vector3.UP
			# The exported walking surface can face down. Keep its slope
			# and the vertical kerb normals when lighting the paving.
			elif port and up.y<-.7:up=-up
			elif source in ["wheat/huwei/village.bin","wheat/qiaotou/village.bin","wheat/dukou/village.bin","wheat/dongcha/village.bin"] and up.y<-.7:up=-up
			n.append(up)
			# This export also carries the cream centre paint in Kerb.
			var stripe=offset in [5777829,3562761,3755095,4369314] and cs[i].r>.93 and cs[i].g>.86 and st.y>3.
			c.append(Color(float(kind)*.5,1. if stripe else 0.,(1. if offset==4656956 else .5) if alley else 0.,1.))
			uv.append(st)
	if v.is_empty():return
	vs.resize(write)
	ns.resize(write)
	cs.resize(write)
	geo[0]=vs.to_byte_array()
	geo[1]=ns.to_byte_array()
	geo[2]=cs.to_byte_array()
	if not forest.has(slot):forest[slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedVector2Array()]
	var batch:Array=forest[slot]
	batch[0].append_array(v.to_byte_array())
	batch[1].append_array(n.to_byte_array())
	batch[2].append_array(c.to_byte_array())
	batch[3].append_array(uv)

extends RefCounted
## Surveyed kerb chains. U follows the stone face, V is signed across it.
## Keep the source triangles for collision and split the render batch only.
const BEND = Rect2(8864.,7024.,47.,50.)
const CROSSING=Rect2(9120.,6906.,40.,38.)
const EAST=Rect2(24083.,13193.,33.,40.)
const BANK = {
	"town/fogport/streets00.bin":[[624169,6934199],[3317010,3835042],[9144219,11272626]],
	"town/leaf/streets00.bin":[
		[1103852,1152330,3700549,3758046,6053842,6078418,1462602,4380087,6527840],
		[8912920,8974397,10818557,10870952,12910904,12988575,16499430,16567159,9268860,9536052,11232652,13354429,13948313,16904750,17278585],
		[24152500,24212635,26425007,26514355,29176698,29232572,32431833,32515452,24534147,24807971,26937011,27392522,29541299,30215455,32825157,33279358]],
	"town/leaf/streets01.bin":[[],[],[1592039,1639248,4208732,5615911,1962318,2422482,4503075,4928482,5673148,5758903]]
}
const CURVES = [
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
		if not BEND.has_point(p) and not CROSSING.has_point(p) and not EAST.has_point(p):
			for j in range(i,i+3):
				vs[write]=vs[j]
				ns[write]=ns[j]
				cs[write]=cs[j]
				write+=1
			continue
		var line:Curve2D=lines[0]
		var best:=INF
		for candidate in lines:
			var d:=p.distance_squared_to(candidate.get_closest_point(p))
			if d<best:
				best=d
				line=candidate
		for j in range(i,i+3):
			var pt:=vs[j]
			var st:=project(Vector2(pt.x,pt.z),line)
			v.append(pt)
			var up:=ns[j]
			if kind==0:up=Vector3.UP
			n.append(up)
			c.append(Color(float(kind)*.5,0.,0.,1.))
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

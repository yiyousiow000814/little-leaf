extends "res://town/coast_grove.gd"
## Same trunks, sizes and positions. The crown is a shell of small leaf cards
## that share the round normal of their bough, so light falls on the whole mass.
const TINTS := {
	"round": ["4f7d3a","7fa83f","b9cf4d","dbe06a"],
	"pine": ["2f6050","477d51","76a254","a3bd62"],
	"birch": ["6d8f3b","99b344","c8cf55","e4de77"],
	"orange_t": ["a8552c","d07a2f","eba53e","f8cd62"],
	"redmaple": ["93353a","c04a3a","e2703f","f7a158"],
}
static var leaf_mat: ShaderMaterial
var boughs: Array = []
var kind_now := ""

static func material() -> ShaderMaterial:
	if leaf_mat: return leaf_mat
	leaf_mat = ShaderMaterial.new()
	leaf_mat.shader = load("res://look/leaf.gdshader")
	var im := Image.load_from_file("res://look/leaf.png")
	im.convert(Image.FORMAT_RGBA8)
	im.generate_mipmaps()
	leaf_mat.set_shader_parameter("leaf",ImageTexture.create_from_image(im))
	return leaf_mat

func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
	boughs.append([at,size,depth,seed_value,tier])

static func card(st: SurfaceTool, at: Vector3, n: Vector3, half: float, spin: float, c: Color):
	for k in [0,1,2,0,2,3]:
		var u := Vector2([0,1,1,0][k],[0,0,1,1][k])
		st.set_normal(n)
		st.set_color(c)
		st.set_uv(u)
		st.set_custom(0,Color((u.x*2.-1.)*half,(1.-u.y*2.)*half,0.,spin))
		st.add_vertex(at)

static func begin() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_custom_format(0,SurfaceTool.CUSTOM_RGBA_FLOAT)
	return st

func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	if not TINTS.has(kind): return super.model(crops,kind,variant,far)
	var key := "%s.%s.%s"%[kind,variant,far]
	if _cache.has(key): return _cache[key]
	boughs = []
	var mesh: ArrayMesh = super.model(crops,kind,variant,far)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key.get_slice(".",0))+variant
	var mid := Vector3.ZERO
	var low := 99.; var high := 0.
	for b in boughs:
		mid += b[0]/boughs.size()
		low = minf(low,b[0].y-b[1]*b[2]); high = maxf(high,b[0].y+b[1]*b[2])
	var st := begin()
	var tones: Array = TINTS[kind].map(func(t): return Color(t))
	for b in boughs:
		var count := 9 if far else 34
		for i in count:
			var y := 1.-1.72*(i+.5)/count
			var r := sqrt(maxf(0.,1.-y*y))
			var a: float = TURN*i+b[3]*3.
			var d := Vector3(cos(a)*r,y,sin(a)*r)
			var p: Vector3 = b[0]+Vector3(d.x,d.y*b[2]*.8,d.z)*b[1]*rng.randf_range(.74,1.04)
			var n := (d*.62+(p-mid).normalized()*.62+Vector3.UP*.12).normalized()
			var t := clampf((p.y-low)/(high-low),0.,1.)
			var f := clampf(t*1.7+d.y*.55+rng.randf_range(-.25,.25),0.,2.99)
			var c: Color = tones[int(f)].lerp(tones[mini(3,int(f)+1)],f-int(f))
			c.a = clampf(.42+.38*t+.28*d.y,.15,1.)
			card(st,p,n,b[1]*rng.randf_range(.40,.56)*(1.5 if far else 1.),rng.randf()*TAU,c)
	st.set_material(material())
	st.commit(mesh)
	return mesh

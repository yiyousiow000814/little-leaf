extends "res://town/coast_grove.gd"
## Same trunks, sizes and positions. The crown is a shell of small leaf cards
## that share the round normal of their bough, so light falls on the whole mass.
const TINTS := {
	"round": ["4a5f3a", "617746", "7b9254", "9fb06a"],
	"pine": ["4a5f3a", "546e41", "678454", "879c60"],
	"birch": ["51663d", "697f4e", "809757", "9eae69"],
	"orange_t": ["a8552c","d07a2f","eba53e","f8cd62"],
	"sakura": ["c78081", "e29797", "f3ada9", "ffcac0"],
	"ginkgo": ["a9792b","d6a32c","f2c63f","ffe27a"],
	"lime": ["506942", "657c43", "839955", "9faf69"],
	"apple": ["4a5f3a", "637b4b", "798d50", "96a961"],
	"olive": ["4d6345", "657956", "809565", "99a86a"],
	"windpine": ["4a603e", "597349", "6b8655", "859c63"],
	"snowbirch": ["8794bd","adbfe0","d6e4f6","ffffff"],
	"redmaple": ["93353a","c04a3a","e2703f","f7a158"],
}
var boughs: Array = []

# Keep the material cache on a non-inherited class. Registering mutable
# statics on a later-loaded CoastGrove subclass keeps the game's startup
# autoload dependency tree alive at shutdown in Godot 4.6.
class Materials:
	static var leaf: ShaderMaterial
	static var blossom: ShaderMaterial

static func release() -> void:
	Materials.leaf = null
	Materials.blossom = null

static func painted(file: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://look/leaf.gdshader")
	var im := Image.load_from_file(file)
	im.convert(Image.FORMAT_RGBA8)
	im.generate_mipmaps()
	m.set_shader_parameter("leaf",ImageTexture.create_from_image(im))
	return m

static func material() -> ShaderMaterial:
	if not Materials.leaf: Materials.leaf = painted("res://look/leaf.png")
	return Materials.leaf

static func blossom() -> ShaderMaterial:
	if not Materials.blossom:
		Materials.blossom = painted("res://look/blossom.png")
		Materials.blossom.set_shader_parameter("lift",1.16)
	return Materials.blossom

func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
	boughs.append([at,size,depth,seed_value,tier])

static func card(st: SurfaceTool, at: Vector3, n: Vector3, half: float, spin: float, c: Color, palette_step := 0.):
	for k in [0,1,2,0,2,3]:
		var u := Vector2([0,1,1,0][k],[0,0,1,1][k])
		st.set_normal(n)
		st.set_color(c)
		st.set_uv(u)
		st.set_custom(0,Color((u.x*2.-1.)*half,(1.-u.y*2.)*half,palette_step,spin))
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
	return dress(super.model(crops,kind,variant,far),boughs,kind,variant,far)

## Covers the boughs [centre, radius, depth, seed, tier] of one tree with cards.
static func dress(mesh: ArrayMesh, boughs: Array, kind: String, variant: int, far: bool, local_tones: Array = []) -> ArrayMesh:
	if boughs.is_empty():
		return mesh
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(kind)+variant
	var mid := Vector3.ZERO
	var low := 99.; var high := 0.
	var widest := 0.
	for b in boughs:
		mid += b[0]/boughs.size()
		widest = maxf(widest,b[1])
		low = minf(low,b[0].y-b[1]*b[2]); high = maxf(high,b[0].y+b[1]*b[2])
	var st := begin()
	var palette: Array = local_tones if not local_tones.is_empty() else TINTS[kind]
	var tones: Array = palette.map(func(t): return Color(t))
	for b in boughs:
		if b.size()>5:
			# Each surveyed river branch retains its own autumn pigment.
			var hue := Color(b[5])
			tones = [hue.darkened(.46),hue.darkened(.24),hue,hue.lightened(.23)]
		var share := pow(b[1]/widest,1.6) if kind=="sakura" else 1.
		var count := maxi(3 if far else 7,int((9 if far else 34)*share*(1.7 if kind=="sakura" else 1.)))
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
			# Keep legacy pigment on other maps. CUSTOM0.z carries the original
			# four-colour blend before any river tint or vertex quantisation.
			var blend := f+1. if kind=="redmaple" else (f+5. if kind in ["orange_t","ginkgo"] else f+9.)
			card(st,p,n,b[1]*rng.randf_range(.40,.56)*(1.5 if far else 1.)*(.72 if kind=="sakura" else 1.),rng.randf()*TAU,c,blend)
	st.set_material(blossom() if kind=="sakura" else material())
	st.commit(mesh)
	return mesh

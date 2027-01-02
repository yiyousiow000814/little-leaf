extends "res://town/coast_grove.gd"
## Same trunks, sizes and positions. The crown is a shell of small leaf cards
## that share the round normal of their bough, so light falls on the whole mass.
const TINTS := {
	"windleaf": ["82996a", "97ad78", "adc08a", "c5d2a1"],
	"canopy": ["6f9c63", "87b06e", "9fc27f", "b9d394"],
	"breadfruit": ["69966a", "80ac76", "9bbf86", "b6d097"],
	"mango": ["6f9a62", "86af73", "a1c383", "bcd595"],
	"acacia": ["8c9f6a", "a2b279", "b7c48b", "cdd5a2"],
	"pear": ["7ea05f", "97b46a", "b0c77c", "c9d995"],
	"round": ["779f66", "8fb370", "a6c482", "bfd597"],
	"pine": ["688b61", "78986b", "8fac7c", "a7be8f"],
	"birch": ["86a465", "9db871", "b4c983", "cbda9b"],
	"orange_t": ["bd7440", "d3904d", "e7ae62", "f2ca80"],
	"sakura": ["dc8fb6", "e6a6c8", "f0b4d0", "f7c8da"],
	"ginkgo": ["c09a46", "dab553", "ebca69", "f5dd8c"],
	"lime": ["85a964", "9cbb6f", "b2cb82", "c9dc99"],
	"apple": ["71985f", "88ac6b", "9fbd7b", "b8cf92"],
	"olive": ["7f9673", "94aa83", "abbd97", "c4d1b0"],
	"windpine": ["638566", "72946f", "86a67d", "9db78e"],
	"snowbirch": ["8794bd","adbfe0","d6e4f6","ffffff"],
	"redmaple": ["b0553f", "c56848", "d67f52", "e59a64"],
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
	LeafSurface.material = null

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
		# 花瓣比绿叶薄，暗面留得更亮，只稍微偏紫
		Materials.blossom.set_shader_parameter("leaf_shade",Vector3(.72,.69,.88))
		Materials.blossom.set_shader_parameter("lit_k",Vector3(.96,.92,.94))
		Materials.blossom.set_shader_parameter("leaf_low",Vector3(.90,.86,.94))
		Materials.blossom.set_shader_parameter("leaf_inside",.80)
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
	if not TINTS.has(kind) or not TONES.has(kind): return super.model(crops,kind,variant,far)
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
	# Keep each regional tree's small variant shift. The river batches
	# use a hash of a grid cell in place of a variant index.
	var special := kind in ["snowbirch","ancient","cloudtree","snowfir"]
	var shade := 0.
	if not special and boughs[0].size()<=5:
		# Bound the shift over all four variants. Multiplying the
		# full shift by the index over-darkens the last crown.
		shade=lerpf(.02,.04,clampi(variant,0,3)/3.)
	var tones: Array = palette.map(func(t): return Color(t).darkened(shade))
	for b in boughs:
		if b.size()>5 and kind=="ancient":
			var hue:=Color(b[5])
			tones=[hue.darkened(.46),hue.darkened(.24),hue,hue.lightened(.23)]
		elif b.size()>5:
			# Preserve all four survey groups within a single riverside batch.
			var band:String={"e8473a":"redmaple","f58340":"orange_t","fbc648":"ginkgo","93bb52":"round"}.get(b[5],kind)
			tones=TINTS[band].map(func(t):return Color(t))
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
			card(st,p,n,b[1]*rng.randf_range(.40,.56)*(1.5 if far else 1.)*(.72 if kind=="sakura" else 1.),rng.randf()*TAU,c,-1. if special else 1.)
	st.set_material(blossom() if kind=="sakura" else material())
	st.commit(mesh)
	return mesh

# The 28 kit stores the old reds and oranges in individual instance
# colours. Keep its exact scatter, sizes and normals, including dead leaves.
static func fallen_maples(kit:Node3D):
	var original:Material=kit.call("材质","叶")
	var red=TINTS.redmaple.map(func(t):return Color(t))
	var orange=TINTS.orange_t.map(func(t):return Color(t))
	for child in kit.get_children():
		if not child is MultiMeshInstance3D or child.material_override!=original:continue
		var batch:MultiMesh=child.multimesh
		for i in batch.instance_count:
			var c:=batch.get_instance_color(i)
			var hue:=c.g/maxf(c.r,.01)
			var warm:=hue>.56
			var swatches:Array=orange if warm else red
			var t:=clampf(inverse_lerp(.60,.635,hue) if warm else inverse_lerp(.29,.53,hue),0.,1.)*3.
			var low:=mini(2,int(t))
			batch.set_instance_color(i,swatches[low].lerp(swatches[low+1],t-low))
		child.material_override=fronds()

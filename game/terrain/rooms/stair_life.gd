extends RefCounted
# Drying herbs at one occupied snow village house. All dimensions are house-local in metres.
# Require actual steps / rails in the decoded room, never a world anchor.
const LEAVES := ["8baf58","a5bb5a","689457","8ca959","b1bc69","72a077"]
const CORD := Color("d4a66a")
var _st := SurfaceTool.new()
var _rng := RandomNumberGenerator.new()

static func place(house: Node3D, district: String, key: String, batches: Dictionary):
	if district=="snow" and key=="2567":
		new()._build(batches,house)

func _build(batches: Dictionary, house: Node3D):
	_st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_st.set_smooth_group(-1)
	_rng.seed = 41
	var count := _bind(batches.get(1,PackedFloat32Array()))
	if count==0:
		push_warning("Missing stair anchors for 2567")
		return
	_st.generate_normals()
	_st.index()
	var prop := MeshInstance3D.new()
	prop.name = "HerbGarlands"
	prop.set_meta("count",count)
	prop.mesh = _st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = .93
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	prop.material_override = mat
	house.add_child(prop)
	preload("res://quality/access.gd").current().distance(prop,"scenery",0.,16.)

func _tri(a: Vector3, b: Vector3, c: Vector3, col: Color):
	_st.set_color(col)
	_st.add_vertex(a)
	_st.add_vertex(b)
	_st.add_vertex(c)

func _bind(rods: PackedFloat32Array) -> int:
	var count := 0
	var step_index := 0
	for i in range(0,rods.size(),20):
		var along := Vector3(rods[i+1],rods[i+5],rods[i+9])
		if absf(along.y-.18)>.0001 or absf(Vector2(along.x,along.z).length()-.26)>.0001:continue
		if absf(Vector3(rods[i],rods[i+4],rods[i+8]).length()-.07)>.0001:continue
		step_index+=1
		if step_index not in [2,3,5]:continue
		var side := Vector3(-along.z,0,along.x).normalized()
		var pos := Vector3(rods[i+3],rods[i+7],rods[i+11])
		_sheaf(pos+along*_rng.randf_range(-.17,.17),along.normalized(),side)
		count += 1
	return count

func _rod(a: Vector3, b: Vector3, radius: float, color: Color):
	var axis := (b-a).normalized()
	var basis := axis.cross(Vector3.UP if absf(axis.y)<.8 else Vector3.RIGHT).normalized()*radius
	var other := axis.cross(basis)
	var prev := basis
	for i in range(1,6):
		var theta := TAU*i/5.
		var next := cos(theta)*basis+sin(theta)*other
		_tri(a+prev,b+prev,a+next,color)
		_tri(b+prev,b+next,a+next,color)
		prev = next

func _sheaf(center: Vector3, along: Vector3, side: Vector3):
	var up := side.cross(along)
	# One continuous cord loop, knotted on the inward side of the sloping rail.
	var root := center+side*.055-Vector3.UP*.031
	for shift in [-.007,.007]:
		var start: Vector3 = center+along*shift+side*.037
		var a := start
		for j in range(1,15):
			var t := j*TAU/14.
			var b: Vector3 = center+along*shift+.037*(cos(t)*side+sin(t)*up)
			_rod(a,b,.004,CORD)
			a = b
		_rod(start,root+along*shift,.004,CORD)
	var flat := Vector3(along.x,0,along.z).normalized()
	_rod(root-flat*.014,root+flat*.014,.009,CORD)
	var tint := _rng.randi_range(0,LEAVES.size()-1)
	var lean := _rng.randf_range(-.15,.15)
	var bunch := _rng.randf_range(.92,1.24)
	for stem in range(-1,2):
		var growth := (Vector3.DOWN+flat*(stem*.34+lean)+side*_rng.randf_range(.09,.24)).normalized()
		var size := _rng.randf_range(.15,.23)*bunch
		var twig := Color("a0a75d")
		_rod(root-growth*.024,root+growth*size,.0028,twig)
		for p in 7:
			var origin := root+growth*(.034+size*.108*p)
			var out := (flat*(1. if p%2 else -1.)+side*_rng.randf_range(-.1,1.)).normalized()
			var length := _rng.randf_range(.052,.093)*(1.-.038*p)
			var tip := origin+(out*.74+growth*.75)*length
			var lobe := (out*.65-growth*.75).normalized()*.19*length
			var mid := origin.lerp(tip,.45)
			var rib := mid+side*.008
			var color := Color(LEAVES[(tint+p+stem+1)%LEAVES.size()])
			_tri(origin,mid+lobe,rib,color)
			_tri(mid+lobe,tip,rib,color)
			_tri(origin,rib,mid-lobe,color.darkened(.12))
			_tri(mid-lobe,rib,tip,color.darkened(.12))
		if stem==0 or _rng.randf()<.33:
			var buds := Color("d7bfd2") if tint%2 else Color("e7c983")
			for j in 5:
				var base := root+growth*(size-.024+j*.009)
				var bud := base+.013*growth+flat*(.008 if j%2 else -.008)
				var u := flat*.007
				var v := side*.007
				var mid := base.lerp(bud,.56)
				for dir in [u,v,-u,-v]:
					var right: Vector3 = Vector3.UP.cross(dir)
					_tri(base,mid+dir,mid+right,buds)
					_tri(bud,mid+right,mid+dir,buds.lightened(.16))

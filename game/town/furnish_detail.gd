extends RefCounted
## Read GLB face-local dimensions once, as each district caches a model.
## UV and UV2 still carry the supplied print and the exact material ID.
static func prepare(arrays: Array, produce: bool) -> int:
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var ix: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var panel := PackedFloat32Array()
	panel.resize(4*v.size())
	var users := PackedByteArray()
	users.resize(v.size())
	for id in ix:
		users[id] = mini(255,users[id]+1)
	var found := false
	# Six-index isolated rectangles in the supplied boxes. Never bevel
	# arbitrary triangle edges, smooth surfaces or skewed hull planks.
	for i in range(0,ix.size()-5,3):
		var a := ix[i+2]
		if ix[i+4]!=a+3 or ix[i+3]!=ix[i] or ix[i+5]!=ix[i+1]:
			continue
		if not ((ix[i]==a+1 and ix[i+1]==a+2) or (ix[i]==a+2 and ix[i+1]==a+1)):
			continue
		# Adjacent panels can reuse positions, normals and UVs at a seam.
		# Never interpolate one plank's edge coordinates across a neighbour.
		if users[a]!=1 or users[a+1]!=2 or users[a+2]!=2 or users[a+3]!=1:
			continue
		var x := v[a+1]-v[a]
		var y := v[a+2]-v[a]
		var w := x.length()
		var h := y.length()
		if minf(w,h)<.004 or absf(x.dot(y))>.001*w*h:
			continue
		if (v[a]+x+y).distance_squared_to(v[a+3])>1.e-8 or normals[a].dot(normals[a+3])<.999:
			continue
		for j in 4:
			var at := (a+j)*4
			panel[at] = w if (j&1) else 0.
			panel[at+1] = h if (j&2) else 0.
			panel[at+2] = w
			panel[at+3] = h
		found = true
	if produce:
		# The surveyed fruit display uses two ring tessellations. Identify
		# each by its poles rather than by material row or district index.
		for i in v.size():
			if normals[i].y<.99999 or panel[4*i+2]!=0.:
				continue
			for count in [34,62]:
				var last: int = i+count-1
				if last>=v.size() or normals[last].y>-.99999:
					continue
				var span := v[i]-v[last]
				if absf(span.x)+absf(span.z)>.0001 or span.y<.07 or span.y>.26:
					continue
				var phase := fposmod(v[i].dot(Vector3(31.34,43.02,91.71)),TAU)
				for j in range(i,last+1):
					panel[4*j+2] = -2. if count==62 else -1.
					panel[4*j+3] = phase
				found = true
				break
	if not found:
		return 0
	arrays[Mesh.ARRAY_CUSTOM0] = panel
	return Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT


# The three 3.2 m repair boats leave a gap between the ends of the port
# and starboard planks. A fitted stem follows the measured slot from keel
# to gunwale, sampling the finish of each boat's own hull and rail.
static func stem(shape: ArrayMesh, material: Material) -> void:
	var arrays := shape.surface_get_arrays(0)
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ids: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var paint := -1
	var trim := -1
	for j in v.size():
		if v[j].distance_squared_to(Vector3(1.6,.5,.007))<1.e-8:
			paint = int(ids[j].x)
		if v[j].distance_squared_to(Vector3(1.6,1.04,.02))<1.e-8 and int(ids[j].x)!=paint:
			trim = int(ids[j].x)
	if min(paint,trim)<0:
		return
	var builder := SurfaceTool.new()
	builder.begin(Mesh.PRIMITIVE_TRIANGLES)
	builder.set_material(material)
	var heights := [.489,.77,1.022,1.055]
	var widths := [.015,.025,.027,.025]
	for side in [-1.,1.]:
		for level in 3:
			var id := Vector2(trim if level==2 else paint,0)
			for step in 12:
				for c in [0,2,1,1,2,3]:
					var angle: float = (step+(c&1))*TAU/12.
					var ring: int = level+(c>>1)
					builder.set_uv2(id)
					builder.set_uv(Vector2(.04*(step+(c&1))/12.,heights[ring]*.66))
					builder.set_normal(Vector3(cos(angle),0.,sin(angle)))
					builder.add_vertex(Vector3(1.598*side+.016*cos(angle),heights[ring],widths[ring]*sin(angle)))
	builder.commit(shape)


# Each bunch is five 14 mm stems. The stock mesh collapses the tops to
# one point, and the two outer stems miss the rounded head at the bottom.
# Bind them in two staggered rows within the rail and seat all five in the
# head. Keep the source rings, UVs and material rows; rotate their normals
# with each stem. Only the three snow-country variants share this topology.
static func bind_sheaves(arrays: Array) -> void:
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	if points.size() != 852 or normals.size() != 852:
		return
	for bunch in 4:
		var x := -.33 + .22 * bunch
		for stem in 5:
			var start := 36 + 204 * bunch + 34 * stem
			var foot := points[start+18]
			var tie := points[start+27]
			if tie.distance_to(Vector3(x, .55, .05)) > .0001 or foot.distance_to(Vector3(x + (stem-2)*.035, .23, .07)) > .0001:
				return
			var row := 1. if stem % 2 == 0 else -1.
			var base := Vector3(x + (stem-2)*.010, .23, .07 + .007*row)
			var hook := Vector3(x + (stem-2)*.008, .55, .05 + .007*row)
			var axis := tie-foot
			var span := hook-base
			var rotate := Quaternion(axis.normalized(), span.normalized())
			for j in range(start,start+34):
				var delta := points[j]-foot
				var t := delta.dot(axis)/axis.length_squared()
				points[j] = base + t*span + rotate*(delta-t*axis)
				normals[j] = rotate*normals[j]
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals

# The B iron stove in the bamboo district has a single luminous box
# for its window. Its four front corners run down then across, unlike
# the panel layout expected by hearth(). Keep the frame in cast iron.
static func fit_firebox(arrays: Array) -> void:
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var paint: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var panel: PackedFloat32Array = arrays[Mesh.ARRAY_CUSTOM0]
	if v.size()!=810 or panel.size()!=4*v.size() or paint.size()!=v.size():
		return
	if paint[0].x!=3967.:
		return
	for i in range(170,194):
		var p:=v[i]
		if paint[i].x!=615. or absf(absf(p.x)-.155)>.0001 or absf(absf(p.y-.36)-.11)>.0001:
			return
		if absf(absf(p.z-.23)-.01)>.0001:
			return
		if i>=186 and i<190:
			if p.z<.2399 or absf(panel[4*i+2]-.22)>.0001 or absf(panel[4*i+3]-.31)>.0001:
				return
	for i in range(170,194):
		if i<186 or i>=190:
			paint[i]=paint[0]
			continue
		panel[4*i]=v[i].x+.155
		panel[4*i+1]=.47-v[i].y
		panel[4*i+2]=.31
		panel[4*i+3]=.22
	arrays[Mesh.ARRAY_CUSTOM0]=panel
	arrays[Mesh.ARRAY_TEX_UV2]=paint

# The snow hutches have three shelves and a back panel spanning the
# entire case, sharing faces with both stiles. Check the four isolated
# source boxes before fitting the boards into the 40 mm sides.
static func fit_hutch(arrays: Array) -> void:
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	if v.size() != 6802:
		return
	const SHELVES := 3892
	const BACK := SHELVES + 3 * 24
	const END := BACK + 24
	for i in range(SHELVES, END):
		var p := v[i]
		var y := 1.12 + .3 * floorf(float(i-SHELVES)/24.) if i < BACK else .85
		var top := y + .03 if i < BACK else 1.9
		var front := .07 if i < BACK else -.17
		if not is_equal_approx(absf(p.x), .5):
			return
		if not is_equal_approx(p.y, y) and not is_equal_approx(p.y, top):
			return
		if not is_equal_approx(p.z, -.19) and not is_equal_approx(p.z, front):
			return
	for i in range(SHELVES, END):
		var p := v[i]
		if i < BACK:
			p.x = signf(p.x) * .464
			p.z = clampf(p.z, -.174, .066) # 4 mm into the back, clear of its outer face.
		else:
			p.x = signf(p.x) * .468
			p.z = maxf(p.z, -.186)
			p.y = minf(p.y, 1.896)
		v[i] = p
	arrays[Mesh.ARRAY_VERTEX] = v

# These two chair kits have fabric and wood faces exactly on top of one
# another. Keep the post positions. Seat pads overhang by 3 mm, and the
# upholstered back fits into the 40 mm uprights instead of covering them.
static func fit_chair_joints(arrays:Array,key:String):
	var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var paint:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
	if key.begins_with("小方桌和两张凳_"):
		for i in points.size():
			var v:=points[i]
			if int(paint[i].x+.5) not in [88,92,853]:continue
			if absf(absf(v.z)-.2)<.0001 and v.y>=.549:
				v.z=signf(v.z)*.17
				points[i]=v
	else:
		# Two square 400 mm pads, rotated independently. Work around
		# their authored centres, never around the table origin.
		for side in [-1.,1.]:
			var centre:=Vector3.ZERO
			var ids:=PackedInt32Array()
			for i in points.size():
				if int(paint[i].x+.5)==225 and points[i].x*side>0.:
					centre+=points[i]
					ids.append(i)
			if ids.size()!=24:continue
			centre/=float(ids.size())
			for i in ids:
				points[i]+=(points[i]-centre)*Vector3(.015,0.,.015)
	arrays[Mesh.ARRAY_VERTEX]=points

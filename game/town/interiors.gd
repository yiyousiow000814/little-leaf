extends RefCounted

const Crafted=preload("res://terrain/entries/crafted/doors.gd")

# Decode only nearby plans. All meshes, collisions and props share the facade anchor.
# #740 Star tower 176 has four levels at 0, 42, 45.4 and 60 metres.
const STAR_TOWER_HEIGHT := 63.4
const PAINT = preload("res://town/interior.gdshader")
const Furnishing = preload("res://town/furnish.gd")
var furniture = Furnishing.new()
var bank: FileAccess
var district: String
var site: Node3D
var index: Array
var offset: int
var forms: Array
var occupants: Dictionary = {}
var hinges: Dictionary = {}
var joinery
var lights: Array = []
var last := Vector3.INF
var sample := Vector3.INF
var layers: Dictionary = {}
var panel_material := StandardMaterial3D.new()
var edge_material := StandardMaterial3D.new()
var brass := StandardMaterial3D.new()
var initial := {}
var tracks

func setup(scene: Node3D, region: String):
	site = scene
	district = region
	if region=="star":tracks=preload("res://town/star_tracks.gd").new()
	bank = FileAccess.open("res://town/interior_data/"+district+".bin",FileAccess.READ)
	index = JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	offset = bank.get_position()
	preload("res://terrain/places/lookout.gd").cabin(region,index)
	preload("res://terrain/rooms/answers22.gd").levels(region,index)
	if region=="star":preload("res://terrain/places/star_fronts.gd").fit(index)
	if region=="sylvan":preload("res://terrain/places/sylvan.gd").room(index)
	if region=="snow":preload("res://terrain/rooms/snow_school.gd").fit(index)
	if region in ["crane","sheaves"]:
		var levels:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/shelter_grade.json"))["levels"][region]
		for plan in index:
			if levels.has(plan[0]):
				plan[2]=levels[plan[0]]
	var box := BoxMesh.new()
	box.size = Vector3.ONE
	var post := CylinderMesh.new()
	post.height = 1.
	post.radial_segments = 32
	post.rings = 0
	var orb := SphereMesh.new()
	orb.radial_segments = 32
	orb.rings = 16
	var shade := CylinderMesh.new()
	shade.height = 1.
	shade.top_radius = .18
	shade.bottom_radius = .5
	shade.radial_segments = 36
	forms = [box,post,_wedge(),orb,shade]
	var mat := ShaderMaterial.new()
	mat.shader = PAINT
	for mesh in forms:
		mesh.surface_set_material(0,mat)
	panel_material.albedo_color = Color("b58555")
	edge_material.albedo_color = Color("805134")
	brass.albedo_color = Color("d9a055")
	brass.metallic = .56
	brass.roughness = .34
	if "homes" in site:
		for key in site.homes:
			initial[key] = site.homes[key].global_transform.affine_inverse()
	for i in 4:
		var lamp := OmniLight3D.new()
		lamp.light_color = Color("ffe2b4")
		lamp.omni_range = 4.75
		lamp.light_energy = 1.6
		lamp.visible = false
		site.add_child(lamp)
		lights.append(lamp)

func _wedge() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pts = [Vector3.ZERO,Vector3.RIGHT,Vector3.FORWARD]
	st.set_smooth_group(-1)
	for i in [0,1,2,5,4,3, 0,3,4,4,1,0, 1,4,5,5,2,1, 2,5,3,3,0,2]:
		st.add_vertex(pts[i%3]+Vector3.UP*(.5 if i<3 else -.5))
	st.generate_normals()
	return st.commit()

var stair_bank: FileAccess
var stair_index: Dictionary
var stair_offset: int
var entry_bank: FileAccess
var entry_index: Dictionary
var entry_offset: int

# Only corrected buildings need a second compressed payload. The original
# plan remains the authoritative anchor and index for room streaming.
func _payload(plan: Array) -> PackedByteArray:
	if district=="leaf" and plan[0]=="864":return preload("res://terrain/places/restaurant864.gd").new().floor_data
	var updated:=preload("res://terrain/rooms/answers22.gd").payload(district,plan[0])
	if not updated.is_empty():return updated
	if district=="star" and plan[0] in ["13307","1330702"]:
		return preload("res://terrain/places/star_lift.gd").patch(plan[0])
	if stair_bank == null:
		stair_bank = FileAccess.open("res://town/stair_fixes.bin",FileAccess.READ)
		if stair_bank:
			stair_index = JSON.parse_string(stair_bank.get_buffer(stair_bank.get_32()).get_string_from_utf8())
			stair_offset = stair_bank.get_position()
	var address := district + "/" + str(plan[0])
	if district == "star" or district == "snow" or district == "oasis":
		if entry_bank == null:
			entry_bank = FileAccess.open("res://town/entry_rooms.bin",FileAccess.READ)
			entry_index = JSON.parse_string(entry_bank.get_buffer(entry_bank.get_32()).get_string_from_utf8())
			entry_offset = entry_bank.get_position()
		var entry = entry_index.get(address)
		if entry != null and int(entry[3]) == int(plan[10]) and int(entry[4]) == int(plan[9]):
			entry_bank.seek(entry_offset + int(entry[0]))
			return entry_bank.get_buffer(int(entry[1])).decompress(int(entry[2]),FileAccess.COMPRESSION_DEFLATE)
	var patch = stair_index.get(address)
	if patch != null and int(patch[3]) == int(plan[10]) and int(patch[4]) == int(plan[9]):
		stair_bank.seek(stair_offset + int(patch[0]))
		return stair_bank.get_buffer(int(patch[1])).decompress(int(patch[2]),FileAccess.COMPRESSION_DEFLATE)
	bank.seek(offset+int(plan[8]))
	return bank.get_buffer(int(plan[9])).decompress(int(plan[10]),FileAccess.COMPRESSION_DEFLATE)

# Legacy interior_bake.wall placed the head centre on the post tops,
# overlapping their visible faces by 34.5 mm and the leaf by 16.5 mm.
# Match the complete trim assembly, including rotated and raised openings.
static func _fit_header(rows: PackedFloat32Array, k: int):
	var a := k-40
	var b := k-20
	for i in [a,b]:
		if not is_equal_approx(Vector2(rows[i],rows[i+8]).length(),.055):return
		if not is_equal_approx(Vector2(rows[i+2],rows[i+10]).length(),.165):return
		if absf(rows[i+7]+rows[i+5]*.5-rows[k+7])>.0001:return
		if roundi(rows[i+15]*255.)!=12:return
	if not is_equal_approx(Vector2(rows[k+2],rows[k+10]).length(),.165):return
	if absf(rows[a+3]+rows[b+3]-2.*rows[k+3])>.0001:return
	if absf(rows[a+11]+rows[b+11]-2.*rows[k+11])>.0001:return
	# Door leaf height is opening minus 18 mm. Leave 3 mm above it.
	for i in [a,b]:
		rows[i+5]-=.015
		rows[i+7]-=.0075
	rows[k+7]+=rows[k+5]*.5-.015

# The legacy stair baker embeds the hardwood nosing halfway into the tread.
# The exposed ends of the two boxes were coplanar. Fit the strip between the
# ends and keep its top relief clear. Only the decorative strip changes.
static func _fit_nosing(rows: PackedFloat32Array, k: int):
	var tread := k - 20
	var old := is_equal_approx(rows[k+5], .036)
	if not is_equal_approx(rows[tread+5], .184 if old else .204):return
	if not is_equal_approx(rows[k+10], .031 if old else .02):return
	if rows[k] < .25 or not is_equal_approx(rows[k], rows[tread]):return
	if not is_equal_approx(rows[k+3], rows[tread+3]):return
	if rows[k+8] != 0. or rows[tread+8] != 0.:return
	var run := rows[tread+10] - (.003 if old else 0.)
	if absf(absf(rows[k+11] - rows[tread+11]) - .5*run) > .0001:return
	var top := rows[tread+7] + .5*rows[tread+5]
	if absf(top - rows[k+7] - (.017 if old else .023)) > .0001:return
	rows[k] -= .008
	if old:
		# There was only 1 mm above the board and 17 mm embedded into it.
		# Preserve the front edge, seat 4 mm into the riser instead.
		rows[k+10] -= .013
		rows[k+11] += signf(rows[k+11] - rows[tread+11]) * .0065
		rows[k+7] += .003

# Legacy straight flights have paired 184 mm boards and 36 mm lips.
# The rise varies by storey. Read it from adjacent boards on the same
# run, keeping every top, lip and original collision transform in place.
static func _seat_flights(rows: PackedFloat32Array) -> PackedFloat32Array:
	var visual := PackedFloat32Array()
	for k in range(0,rows.size()-60,20):
		if not is_equal_approx(rows[k+5],.184) or not is_equal_approx(rows[k+25],.036):continue
		var next := k+40
		if not is_equal_approx(rows[next+5],.184) or not is_equal_approx(rows[next+25],.036):continue
		if rows[k] < .25 or rows[k]!=rows[next] or rows[k+3]!=rows[next+3]:continue
		if rows[k+8]!=0. or rows[k+10]!=rows[next+10]:continue
		if absf(absf(rows[next+11]-rows[k+11])+.003-rows[k+10])>.0001:continue
		var rise := rows[next+7]-rows[k+7]
		if rise<=rows[k+5]+.0001 or rise>.23:continue
		if visual.is_empty():visual=rows.duplicate()
		# Each pair also supplies the first board above the landing.
		for i in [k,next]:
			visual[i+7]=rows[i+7]-(rise-rows[i+5])*.5
			visual[i+5]=rise
	return rows if visual.is_empty() else visual


# The chair rail is centred at the panel top. At window and door reveals
# their end grain overlays by half the rail height in both orientations.
static func _fit_rail(rows: PackedFloat32Array, k: int):
	var lower := k - 20
	if not is_equal_approx(rows[lower+5], .95):return
	if absf(rows[lower+7]+.475-rows[k+7]) > .0001:return
	if not is_equal_approx(Vector2(rows[k+2],rows[k+10]).length(), .049):return
	if not is_equal_approx(Vector2(rows[lower+2],rows[lower+10]).length(), .026):return
	for j in [0,3,8,11]:
		if absf(rows[k+j] - rows[lower+j]) > .0001:return
	rows[lower+5] -= .0235
	rows[lower+7] -= .01175
	# The nearest curtain fold is 30 mm off the plaster. The centre
	# of this rail sits 14 mm out; leave the fold room to fall past it.
	rows[k+2] *= .031/.049
	rows[k+10] *= .031/.049

# Plinth 0, deck 2 mm, room finish 4 or 5 mm, carpets start at 6 mm.
# Retain shared collider / visual transforms including triangular infill.
static func _prepare_surfaces(rows: PackedFloat32Array, kind: int, inset_lining: bool):
	for k in range(0,rows.size(),20):
		var thickness := rows[k+5]
		if kind==0 and k>=20 and (is_equal_approx(thickness,.036) or is_equal_approx(thickness,.034)):
			_fit_nosing(rows,k)
		if kind==0 and k>=20 and is_equal_approx(thickness,.047):
			_fit_rail(rows,k)
		if kind==0 and k>=40 and is_equal_approx(thickness,.069):
			_fit_header(rows,k)
		if absf(thickness-.17)<.0001 and absf(rows[k+7]+.085)<.0001:
			rows[k+7]+=.002
		# A 38 mm finishing panel cut to the stairwell's exact outline
		# shows its side through the 140 mm slab. Recess just its edge.
		if inset_lining and kind==0 and is_equal_approx(thickness,.038) and rows[k+7]>2.:
			if rows[k]>.1 and rows[k+10]>.1 and rows[k+2]==0. and rows[k+8]==0.:
				rows[k]-=.012
				rows[k+10]-=.012
		# The baker splits floors and ceilings around stairs and thresholds.
		# Keep a common plan-space pattern across strips. Only single-colour
		# finishes have spare custom channels. Never anchor paint to world XYZ.
		if kind != 0 or thickness > .171 or rows[k] <= 0. or rows[k+10] <= 0.:
			continue
		if rows[k+2] != 0. or rows[k+8] != 0.:
			continue
		if roundi(rows[k+15]*255.) in [0,1,3,12] and (is_equal_approx(thickness,.17) or is_equal_approx(thickness,.016) or is_equal_approx(thickness,.053)):
			rows[k+16]=rows[k+3]
			rows[k+17]=rows[k+11]
			rows[k+19]=0.

# Local centre of the surveyed tapered lighthouse shells, measured from the
# front of the plan. No world coordinates, so the lighting moves with the house.
const TOWER_DEPTH := {"2511":5., "2508":4.5, "2501":3.5, "2505":3.5,
	"2498":3.5, "2495":3., "13454":3.5, "13455":3., "13439":3.5}

# The 38 mm veneer is partly boxes (already recessed above), partly
# triangular wedges. Keep the latter 6 mm inside the cut too. The
# opening of tower 2511 spans local x -0.30..1.70 and z -6..-4.
static func _lining_corner(p: Vector2) -> Vector2:
	var d := p - Vector2(.7, -5.)
	if maxf(absf(d.x), absf(d.y)) <= 1.0001:
		if absf(absf(d.x)-1.) < .0001:
			p.x += signf(d.x)*.006
		if absf(absf(d.y)-1.) < .0001:
			p.y += signf(d.y)*.006
	return p

static func _inset_tower_lining(rows: PackedFloat32Array):
	for k in range(0, rows.size(), 20):
		if not is_equal_approx(rows[k+5], .038) or rows[k+7]<2.:
			continue
		var origin := Vector2(rows[k+3], rows[k+11])
		var a := _lining_corner(origin)
		var b := _lining_corner(origin + Vector2(rows[k],rows[k+8]))
		var c := _lining_corner(origin - Vector2(rows[k+2],rows[k+10]))
		rows[k]=b.x-a.x
		rows[k+8]=b.y-a.y
		rows[k+2]=a.x-c.x
		rows[k+10]=a.y-c.y
		rows[k+3]=a.x
		rows[k+11]=a.y

static func _tower_plaster(rows: PackedFloat32Array, depth: float, heading: float):
	for k in range(0,rows.size(),20):
		# The wedge triangulation must not rotate the floor finish on each
		# triangle. Keep 70 mm wooden stair treads independently oriented.
		var motif:=roundi(rows[k+15]*255.)
		if is_equal_approx(rows[k+5],.14) and motif in [0,1,3]:
			rows[k+16]=rows[k+3]
			rows[k+17]=rows[k+11]
			rows[k+18]=heading
			rows[k+19]=-2.
		if motif!=5 or rows[k+5]<.15:continue
		var a:=Vector2(rows[k],rows[k+8])
		var b:=Vector2(rows[k+2],rows[k+10])
		var offset:=Vector2(rows[k+3],rows[k+11]+depth)
		var det:=a.cross(b)
		if absf(det)<.00001 or offset.length()<depth*.48:continue
		# Express the radial offset in this wedge's own basis. Do not modify
		# the collider or the cut faces at window and door returns.
		rows[k+16]=offset.cross(b)/det
		rows[k+17]=a.cross(offset)/det
		rows[k+18]=0.
		# The 30 mm plaster return at the entry ends in a sharp inside corner.
		# Tag the common endpoint of the return and jamb for a rounded arris.
		if absf(offset.x)<.55 and rows[k+7]<1.3 and rows[k+5]>2.:
			if a.length()<.055 and absf(a.y)<.001 and absf(b.x+a.x)<.001:rows[k+18]=1.
			if b.length()<.055 and absf(b.y)<.001 and absf(b.x+a.x)<.001:rows[k+18]=2.
		rows[k+19]=-1.

# Repair shop 17652 has a square 1.90 m well. The circular cut ends
# 80 to 280 mm before the landing, leaving a hole past its last tread.
# Return each tread's outer lip to that floor without moving its riser.
static func _spiral_return(rows: PackedFloat32Array, solids: Array):
	for span in [[32,3.2],[62,6.14]]:
		var rim := []
		for index in [span[0],span[0]+1]:
			var k: int = index*20
			if k+20>rows.size() or absf(rows[k+7]+rows[k+5]*.5-span[1])>.001:return
			var c:=Vector2(rows[k+3],rows[k+11])
			for p in [c,c+Vector2(rows[k],rows[k+8]),c-Vector2(rows[k+2],rows[k+10])]:
				if p.y> -5.4 and p.x< -2.5 and not rim.any(func(q):return q.distance_to(p)<.001):
					rim.append(p)
		assert(rim.size()==2)
		rim.sort_custom(func(p,q):return p.x<q.x)
		var a:Vector2=rim[0]
		var b:Vector2=rim[1]
		var e:=Vector2(a.x,-5.)
		var f:=Vector2(-2.35,-5.)
		var c:=Vector2(-2.3665,-5.9092)
		for tri in [[a,e,b],[b,e,f],[b,f,c]]:
			var p:Vector2=tri[0]
			var u:Vector2=tri[1]-p
			var v:Vector2=p-tri[2]
			var k:int=span[0]*20
			var extra:=rows.slice(k,k+20)
			extra[0]=u.x
			extra[8]=u.y
			extra[2]=v.x
			extra[10]=v.y
			extra[3]=p.x
			extra[11]=p.y
			solids.append([2,rows.size()/20])
			rows.append_array(extra)

func _bind(plan: Array, parent: Node3D):
	var id: String = plan[0]
	var house := Node3D.new()
	house.name = "Interior_"+id
	parent.add_child(house)
	house.add_to_group("world_interiors")
	var axis := Vector3(plan[4],0,plan[5]).normalized()
	var pose := Transform3D(Basis(axis,Vector3.UP,axis.cross(Vector3.UP)),Vector3(plan[1],plan[2],plan[3]))
	var key := _anchor(id)
	if initial.has(key):
		house.transform = initial[key] * pose
	else:
		house.global_transform = pose
	occupants[id] = house
	var data := _payload(plan)
	var cursor := 4+data.decode_u32(0)
	var config = JSON.parse_string(data.slice(4,cursor).get_string_from_utf8())
	var batches = {}
	for kind in forms.size():
		var count := int(config[0][kind])
		if count==0:
			continue
		var geometry := MultiMesh.new()
		geometry.transform_format = MultiMesh.TRANSFORM_3D
		geometry.use_colors = true
		geometry.use_custom_data = true
		geometry.mesh = forms[kind]
		geometry.instance_count = count
		var rows := data.slice(cursor,cursor+count*80).to_float32_array()
		if kind==0 and district=="canopy" and preload("res://terrain/hand/canopy_linings.gd").WALLS.has(plan[0]):
			# Carry the inside log courses through door and window cuts.
			for i in range(0,rows.size(),20):
				if roundi(rows[i+15]*255.)!=5:continue
				var color=Color(rows[i+12],rows[i+13],rows[i+14]).to_rgba32() >> 8
				if not color in preload("res://terrain/hand/canopy_linings.gd").WALLS[plan[0]]:continue
				rows[i+15]=16./255.
				rows[i+19]=rows[i+7]-(2.95 if rows[i+7]>2.95 else 0.)
		if district=="breeze" and id=="16693" and config[0]==[1.,3.,0.,1.,1.]:
			# Raise the pendant and its light together above the walking line.
			if kind==0:config[2][0][1]+=.98
			if kind in [1,3,4]:
				for i in range(7,rows.size(),20):rows[i]+=.98
				if kind==1:
					rows[5]+=.36
					rows[7]+=.18
		if kind==0 and district=="huwei" and id=="11979":
			rows[24*20+5]=.676
			rows[24*20+7]=.338
			rows[25*20+7]=.681
		if kind==0 and district=="qiaotou" and id=="2012":
			# Match the inner wainscot to the new counter reveal.
			rows[65*20+5]=.30
			rows[65*20+7]=.155
			rows[66*20+7]=.313
		if kind == 0 and district in ["kasa","star","wheat"]:
			preload("res://terrain/rooms/turn_joints.gd").fit(rows,district,id)
		if district=="star" and id=="2412" and kind==0:
			preload("res://terrain/rooms/star_landing.gd").sill(rows,config[1])
		if district=="star" and id=="13343" and kind==2:
			preload("res://terrain/rooms/star_landing.gd").fit(rows)
		if kind == 0 or kind == 2:
			_prepare_surfaces(rows, kind, district in ["outland","cape","depots"])
		if district=="star" and kind==0:
			preload("res://terrain/rooms/spiral_landing.gd").ground(rows,id)
		if district=="outland" and kind==2 and TOWER_DEPTH.has(id):
			if id=="2511": _inset_tower_lining(rows)
			_tower_plaster(rows,TOWER_DEPTH[id],atan2(house.global_basis.x.z,house.global_basis.x.x))
		if district=="cloud" and id=="2286" and kind==0:
			# Move the dado and skirting from the former west window
			# to the new south window. Keep the opening clear to 2.35 m.
			for j in [0,1]:
				var k=(90+j)*20
				rows[k+8]= -1.36
				rows[k+11]= -2.18
				k+=40
				rows[k+8]= -4.927
				rows[k+11]= -6.5035
				k+=40
				rows[k]= -1.17
				rows[k+3]=1.22
				rows[k+8]=0.
				rows[k+10]= -rows[k+2]
				rows[k+2]=0.
				rows[k+11]= -.4
		if district=="outland" and id in ["1933","1951"]:preload("res://terrain/outland/platform_well.gd").room(id,rows,kind)
		if district=="outland" and kind==1:preload("res://terrain/outland/station_jamb.gd").room(id,rows)
		if district=="leaf" and id=="17652" and kind==2:
			_spiral_return(rows,config[1])
			geometry.instance_count=rows.size()/20
		elif kind==2:
			preload("res://terrain/rooms/spiral_landing.gd").fit(district+"/"+id,rows,config[1],house.global_basis.x)
			if district=="crane":preload("res://terrain/rooms/crane_landings.gd").fit(id,rows,config[1],house.global_basis.x)
			geometry.instance_count=rows.size()/20
		if kind==0 or kind==2:geometry.instance_count=preload("res://terrain/rooms/junctions.gd").fit(district,id,kind,rows,config[1],house)
		if district=="star" and id=="2350" and kind==2 and count==29908 and config[3].is_empty():
			preload("res://terrain/rooms/hospital.gd").new().mount(house,forms[kind].surface_get_material(0),brass)
			batches[kind]=rows
			cursor+=count*80
			continue
		var visual := _seat_flights(rows) if kind==0 else rows
		if district=="outland" and TOWER_DEPTH.has(id):
			visual=preload("res://terrain/outland/beacon.gd").unhang(id,visual,kind,config[2])
			if visual.is_empty():
				batches[kind]=rows
				cursor+=count*80
				continue
			geometry.instance_count=visual.size()/20
		if district=="leaf" and kind==0:
			if id=="864":
				visual=preload("res://terrain/places/restaurant864.gd").oak_step(house,visual,forms[0].surface_get_material(0))
			visual=preload("res://terrain/places/station_detail.gd").wainscot(id,visual)
			visual=preload("res://terrain/rooms/decor/prints.gd").mount(id,visual)
			geometry.instance_count=visual.size()/20
		if district in ["wheat","luoyu","qiaotou"] and id in Crafted.INDOOR and kind==0:
			visual=Crafted.without_trim(visual,config[3])
			geometry.instance_count=visual.size()/20
		geometry.buffer = visual
		cursor += count*80
		var batch := MultiMeshInstance3D.new()
		# The emitter is inside a globe, shade and two circular caps.
		# Keep shadows on unrelated objects that share a primitive.
		if kind in [1,3,4] and district=="wheat" and id in ["11042","11045","11047","11050","11052"]:
			var fittings:=PackedFloat32Array()
			var other:=PackedFloat32Array()
			for offset in range(0,visual.size(),20):
				var t=Vector3(visual[offset+3],visual[offset+7],visual[offset+11])
				var hanging=false
				for point in config[2]:
					if Vector2(t.x-point[0],t.z-point[2]).length()<.012 and absf(t.y-point[1])<.65:
						hanging=true
						break
				if hanging:fittings.append_array(visual.slice(offset,offset+20))
				else:other.append_array(visual.slice(offset,offset+20))
			if not fittings.is_empty():
				batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				if not other.is_empty():
					var rest=MultiMeshInstance3D.new()
					rest.multimesh=geometry.duplicate()
					rest.multimesh.instance_count=other.size()/20
					rest.multimesh.buffer=other
					house.add_child(rest)
					geometry.instance_count=fittings.size()/20
					geometry.buffer=fittings
		batch.multimesh = geometry
		house.add_child(batch)
		batches[kind] = rows
	assert(cursor==data.size())
	if district=="snow":preload("res://terrain/rooms/stair_life.gd").place(house,district,id,batches)
	var triangles = PackedVector3Array()
	for pair in config[1]:
		if pair.size()==5:
			var a := Vector3(pair[0],pair[4],-pair[1])
			var b := Vector3(pair[2],pair[4],-pair[3])
			triangles.append_array(PackedVector3Array([a,b,a+Vector3.UP,b,b+Vector3.UP,a+Vector3.UP]))
			continue
		var kind := int(pair[0])
		# Read the same row-major transform even with a headless rendering server.
		var r: PackedFloat32Array = batches[kind]
		var k := int(pair[1])*20
		var m := Transform3D(Vector3(r[k],r[k+4],r[k+8]),
			Vector3(r[k+1],r[k+5],r[k+9]),Vector3(r[k+2],r[k+6],r[k+10]),
			Vector3(r[k+3],r[k+7],r[k+11]))
		triangles.append_array(m * forms[kind].get_faces())
	if not triangles.is_empty():
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(triangles)
		var collision := CollisionShape3D.new()
		collision.shape = shape
		var body := StaticBody3D.new()
		body.add_child(collision)
		house.add_child(body)
	layers[id] = []
	for p in config[2]:
		layers[id].append(Vector3(p[0],p[1],p[2]))
	if district=="leaf" and id=="864":
		# The interior origin is at the door, 4.96 m ahead of the
		# joinery origin. Match the two actual shades, facing down.
		for x in [-2.81,2.82]:
			var table_light:=SpotLight3D.new()
			table_light.name="DiningPendant"
			table_light.position=Vector3(x,1.78,-1.06)
			table_light.rotation.x=-PI*.5
			table_light.light_color=Color("ffd180")
			table_light.spot_angle=65.
			table_light.spot_angle_attenuation=.47
			table_light.spot_range=2.55
			table_light.light_energy=.84
			table_light.distance_fade_enabled=true
			table_light.distance_fade_begin=10.
			table_light.distance_fade_length=4.
			house.add_child(table_light,true)
	if district=="resin" and id=="2121":
		layers[id]=preload("res://terrain/places/lookout.gd").lamps(house)
	hinges[id] = []
	var crafted:bool=district in ["wheat","luoyu","qiaotou"] and id in Crafted.INDOOR
	for q in ([] if crafted else config[3]):
		var pivot := Node3D.new()
		pivot.position = Vector3(q[0],q[1],q[2])
		pivot.rotation.y = q[3]*PI*.5
		pivot.position -= pivot.basis.x*(q[4]*.5-.006)
		house.add_child(pivot)
		var leaf := Node3D.new()
		pivot.add_child(leaf)
		var width = q[4]-.012
		var h = q[5]-.018
		_panel(leaf,Vector3(width*.5,h*.5,0),Vector3(width,h,.04),panel_material)
		for x in [.056,width-.056]:
			_panel(leaf,Vector3(x,h*.5,0),Vector3(.09,h,.055))
		for y in [.085,h*.48,h-.072]:
			_panel(leaf,Vector3(width*.5,y,0),Vector3(width-.202,.105,.055))
		var grip := minf(1.,h*.52)
		if district=="leaf" and id in preload("res://terrain/rooms/decor/station.gd").STREET:
			if not joinery:joinery=preload("res://terrain/rooms/decor/joinery.gd").new()
			joinery.fit(leaf,id,width,h,grip)
		else:
			_panel(leaf,Vector3(width-.078,grip,0),Vector3(.045,.053,.142),brass)
			for side in [-1.,1.]:
				_panel(leaf,Vector3(width-.126,grip,side*.078),Vector3(.144,.039,.038),brass)
		for y in [.21,h-.24]:
			var pin := MeshInstance3D.new()
			pin.mesh = forms[1]
			pin.material_override = brass
			pin.scale = Vector3(.02,.112,.02)
			pin.position = Vector3(-.002,y,.023)
			leaf.add_child(pin)
		leaf.set_meta("swing",0.)
		if district in ["outland","depots"] and q[6]==1:
			leaf.set_meta("reverse",true)
		hinges[id].append(leaf)
	if crafted:Crafted.inside(house,id,hinges[id],config[3])
	else:furniture.fit_hinges(hinges[id],district,id)
	furniture.place(house,district,id,tracks)
	# Stalls, chair groups and dividers with navigable gaps. The broad
	# furniture box would close the passage across the entire grouping.
	const EXACT_AISLES := {
		"antler":["16623"], "cloud":["14","17453","8188"],
		"oasis":["9457"], "sheaves":["7986"], "snowgate":["2312"], "star":["20022"],
	}
	if EXACT_AISLES.has(district) and id in EXACT_AISLES[district]:
		for piece in house.get_children():
			if piece is MeshInstance3D:piece.set_meta("use_geometry",true)
	if tracks:tracks.mount(id,house)
	if district=="star" and id=="1330702":
		preload("res://terrain/places/star_lift.gd").stations(house)
	if district=="star" and id=="13307":
		for piece in house.get_children():
			if not piece is MeshInstance3D:continue
			if piece.position.distance_to(Vector3(27.2,5.,-15.1))<.01:piece.position.x=25.68
			if piece.position.distance_to(Vector3(31.6,5.,-15.1))<.01:piece.position.x=29.99

func _panel(parent: Node3D, p: Vector3, size: Vector3, finish: Material = null):
	var part := MeshInstance3D.new()
	part.mesh = forms[0]
	part.material_override = edge_material if finish == null else finish
	part.scale = size
	part.position = p
	parent.add_child(part)

# Maintain stable light assignments when the camera crosses a room boundary.
# Fade a retiring bulb before reusing its slot. Never move a lit shadow caster.
var targets := []
var strengths := []
var last_light_frame := -1
var sampled_fraction := -1.

func _lighting(eye: Vector3, dt: float):
	if strengths.is_empty():
		for lamp in lights:
			strengths.append(lamp.light_energy)
			lamp.light_energy = 0.
	var fraction: float = site.get_node("/root/Quality").amount("lamps")
	if eye.distance_squared_to(sample)>.014 or sampled_fraction!=fraction:
		sampled_fraction=fraction
		var nearest := []
		for id in occupants:
			for p in layers[id]:
				var pos: Vector3 = occupants[id].to_global(p)
				var dist := pos.distance_squared_to(eye)
				if dist>=56. or absf(pos.y-eye.y)>=2.4:
					continue
				for lamp in lights:
					if lamp.visible and lamp.global_position==pos:
						dist*=.80
						break
				nearest.append([dist,pos])
		nearest.sort_custom(func(a,b):return a[0]<b[0])
		targets.clear()
		# Keep the nearest emitters. The lamp fixtures and glowing bulbs never disappear.
		var allowed := ceili(mini(lights.size(),nearest.size())*fraction)
		for i in allowed:
			targets.append(nearest[i][1])
		sample = eye
	var missing = targets.duplicate()
	for i in lights.size():
		var bulb = lights[i]
		if not bulb.visible:
			continue
		var pos: Vector3 = bulb.global_position
		var index = missing.find(pos)
		if index==-1:
			bulb.light_energy=move_toward(bulb.light_energy,0.,dt*strengths[i]*4.)
			if bulb.light_energy<=.001:
				bulb.visible=false
		else:
			missing.remove_at(index)
			var attenuation = (1.-smoothstep(5.2,7.45,eye.distance_to(pos))) * (1.-smoothstep(1.72,2.4,absf(pos.y-eye.y)))
			bulb.light_energy=move_toward(bulb.light_energy,strengths[i]*attenuation,dt*strengths[i]*4.)
	for i in lights.size():
		if missing.is_empty():break
		var lamp = lights[i]
		if not lamp.visible:
			lamp.global_position = missing.pop_front()
			if district=="star":
				lamp.light_color=Color("ffe2b4")
				for id in preload("res://terrain/night/star_arcade.gd").FRONTS:
					if occupants.has(id) and occupants[id].to_local(lamp.global_position).y<3.2:
						for p in layers[id]:
							if occupants[id].to_global(p)==lamp.global_position:
								lamp.light_color=Color("ffd180")
								break
			if district=="leaf":
				var dining:=false
				if occupants.has("864"):
					for p in layers["864"]:
						if occupants["864"].to_global(p)==lamp.global_position:
							dining=true
							break
				lamp.set_meta("dining",dining)
				lamp.light_color=Color("ffd180") if dining else Color("ffe2b4")
			lamp.light_energy = 0.
			lamp.visible = true

func focus(eye: Vector3):
	if eye.distance_squared_to(last)>.36:
		_stream(eye)
		last = eye
		sample = Vector3.INF
	var frame := Engine.get_process_frames()
	if last_light_frame==frame:
		return
	last_light_frame=frame
	_lighting(eye,site.get_process_delta_time())
	for id in occupants:
		if tracks:tracks.tick(id,occupants[id],eye,site.get_process_delta_time())
		for leaf in hinges[id]:
			var d: Vector3 = leaf.get_parent().to_local(eye)
			var open = abs(d.z)<1.76 and abs(d.x-.47)<1.17 and d.y>0 and d.y<2.3
			var swing := move_toward(float(leaf.get_meta("swing")),1. if open else 0.,site.get_process_delta_time()*1.97)
			leaf.set_meta("swing",swing)
			leaf.rotation.y = smoothstep(0.,1.,swing)*PI*.486*(-1. if leaf.has_meta("reverse") else 1.)

func _stream(eye:Vector3):
	var nearby = []
	for plan in index:
		var key: String = _anchor(plan[0])
		var probe := eye
		if initial.has(key):
			probe = (site.homes[key].global_transform * initial[key]).affine_inverse() * eye
		var dy := probe.y-float(plan[2])
		var high := float(plan[19]) if district in ["outland","depots"] else float(plan[11])*4.
		if district=="star" and plan[0]=="176":high=STAR_TOWER_HEIGHT
		if district=="oldcity" and plan[0]=="82":high=33.2 # #740 fourth flight ends at 28.50 m
		if district=="crane":high=preload("res://terrain/rooms/crane_landings.gd").DECK.get(plan[0],high)
		if dy < -3. or dy > 5.+high:
			continue
		var x := probe.x-float(plan[1])
		var z := probe.z-float(plan[3])
		var a := float(plan[4])
		var b := float(plan[5])
		var u := x*a+z*b
		var v := x*b-z*a
		u -= clampf(u,plan[15],plan[17])
		# The through-lifts project 5 m in front of the upper lobby.
		var low_v = 12.7 if district=="star" and plan[0]=="1330702" else plan[16]
		v -= clampf(v,low_v,plan[18])
		var distance := u*u+v*v
		# At the Leaf bend the opposite pavement is ~10 m from the
		# display. Keep the actual furnished shop within the four-room cap.
		var display:=district=="leaf" and str(plan[0])=="864"
		# Keep the opposite shop furnished from a 1.7 m street view.
		var arcade:=district=="star" and str(plan[0]) in preload("res://terrain/night/star_arcade.gd").FRONTS
		var reach:=14. if display or arcade else 7.
		if occupants.has(plan[0]):reach+=2.
		if distance < reach*reach:
			nearby.append([distance,plan])
	nearby.sort_custom(func(a,b):return a[0]<b[0])
	var present = {}
	for i in mini(nearby.size(),4):
		var plan: Array = nearby[i][1]
		var id: String = plan[0]
		present[id] = true
		if not occupants.has(id):
			var parent = site.homes.get(_anchor(id),site) if "homes" in site else site
			_bind(plan,parent)
	for id in occupants.keys():
		if not present.has(id):
			occupants[id].queue_free()
			occupants.erase(id)
			hinges.erase(id)
			if tracks:tracks.live.erase(id)
			layers.erase(id)

func _anchor(id: String) -> String:
	var key := id.get_slice("_",0)
	if district=="kasa" and not initial.has(key) and key.ends_with("1") and key.length()==4:
		return key.left(3)
	if not initial.has(key) and key.is_valid_int() and (key.length() >= 6 or district=="canopy" and key in ["5401","5402","5403"]):
		var main := str(int(int(key) / 100.0))
		if initial.has(main):
			return main
	return key

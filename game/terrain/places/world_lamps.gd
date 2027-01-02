extends Node3D
## The whole continuous world shares one pool. Street fixtures, night dots
## and projected pavement light never compete with windows or porch lamps.
const DATA := "res://terrain/places/world_lamps.json"
const MAX_REAL := 12
const REAL_END := 45.
const POOL_END := 150.
const BLEND := 8.
const CELL := 128.
const WARM := Color("ffcf89")
const POWER := 2.05
# The raised posts stand 4.6 to 5.1 m over the road, the authored numbers
# belong to the first, lower ones. Without this no pool reaches the paving.
const RAISED_POWER := 2.6
const RAISED_REACH := 1.2
const LOW_POWER := 1.5
var geometry
var models
var styles: Dictionary = {}
# The first N emitter slots correspond one-to-one to the N fixtures.
# A second source in a GLB consumes another slot in the same light budget,
# but never produces a second distant sprite, post, or collision body.
var emitters := PackedVector3Array()
var owner_index := PackedInt32Array()
# Preserve the existing staggered switch-on phase when the 21 old Oasis
# station rows retire. Their source-order holes are not visible fixtures.
var source_phase_indices := PackedInt32Array()
var photometry := {}
var patterned := {}
var projectors := {}
var slit_frames := {}
var compat_slits := RenderingServer.get_current_rendering_method()=="gl_compatibility"

var b20_paint: ShaderMaterial
const B20_VARIANTS=preload("res://terrain/places/b20_variants.gd")
const B20_SELECTION=preload("res://terrain/places/b20_selection.gd")
var b20_receivers: Dictionary={}
var b20_station_shader:Shader
var b20_land_shader:Shader
var b20_land_checked:=false
var b20_land_valid:=false
var b20_station_instance:WeakRef
var b20_land_area:=Rect2()
var b20_land_extents:Array[Rect2]=[]
var b20_station_needed:=false
var b20_slot_state:Array=[[],[]]

func register_b20_receiver(mat:ShaderMaterial):
	b20_receivers[mat.get_instance_id()]=weakref(mat)
	if compat_slits:mat.set_shader_parameter("b20_mask",projection("slit"))
	for slot in 2:
		write_b20_slot(mat,slot,b20_slot_state[slot])
	_dirty=true

func write_b20_slot(mat:ShaderMaterial,slot:int,entry:Array):
	mat.set_shader_parameter("b20_origin"+str(slot),entry[0] if not entry.is_empty() else Vector4.ZERO)
	if not entry.is_empty():
		mat.set_shader_parameter("b20_axis"+str(slot),entry[1])
		mat.set_shader_parameter("b20_chroma"+str(slot),entry[2])

func update_b20_slot(slot:int,entry:Array):
	if entry==b20_slot_state[slot]:return
	b20_slot_state[slot]=entry
	for key in b20_receivers.keys():
		var mat=b20_receivers[key].get_ref()
		if mat:write_b20_slot(mat,slot,entry)
		else:b20_receivers.erase(key)

func bind_b20_station(station):
	if not compat_slits or not b20_station_needed or not is_instance_valid(station):return
	if b20_station_instance and b20_station_instance.get_ref()==station:return
	b20_station_instance=weakref(station)
	for mat in station.coats:
		if not mat.resource_path.begins_with("res://terrain/stations/oasis/material/"):continue
		if mat.shader==b20_station_shader and b20_station_shader:
			register_b20_receiver(mat)
			continue
		if mat.shader.resource_path!=B20_VARIANTS.STATION:continue
		if not b20_station_shader:b20_station_shader=B20_VARIANTS.station(mat.shader,false)
		if not b20_station_shader:
			push_warning("B20: Oasis station coat changed; original material retained")
			return
		B20_VARIANTS.retaining_material(mat,b20_station_shader)
		register_b20_receiver(mat)

func preflight_b20_ground(canyon_edge_clear:bool):
	if not compat_slits:return
	b20_land_checked=true
	b20_land_valid=canyon_edge_clear and B20_VARIANTS.oasis_specialization_source_matches(load(B20_VARIANTS.LAND))

func bind_b20_land(mat:ShaderMaterial,area:Rect2):
	if not b20_land_area.has_area() or not b20_land_area.intersects(area):return
	var near:=false
	for extent in b20_land_extents:
		if extent.intersects(area):near=true;break
	if not near:return
	if not B20_VARIANTS.oasis_land_scope(area,mat):
		push_warning("B20: terrain page outside verified Oasis scope; original material retained")
		return
	if not b20_land_checked:
		b20_land_checked=true
		b20_land_valid=true
		if compat_slits:b20_land_valid=B20_VARIANTS.oasis_specialization_source_matches(mat.shader) and B20_VARIANTS.oasis_canyon_edge_clear(mat)
		if not b20_land_valid:push_warning("B20: terrain source/edge changed; original material retained")
	if not b20_land_valid:return
	if not b20_land_shader:
		b20_land_shader=B20_VARIANTS.land(mat.shader,not compat_slits)
	if not b20_land_shader:
		push_warning("B20: ground shader changed; original material retained")
		return
	B20_VARIANTS.retaining_material(mat,b20_land_shader)
	register_b20_receiver(mat)
# Only the resident Oasis default opaque exterior material receives the new pass.
# Clear when day/aging/deactivation removes a source. Leave glass/other finishes
# on real, gray-base illumination rather than projecting unoccluded screen color.
const B20_GRAY := .184475 # sRGB 119 -> linear from the original PNG
# Solid-angle-weighted mean of the authored panorama, not an extra gain.
# Approximate the mask's average energy where a real shadow projector is
# unavailable; prevents a lamp becoming brighter when a projection slot is lost.
const B20_MEAN := .3139442
func bind_b20_receiver(base: ShaderMaterial) -> ShaderMaterial:
	if not compat_slits:return base
	if not b20_paint:
		var sh:=Shader.new()
		sh.code="#define B20_RECEIVER\n"+base.shader.code
		b20_paint=ShaderMaterial.new()
		b20_paint.shader=sh
		for prop in base.shader.get_shader_uniform_list():
			var value=base.get_shader_parameter(prop.name)
			if value!=null:b20_paint.set_shader_parameter(prop.name,value)
		register_b20_receiver(b20_paint)
	return b20_paint

func projection(tag: String) -> Texture2D:
	if not projectors.has(tag):
		var image = Image.new()
		image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://terrain/petals/district/"+tag+".bin"))
		image.generate_mipmaps()
		projectors[tag] = ImageTexture.create_from_image(image)
	return projectors[tag]

# Per-emitter projection from the GLB, cached once when the bank is read.
var ground_patches := {}
var _contacts := Vector3.INF
var quality := preload("res://quality/access.gd").current()
var lens_mat := ShaderMaterial.new()
var dots := MultiMeshInstance3D.new()
var footprints := MultiMeshInstance3D.new()
var pool: Array[Light3D] = []
var wall_axes := {}
var wall_bases := {}
var barber_corner:=-1
var restaurant_corner:=-1
var _round: Array[OmniLight3D] = []
var _assigned := PackedInt32Array()
var _wall: Array[SpotLight3D] = []
const DROP := .19
const TILT := 53.
var points := PackedVector3Array()
var feet := PackedVector3Array()
var strengths := PackedFloat32Array()
var grid := {}
var candidates := PackedInt32Array()
var nearby := {}
var visible_ground := 0
var ground_strength := 0.
var budget := 0
var brightness := 0.
var _anchor := Vector3.INF
var _eye := Vector3.INF
var _evening := -INF
var _dirty := true

func install():
	var rows: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	preload("res://terrain/power/solar/parking.gd").align_lamps(rows)
	preload("res://terrain/places/rail_fixtures.gd").align_lamps(rows)
	preload("res://terrain/places/rail_halls.gd").align_lamps(rows)
	preload("res://terrain/trainbridges/rescue.gd").align_lamps(rows)
	preload("res://terrain/boats/cape.gd").lamps(rows)
	for key in ["old","new"]:
		rows[key]=rows[key].filter(func(r):return int(r[10]) not in range(11995,12009))
	# The finished Leaf station owns the platform lights and their collisions.
	for key in ["old","new"]:
		rows[key]=rows[key].filter(func(r):return int(r[10]) not in range(10316,10334))
	if preload("res://terrain/stations/trim.gd").enabled():
		# Only superseded records, including three old posts beyond the building footprints.
		# Their replacements come from the stations' surveyed fixture coordinates.
		var replaced=[]
		for bounds in [[11864,11872],[12191,12198],[12315,12316],[11932,11932]]:
			replaced.append_array(range(bounds[0],bounds[1]+1))
		for key in ["old","new"]:
			rows[key]=rows[key].filter(func(r):return not int(r[10]) in replaced)
	rows.skip.append_array([13796,13797,13798,13799,13800,13801])
	models=preload("res://terrain/petals/models.gd").new()
	var active := setup(rows,preload("res://terrain/places/lamp_styles.gd").active_ids())
	geometry = preload("res://terrain/places/lamp_meshes.gd").new()
	geometry.build(self, active)

func setup(rows: Dictionary, styled: Dictionary = {}) -> Dictionary:
	styles=styled.duplicate(true)
	# The map remains the source of positions and orientation. The explicit
	# accepted IDs change only style lookup; a held row keeps the old bank.
	var has_b20:=false
	var usable_b20:=not compat_slits or (b20_land_valid if b20_land_checked else B20_VARIANTS.oasis_specialization_source_matches(load(B20_VARIANTS.LAND)))
	if not usable_b20:push_warning("B20: land source changed; retain original light styles pending review")
	for row in rows["new"]+rows["old"]:
		var uid:=int(row[10])
		# Keep the one unresolved Snowgate workshop lamp exactly as shipped.
		# Its shell contains a separate old lamp; no cut or relocation is authorized.
		if uid==13180 and row[6]=="snowgate" and styles.has(uid) and styles[uid][0]=="小村子_路口和村口_高":
			styles[uid][0]=models.B19_HELD_HIGH
		# The matching source pedestal faces still exist across district boundaries.
		if ((uid==11135 and row[6]=="star") or (uid==11463 and row[6]=="crane")) and styles.has(uid) and styles[uid][0]=="白鹤城_大街_低":
			styles[uid][0]=models.B19_HELD_CRANE_LOW
		if not usable_b20 or row[6]!="oasis" or not B20_SELECTION.eligible(uid) or not styles.has(uid):continue
		var original:String=styles[uid][0]
		if original not in ["沙漠绿洲_大街_高","沙漠绿洲_大街_低"]:continue
		styles[uid][0]=B20_SELECTION.PREFIX+original
		has_b20=true
	if has_b20:models.ensure_b20()
	# Excluded positions remain in the survey for map reconciliation.
	# Filter once so the bulb, the post and its collision share one index.
	var skip: Array = rows.get("skip", [])
	source_phase_indices.clear()
	if not skip.is_empty():
		rows=rows.duplicate()
		var old_ordinal:=0
		for key in ["new","old"]:
			var kept: Array = []
			for row in rows[key]:
				if row[10] in skip:
					# The 21 newly retired Oasis station lamps were live at
					# the preceding revision; historic skips never used a phase.
					if int(row[10]) in range(12126,12147):old_ordinal+=1
					continue
				kept.append(row)
				source_phase_indices.append(old_ordinal)
				old_ordinal+=1
			rows[key]=kept
	name = "WorldLamps"
	lens_mat.shader = preload("res://terrain/places/lamp_lens.gdshader")
	var wear: Dictionary = rows.get("wear", {})
	var wall: Dictionary = rows.get("wall", {})
	var extra := []
	var lots={}
	for district in ["wheat","luoyu","qiaotou"]:lots[district]=preload("res://terrain/places/village_survey.gd").survey(district).parking
	for row in rows["new"] + rows["old"]:
		var i := points.size()
		var p := Vector3(row[7],row[8],row[9])
		feet.append(Vector3(row[0],row[1],row[2]))
		if lots.has(row[6]):
			var rise=preload("res://terrain/places/village_survey.gd").lift_at(feet[i],lots[row[6]])
			feet[i].y+=rise
			p.y+=rise
		var uid := str(int(row[10]))
		if wall.has(uid):
			var mount: Array = wall[uid]
			var angle := float(mount[3])
			if styles.has(int(uid)):angle=styles[int(uid)][1]
			wall_axes[i]=Vector3(cos(angle),0.,sin(angle))
			wall_bases[i]=Vector3(mount[0],row[1],mount[2])
		if styles.has(int(uid)):
			var entry: Array=styles[int(uid)]
			var pivot:Vector3=feet[i]
			if wall.has(uid):pivot=Vector3(wall[uid][0],wall[uid][1],wall[uid][2])
			var frame: Transform3D=models.pose(pivot,entry[1])
			var nodes: Array=models.lights(entry[0])
			var raised:=str(entry[0]).ends_with("_高")
			for k in nodes.size():
				var e: Dictionary=nodes[k]
				var origin: Vector3=frame*Vector3(e.p[0],e.p[1],e.p[2])
				var spec:=[Color(e.c),float(e.e)*(RAISED_POWER if raised else LOW_POWER),float(e.r)*(RAISED_REACH if raised else 1.)]
				# B20 v3 high / low already author final per-fixture energy and range.
				# Use the values from lamp4.gd, not the older post scaling.
				if B20_SELECTION.is_v3(entry[0]):spec=[Color(e.c),float(e.e),float(e.r)]
				if int(uid) in [156,157,158,159,233]:
					spec[0]=Color("ffcf98")
					spec[1]*=.32 if k==0 else .82
					spec.append(true)
				var slot = i if k==0 else rows["new"].size()+rows["old"].size()+extra.size()
				if entry[0].begins_with("枫林城_"):patterned[slot]="cast"
				if B20_SELECTION.is_v3(entry[0]) and not is_equal_approx(e.e,.4):
					patterned[slot]="slit"
					slit_frames[slot]=frame.basis
				elif entry[0].begins_with("沙漠绿洲_") and not is_equal_approx(e.e,.4):
					patterned[slot]="lace"
				if k==0:
					p=origin
					photometry[i]=spec
				else:
					extra.append([i,origin,spec])
		# The high petal on the barber corner also lights the side elevation.
		if uid=="10560" and styles.has(10560):
			barber_corner=i
			photometry[i]=[Color("ffa850"),34.,8.35]
		elif uid=="963" and styles.has(963):
			photometry[i]=[Color("ffd18b"),12.,7.3]
		points.append(p)
		owner_index.append(i)
		var state: String = wear.get(uid,"")
		strengths.append(0. if state=="out" else (.55 if state.begins_with("weak") else 1.))
	emitters=points.duplicate()
	for entry in extra:
		photometry[emitters.size()]=entry[2]
		emitters.append(entry[1])
		owner_index.append(entry[0])
	for id in slit_frames:
		var src:=emitters[id]
		var reach:float=photometry[id][2]
		var extent:=Rect2(Vector2(src.x-reach,src.z-reach),Vector2(2.*reach,2.*reach))
		b20_land_area=extent if not b20_land_area.has_area() else b20_land_area.merge(extent)
		b20_land_extents.append(extent)
		# The finished B32 station's authored ZONE. Only bind its unique
		# materials if an accepted lamp actually reaches the station.
		if extent.intersects(Rect2(14130.,8148.,192.,98.)):b20_station_needed=true
	for i in photometry:
		var spec: Array=photometry[i]
		var foot:=feet[owner_index[i]]
		var source:=emitters[i]
		# The street luminaire beside 864 shines directly into the
		# upstairs corner pane. Keep its pavement pool but aim it down.
		if source.distance_squared_to(Vector3(8883.342,69.4375,7043.485))<.01:
			restaurant_corner=i
		var height:=maxf(.1,source.y-foot.y)
		var radius:=sqrt(maxf(.01,spec[2]*spec[2]-height*height))
		var scale_xz:=radius/5.4
		var frame:=Transform3D(Basis.from_scale(Vector3(scale_xz,1.,scale_xz)),Vector3(source.x,foot.y,source.z))
		var tint: Color=spec[0].srgb_to_linear()
		# Preserve 3m reference exposure. Higher, more powerful sources
		# spread over more ground instead of adding their raw wattage.
		var strength:float=spec[1]/POWER*pow(3./height,1.15)
		if slit_frames.has(i):strength*=1.35*B20_MEAN
		ground_patches[i]=[frame,Color(strength,tint.g,tint.b,height/20.)]
	for i in emitters.size():
		if strengths[owner_index[i]]==0.:continue
		var key := cell(emitters[i])
		if not grid.has(key):grid[key]=[]
		grid[key].append(i)
	# Fixed buffers. Dot centres never move. For ground patches only the
	# local list is uploaded when switching pages, moving or fading the sun.
	batch(dots,QuadMesh.new(),preload("res://terrain/places/lamp_dot.gdshader"))
	dots.multimesh.instance_count = points.size()
	for i in points.size():
		dots.multimesh.set_instance_transform(i,Transform3D(Basis.IDENTITY,points[i]))
		var tint:=Color(1.,.77,.46)
		if photometry.has(i):tint=photometry[i][0].srgb_to_linear()
		dots.multimesh.set_instance_custom_data(i,Color(phase_delay(i),strengths[i],tint.g,tint.b))
	var box := BoxMesh.new()
	box.size = Vector3(11.,4.,11.)
	batch(footprints,box,preload("res://terrain/places/lamp_ground.gdshader"))
	footprints.multimesh.instance_count = 64
	for i in MAX_REAL:
		var lamp := OmniLight3D.new()
		lamp.name = "Street"+str(i)
		lamp.visible=false
		lamp.light_energy=0.
		lamp.light_color=WARM
		lamp.omni_range=6.9
		lamp.omni_attenuation=1.25
		lamp.light_size=.18
		add_child(lamp)
		quality.lamp(lamp,false)
		pool.append(lamp)
		_round.append(lamp)
		_assigned.append(-1)
	quality.changed.connect(settings)
	settings(["horizon","lamps"])
	return rows

func batch(node: MultiMeshInstance3D, mesh: Mesh, shader: Shader):
	var mat := ShaderMaterial.new()
	mat.shader=shader
	node.material_override=mat
	node.multimesh=MultiMesh.new()
	node.multimesh.transform_format=MultiMesh.TRANSFORM_3D
	node.multimesh.use_custom_data=true
	node.multimesh.mesh=mesh
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible=false
	add_child(node)

func settings(keys: Array):
	if "horizon" in keys:
		dots.material_override.set_shader_parameter("horizon",quality.reach("horizon",1450.))
	if "lamps" in keys:
		budget=ceili(MAX_REAL*quality.amount("lamps"))
		_dirty=true
		if _eye.is_finite():follow(_eye,_evening)

static func delay(i: int) -> float:
	return float((i*31)%101)/100.

func phase_delay(i: int) -> float:
	return delay(source_phase_indices[i] if i<source_phase_indices.size() else i)

static func cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func gather(eye: Vector3):
	_anchor=eye
	candidates.clear()
	var span := Vector3(POOL_END+BLEND,0.,POOL_END+BLEND)
	var a := cell(eye-span)
	var b := cell(eye+span)
	for x in range(a.x,b.x+1):
		for z in range(a.y,b.y+1):
			for i in grid.get(Vector2i(x,z),[]):
				if eye.distance_squared_to(emitters[i])<=(POOL_END+BLEND)*(POOL_END+BLEND):
					candidates.append(i)
	if candidates.size()>footprints.multimesh.instance_count:
		footprints.multimesh.instance_count=candidates.size()+16

# A wall fixture gets an outward cone in place of one omnidirectional
# source. Pool entries refer to the live lights. The unused bulbs stay off.
func wall_source(slot: int, shade:=false) -> SpotLight3D:
	if slot==_wall.size():
		var spot := SpotLight3D.new()
		spot.visible=false
		spot.light_energy=0.
		spot.light_size=.18
		add_child(spot)
		quality.lamp(spot,false)
		_wall.append(spot)
	var spot_slot:=_wall[slot]
	if spot_slot.get_meta("quality_lamp")[0]!=shade:quality.lamp(spot_slot,shade)
	spot_slot.light_color=WARM
	spot_slot.spot_range=6.9
	spot_slot.spot_attenuation=1.25
	spot_slot.spot_angle=36.
	spot_slot.spot_angle_attenuation=1.
	return spot_slot

# Clock in game seconds from the closer dawn/dusk. Matching shader delays
# spread ignition over 12 seconds. Daytime rain never lights the whole city.
func update(eye: Vector3,hour: float):
	if geometry and eye.distance_squared_to(_contacts)>=16.:
		_contacts=eye
		geometry.tick(eye)
	if geometry and geometry.has_method("refine"):geometry.refine(eye)
	follow(eye,clampf((absf(hour-12.)-6.)*3600.,-1080.,600.))

func follow(eye: Vector3, evening: float):
	if not _dirty and evening==_evening and (brightness==0. or eye==_eye):return
	_dirty=false
	_eye=eye
	if _evening!=evening:
		_evening=evening
		brightness=smoothstep(-1080.,600.,evening)
		if models:models.set_evening(evening)
		lens_mat.set_shader_parameter("evening",evening)
		dots.material_override.set_shader_parameter("evening",evening)
	dots.visible=brightness>0.
	nearby.clear()
	visible_ground=0
	ground_strength=0.
	var walls_used := 0
	var slit_count := 0
	if brightness>0.:
		if _anchor.distance_squared_to(eye)>=BLEND*BLEND:gather(eye)
		var close := []
		for i in candidates:
			var distance := emitters[i].distance_to(eye)
			if distance<REAL_END:close.append(Vector2(distance,i))
		close.sort()
		# When two lamps trade the last slot in a crowded street, give the
		# outgoing beam to the ground projection before reusing the light.
		var cutoff: float = close[budget].x if close.size()>budget else REAL_END
		for j in mini(close.size(),budget):
			var id := int(close[j].y)
			var d: float = close[j].x
			var real := smoothstep(0.,BLEND,cutoff-d)
			nearby[id]=real
			var lamp: Light3D = _round[j]
			var power:=POWER
			if id==restaurant_corner:
				var spot:=wall_source(walls_used,true)
				walls_used+=1
				lamp=spot
				spot.position=emitters[id]
				spot.basis=Basis.looking_at(Vector3(.02,-1.,-.12))
				spot.spot_angle=68.
				spot.spot_angle_attenuation=.48
				spot.light_color=photometry[id][0]
				spot.spot_range=photometry[id][2]
				power=photometry[id][1]
			elif id==barber_corner:
				# The leaf hood throws light down the wall, clear of the
				# roof. Reuse the same light budget as a wall fixture.
				var spot:=wall_source(walls_used,true)
				walls_used+=1
				lamp=spot
				spot.position=emitters[id]
				spot.basis=Basis.looking_at(Vector3(-.323,-1.,.184))
				spot.shadow_bias=.029
				spot.shadow_normal_bias=.73
				spot.shadow_opacity=.58
				spot.spot_angle=64.
				spot.spot_attenuation=1.36
				spot.spot_angle_attenuation=.85
				spot.light_color=photometry[id][0]
				spot.spot_range=photometry[id][2]
				power=photometry[id][1]
			elif wall_axes.has(id):
				var out: Vector3 = wall_axes[id]
				lamp=wall_source(walls_used)
				walls_used+=1
				lamp.position=points[id] if photometry.has(id) else points[id]-Vector3.UP*DROP
				if photometry.has(id):
					lamp.light_color=photometry[id][0]
					lamp.spot_range=photometry[id][2]
					power=photometry[id][1]
				lamp.basis=Basis.looking_at(out*cos(deg_to_rad(TILT))+Vector3.DOWN*sin(deg_to_rad(TILT)))
			else:
				var omni:=_round[j]
				# Restore all GLB-only settings when a pooled source is
				# reassigned to a legacy street light.
				var style: Array=photometry.get(id,[])
				var authored:=not style.is_empty()
				if _assigned[j]!=id:
					_assigned[j]=id
					omni.position=emitters[id] if authored else points[id]-Vector3.UP*.37
					omni.basis=slit_frames.get(id,Basis.IDENTITY)
					omni.light_color=style[0] if authored else WARM
					omni.omni_range=style[2] if authored else 6.9
					omni.omni_attenuation=1.15 if slit_frames.has(id) else (1.5 if authored else 1.25)
					omni.light_specular=.3 if slit_frames.has(id) else (.018 if style.size()==4 else (.3 if authored else .5))
					omni.light_size=0. if authored else .18
					# The strip already lights the brushed metal. Keep the
					# real source on the pavement and walls clear of its pole.
					# The wind tower uses the original material wash plus light on
					# layer 2 (its frame). Other shipped fixtures keep their previous mask.
					omni.light_cull_mask=0xfffff if slit_frames.has(id) or not authored else 0xffffd
				if authored:power=style[1]
				# Only the closest two light slots may use shadow projectors.
				var cast = j<2 and patterned.has(id)
				if omni.get_meta("quality_lamp")[0]!=cast:quality.lamp(omni,cast)
				if cast and omni.shadow_enabled and not (compat_slits and slit_frames.has(id)):
					omni.light_projector=projection(patterned[id])
					power*=1.25 if patterned[id]=="cast" else 1.35
				else:
					omni.light_projector=null
			if lamp!=pool[j] and pool[j] is OmniLight3D:
				pool[j].visible=false
				pool[j].light_energy=0.
			pool[j]=lamp
			lamp.light_energy=power*level(owner_index[id])*real
			if slit_frames.has(id):
				if j<2 and lamp.shadow_enabled:
					if compat_slits:lamp.light_energy*=1.35*B20_GRAY
					var src:=emitters[id]
					var x:Vector3=slit_frames[id].x
					var r:float=photometry[id][2]
					var color:Color=lamp.light_color.srgb_to_linear()
					update_b20_slot(slit_count,[Vector4(src.x,src.y,src.z,r),Vector2(x.x,x.z),Vector2(color.g,color.b)/color.r])
					slit_count+=1
				elif lamp.light_projector==null:
					# Distant real or lowest-quality light keeps the original
					# pattern's mean radiant energy; the usual pavement proxy
					# takes over under the existing manager's blend.
					lamp.light_energy*=1.35*B20_MEAN
			lamp.visible=lamp.light_energy>0.
		for i in candidates:
			var d := emitters[i].distance_to(eye)
			if d>=POOL_END:continue
			var weight: float=(1.-nearby.get(i,0.))*(1.-smoothstep(POOL_END-BLEND,POOL_END,d))*level(owner_index[i])
			if weight<=.0001:continue
			var frame:=Transform3D(Basis.IDENTITY,feet[owner_index[i]])
			var custom:=Color(weight,.65,.33,0.)
			if ground_patches.has(i):
				var patch: Array=ground_patches[i]
				frame=patch[0]
				custom=patch[1]
				custom.r*=weight
			elif wall_axes.has(i):
				var out: Vector3 = wall_axes[i]
				# The upper half of the alpha channel encodes a wall
				# bracket. The lower half is reserved for 0..10m posts.
				var mount: Vector3 = wall_bases[i]
				var bulb := points[i]-mount
				var offset := bulb.dot(out)+(bulb.y-DROP)/tan(deg_to_rad(TILT))
				frame.origin=mount+out*offset
				custom=Color(weight,.5+.5*out.x,.5+.5*out.z,.5+offset/12.)
			footprints.multimesh.set_instance_transform(visible_ground,frame)
			footprints.multimesh.set_instance_custom_data(visible_ground,custom)
			visible_ground+=1
			ground_strength+=weight
	for j in range(walls_used,_wall.size()):
		_wall[j].visible=false
		_wall[j].light_energy=0.
	for j in range(nearby.size(),pool.size()):
		pool[j]=_round[j]
		pool[j].visible=false
		pool[j].light_energy=0.
	footprints.multimesh.visible_instance_count=visible_ground # quality: ok packed ground projections for the current camera, not foliage
	footprints.visible=visible_ground>0
	for j in range(slit_count,2):update_b20_slot(j,[])

func level(i: int) -> float:
	return strengths[i]*smoothstep(-1074.,594.,_evening-(phase_delay(i)-.5)*12.)

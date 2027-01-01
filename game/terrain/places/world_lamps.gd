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
var photometry := {}
var patterned := {}
var projectors := {}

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
	if preload("res://terrain/sakura_stop/replace.gd").enabled():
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
	styles=styled
	# Excluded positions remain in the survey for map reconciliation.
	# Filter once so the bulb, the post and its collision share one index.
	var skip: Array = rows.get("skip", [])
	if not skip.is_empty():
		rows=rows.duplicate()
		for key in ["new","old"]:
			rows[key]=rows[key].filter(func(row):return not row[10] in skip)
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
				if int(uid) in [156,157,158,159,233]:
					spec[0]=Color("ffcf98")
					spec[1]*=.32 if k==0 else .82
					spec.append(true)
				var slot = i if k==0 else rows["new"].size()+rows["old"].size()+extra.size()
				if entry[0].begins_with("枫林城_"):patterned[slot]="cast"
				if entry[0].begins_with("沙漠绿洲_") and not is_equal_approx(e.e,.4):patterned[slot]="lace"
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
		dots.multimesh.set_instance_custom_data(i,Color(delay(i),strengths[i],tint.g,tint.b))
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
					omni.light_color=style[0] if authored else WARM
					omni.omni_range=style[2] if authored else 6.9
					omni.omni_attenuation=1.5 if authored else 1.25
					omni.light_specular=.018 if style.size()==4 else (.3 if authored else .5)
					omni.light_size=0. if authored else .18
					# The strip already lights the brushed metal. Keep the
					# real source on the pavement and walls clear of its pole.
					omni.light_cull_mask=0xffffd if authored else 0xfffff
				if authored:power=style[1]
				# Only the closest two light slots may use shadow projectors.
				var cast = j<2 and patterned.has(id)
				if omni.get_meta("quality_lamp")[0]!=cast:quality.lamp(omni,cast)
				if cast and omni.shadow_enabled:
					omni.light_projector=projection(patterned[id])
					power*=1.25 if patterned[id]=="cast" else 1.35
				else:
					omni.light_projector=null
			if lamp!=pool[j] and pool[j] is OmniLight3D:
				pool[j].visible=false
				pool[j].light_energy=0.
			pool[j]=lamp
			lamp.light_energy=power*level(owner_index[id])*real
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

func level(i: int) -> float:
	return strengths[i]*smoothstep(-1074.,594.,_evening-(delay(i)-.5)*12.)

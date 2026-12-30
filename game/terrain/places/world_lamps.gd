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
var geometry
var _contacts := Vector3.INF
var quality := preload("res://quality/access.gd").current()
var lens_mat := ShaderMaterial.new()
var dots := MultiMeshInstance3D.new()
var footprints := MultiMeshInstance3D.new()
var pool: Array[Light3D] = []
var wall_axes := {}
var wall_bases := {}
var _round: Array[OmniLight3D] = []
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
	var active := setup(rows)
	geometry = preload("res://terrain/places/lamp_meshes.gd").new()
	geometry.build(self, active)

func setup(rows: Dictionary) -> Dictionary:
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
	for row in rows["new"] + rows["old"]:
		var i := points.size()
		var p := Vector3(row[7],row[8],row[9])
		points.append(p)
		feet.append(Vector3(row[0],row[1],row[2]))
		var uid := str(int(row[10]))
		if wall.has(uid):
			var mount: Array = wall[uid]
			var angle := float(mount[3])
			wall_axes[i]=Vector3(cos(angle),0.,sin(angle))
			wall_bases[i]=Vector3(mount[0],row[1],mount[2])
		var state: String = wear.get(uid,"")
		strengths.append(0. if state=="out" else (.55 if state.begins_with("weak") else 1.))
		if strengths[i]==0.:continue
		var key := cell(p)
		if not grid.has(key):grid[key]=[]
		grid[key].append(i)
	# Fixed buffers. Dot centres never move. For ground patches only the
	# local list is uploaded when switching pages, moving or fading the sun.
	batch(dots,QuadMesh.new(),preload("res://terrain/places/lamp_dot.gdshader"))
	dots.multimesh.instance_count = points.size()
	for i in points.size():
		dots.multimesh.set_instance_transform(i,Transform3D(Basis.IDENTITY,points[i]))
		dots.multimesh.set_instance_custom_data(i,Color(delay(i),strengths[i],0.0))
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
				if eye.distance_squared_to(points[i])<=(POOL_END+BLEND)*(POOL_END+BLEND):
					candidates.append(i)
	if candidates.size()>footprints.multimesh.instance_count:
		footprints.multimesh.instance_count=candidates.size()+16

# A wall fixture gets an outward cone in place of one omnidirectional
# source. Pool entries refer to the live lights. The unused bulbs stay off.
func wall_source(slot: int) -> SpotLight3D:
	if slot==_wall.size():
		var spot := SpotLight3D.new()
		spot.visible=false
		spot.light_energy=0.
		spot.light_color=WARM
		spot.spot_range=6.9
		spot.spot_attenuation=1.25
		# A 53-degree depression plus 36 degrees leaves the rear ray
		# one degree clear of the facade, without a shadow map.
		spot.spot_angle=36.
		spot.light_size=.18
		add_child(spot)
		quality.lamp(spot,false)
		_wall.append(spot)
	return _wall[slot]

# Clock in game seconds from the closer dawn/dusk. Matching shader delays
# spread ignition over 12 seconds. Daytime rain never lights the whole city.
func update(eye: Vector3,hour: float):
	if geometry and eye.distance_squared_to(_contacts)>=16.:
		_contacts=eye
		geometry.tick(eye)
	follow(eye,clampf((absf(hour-12.)-6.)*3600.,-1080.,600.))

func follow(eye: Vector3, evening: float):
	if not _dirty and evening==_evening and (brightness==0. or eye==_eye):return
	_dirty=false
	_eye=eye
	if _evening!=evening:
		_evening=evening
		brightness=smoothstep(-1080.,600.,evening)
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
			var distance := points[i].distance_to(eye)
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
			if wall_axes.has(id):
				var out: Vector3 = wall_axes[id]
				lamp=wall_source(walls_used)
				walls_used+=1
				lamp.position=points[id]-Vector3.UP*DROP
				lamp.basis=Basis.looking_at(out*cos(deg_to_rad(TILT))+Vector3.DOWN*sin(deg_to_rad(TILT)))
			else:
				lamp.position=points[id]-Vector3.UP*.37
			if lamp!=pool[j] and pool[j] is OmniLight3D:
				pool[j].visible=false
				pool[j].light_energy=0.
			pool[j]=lamp
			lamp.light_energy=POWER*level(id)*real
			lamp.visible=lamp.light_energy>0.
		for i in candidates:
			var d := points[i].distance_to(eye)
			if d>=POOL_END:continue
			var weight: float=(1.-nearby.get(i,0.))*(1.-smoothstep(POOL_END-BLEND,POOL_END,d))*level(i)
			if weight<=.0001:continue
			var base := feet[i]
			var custom:=Color(weight,0.,0.,0.)
			if wall_axes.has(i):
				var out: Vector3 = wall_axes[i]
				# Project the beam axis onto the street. Extended brackets
				# can stand over a metre off the wall.
				var mount: Vector3 = wall_bases[i]
				var bulb := points[i]-mount
				var offset := bulb.dot(out)+(bulb.y-DROP)/tan(deg_to_rad(TILT))
				base=mount+out*offset
				custom=Color(weight,.5+.5*out.x,.5+.5*out.z,offset/6.)
			footprints.multimesh.set_instance_transform(visible_ground,Transform3D(Basis.IDENTITY,base))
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

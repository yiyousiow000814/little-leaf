extends Node
## One soft-contact batch per loaded dwelling. In the full map the sun and
## chandeliers both cast shadows, but neither sees the occlusion under a shelf.
## Only use the furnished floor plans, never a world-space height guess.
var sheet := PlaneMesh.new()
var poll := 0.

func _ready():
	sheet.size = Vector2.ONE
	var mat := ShaderMaterial.new()
	var paint := Shader.new()
	paint.code = """
shader_type spatial;
render_mode unshaded, depth_draw_never, shadows_disabled, fog_disabled;
varying vec2 size;
varying float opacity;
void vertex() {
	size = INSTANCE_CUSTOM.xy*6.;
	opacity = INSTANCE_CUSTOM.z;
}
void fragment() {
	// A rounded falloff measured in metres. Avoid growing a metre-wide
	// dark outline around the longest banquet tables.
	vec2 q = (abs(UV-vec2(.5))-.5)*size;
	float edge = max(q.x,q.y);
	float d = length(max(q+.30,vec2(0.)))+min(edge+.30,0.)-.30;
	float penumbra = 1.-smoothstep(-.32,-.035,d);
	float contact = 1.-smoothstep(-.245,-.125,d);
	float fade = 1.-smoothstep(10.,16.,length(VERTEX));
	ALBEDO = OUTPUT_IS_SRGB ? vec3(.145,.095,.137) : vec3(.014,.006,.013);
	ALPHA = (.58*penumbra+.42*contact)*fade*opacity;
}
"""
	mat.shader = paint
	sheet.material = mat

func _process(dt: float):
	poll -= dt
	if poll > 0.:
		return
	poll = .055
	for home in get_tree().get_nodes_in_group("world_interiors"):
		if not home.has_meta(&"floor_contacts") and get_parent().is_ancestor_of(home):
			home.set_meta(&"floor_contacts",true)
			_add_contacts(home)

func _add_contacts(home: Node3D):
	var levels: Array[float] = []
	var poses: Array[Transform3D] = []
	var colors: Array[Color] = []
	# Box and wedge floors in houses and workshops are 14–17 cm thick.
	# Read storeys once, so hanging items never project onto empty air.
	var fittings := home.get_children()
	for slab in fittings:
		if not slab is MultiMeshInstance3D:
			continue
		var mm: MultiMesh = slab.multimesh
		if not (mm.mesh is BoxMesh or mm.mesh is ArrayMesh):
			continue
		for j in mm.instance_count:
			var frame := mm.get_instance_transform(j)
			if frame.basis.y.y < .139 or frame.basis.y.y > .171 or frame.basis.x.length() < .3 or frame.basis.z.length() < .3:
				continue
			var y := snappedf(frame.origin.y+.5*frame.basis.y.y,.001)
			if not levels.has(y):
				levels.append(y)
	if levels.is_empty():
		return
	for item in fittings:
		if not item is MeshInstance3D or not item.mesh:
			continue
		var box: AABB = item.get_aabb()
		var span := box.size * (item as MeshInstance3D).scale.abs()
		if span.y < .085 or minf(span.x,span.z) < .125 or maxf(span.x,span.z) > 5.:
			continue
		var bottom: float = item.position.y + box.position.y
		for floor_y in levels:
			if absf(bottom-floor_y) > .042:
				continue
			var center: Vector3 = item.transform * box.get_center()
			# Room paint and checkerboard overlays may rise 16 mm.
			center.y = floor_y+.019
			var axes: Basis = item.basis.orthonormalized()
			var size := Vector3(span.x+.34,1.,span.z+.34)
			poses.append(Transform3D(axes*Basis.from_scale(size),center))
			colors.append(Color(size.x/6.,size.z/6.,.33,1.))
			break
	if poses.is_empty():
		return
	var pool := MultiMesh.new()
	pool.transform_format = MultiMesh.TRANSFORM_3D
	pool.use_custom_data = true
	pool.mesh = sheet
	pool.instance_count = poses.size()
	for i in poses.size():
		pool.set_instance_transform(i,poses[i])
		pool.set_instance_custom_data(i,colors[i])
	var batch := MultiMeshInstance3D.new()
	batch.name = &"FloorContacts"
	batch.multimesh = pool
	batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	preload("res://quality/access.gd").current().distance(batch,"scenery",0.,17.)
	home.add_child(batch)

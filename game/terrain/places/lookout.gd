extends RefCounted
## The 14-village reference generator raises the only enclosed room, glazing
## and outer door together. The survey floor y marks the post foot instead.
const TOWERS := {
	"fishnet":["2119",7.,Vector3(4903.1,0,1297.9),0.],
	"resin":["2121",12.,Vector3(1875.79,0,2801.26),7.033388980384689]
}

static func cabin(region: String, plans: Array):
	if not TOWERS.has(region):
		return
	for plan in plans:
		if plan[0]==TOWERS[region][0]:
			plan[2]+=TOWERS[region][1]

static func block(source: FileAccess) -> PackedByteArray:
	var size := source.get_32()
	var raw := source.get_buffer(source.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size()==size)
	return raw

static func mount(holder: Node3D, slug: String):
	if not TOWERS.has(slug):
		return
	var house: Array = TOWERS[slug]
	var file := FileAccess.open("res://terrain/places/"+slug+"_lookout.bin",FileAccess.READ)
	var parts := []
	parts.resize(Mesh.ARRAY_MAX)
	parts[Mesh.ARRAY_VERTEX] = block(file).to_vector3_array()
	parts[Mesh.ARRAY_NORMAL] = block(file).to_vector3_array()
	parts[Mesh.ARRAY_COLOR] = block(file).to_color_array()
	var surface := ArrayMesh.new()
	surface.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,parts)
	var paint := StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.vertex_color_is_srgb = true
	paint.roughness = .87
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.albedo_color = Color(.565,.565,.575)
	var deck := MeshInstance3D.new()
	deck.name = "Lookout_"+house[0]
	deck.mesh = surface
	deck.material_override = paint
	deck.transform = Transform3D(Basis(Vector3.UP,-house[3]),house[2])
	holder.add_child(deck)
	var body := StaticBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	body.set_meta("source","lookout")
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(block(file).to_vector3_array())
	var collider := CollisionShape3D.new()
	collider.shape = shape
	body.add_child(collider)
	deck.add_child(body)
	assert(file.get_position()==file.get_length())

# In the original 14-village templates the cabin lining was placed in
# the air under the tower, with a four metre hanging hillside plinth.
# The lookouts have timber piers. Their replacement lining has an actual
# opening at cabin height. Keep the frame and reduce only the plinth drop.
static func adjust(source: String, offset: int, geometry: Array) -> Array:
	var port := source=="town/fishnet/houses00.bin"
	if not port and source!="town/resin/houses00.bin":return geometry
	if offset==(45281 if port else 450045):
		assert(geometry[0].size()>=8*36)
		for i in 3:
			geometry[i]=geometry[i].slice(8*(48 if i==2 else 36))
	elif (port and offset==51090) or (not port and offset in [578824,579478]):
		var h := 8.6 if port else 19.3
		var v: PackedVector3Array = geometry[0].to_vector3_array()
		for i in v.size():
			if v[i].y<h:v[i].y=h+(v[i].y-h)*.0475
		geometry[0]=v.to_byte_array()
	return geometry

static func floor_at(world, at: Vector3, terrain: float) -> float:
	if not Rect2(4897,1095,182,206).has_point(Vector2(at.x,at.z)):
		return terrain
	# The survey depicts a solid mole above open water, never sea-bed.
	var ray:=PhysicsRayQueryParameters3D.create(Vector3(at.x,1.84 if at.x<5038. else 4.5,at.z),Vector3(at.x,1.45,at.z),8)
	ray.hit_back_faces=true
	var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit and hit.collider.get_meta("source","")=="lookout" and hit.normal.y>.8:
		return maxf(terrain,hit.position.y)
	return terrain

static func lamps(house: Node3D) -> Array:
	# The template's single light at 2.07 m was above the resin hut's
	# 1.82 m soffit. Reuse the existing indoor pool under four small shades.
	var sockets := []
	var finish := StandardMaterial3D.new()
	finish.albedo_color = Color("664732")
	finish.roughness = .8
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color("ffdb99")
	glass.emission_enabled = true
	glass.emission = Color("ffbe6b")
	glass.emission_energy_multiplier = 1.26
	for x in [-2.25,2.25]:
		for z in [-2.3,-7.7]:
			var center := Vector3(x,1.726,z)
			sockets.append(center-Vector3.UP*.113)
			for spec in [[.074,.084,.089,.105,finish],[.064,.058,.091,.022,glass],[.072,.076,.019,-.029,finish]]:
				var node := MeshInstance3D.new()
				var shape := CylinderMesh.new()
				shape.radial_segments=12
				shape.rings=0
				shape.top_radius=spec[0]
				shape.bottom_radius=spec[1]
				shape.height=spec[2]
				shape.material=spec[4]
				node.mesh=shape
				node.position=center+Vector3.UP*spec[3]
				node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				house.add_child(node)
	return sockets

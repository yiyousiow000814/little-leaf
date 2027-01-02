extends RefCounted
# A compact tuft per surveyed seed. The tilt is animated only above the root.
var sprigs: ArrayMesh
var distant: ArrayMesh

func make_tuft(blades:int,material:Material):
	var rng=RandomNumberGenerator.new()
	rng.seed=771
	var tool=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(material)
	for i in blades:
		var a=i*2.39996
		var ray=Vector3(cos(a),0,sin(a))
		var base=ray*rng.randf_range(.02,.29)
		var height=rng.randf_range(.45,1.2)
		var tip=base+Vector3.UP*height+ray*rng.randf_range(.11,.27)
		var side=ray.cross(Vector3.UP)*(.049 if blades>5 else .115)
		tool.set_normal(Vector3.UP)
		tool.set_color(Color(.63,.74,.54))
		tool.add_vertex(base-side)
		tool.add_vertex(base+side)
		tool.set_color(Color(1.,1.,.96))
		tool.add_vertex(tip)
	return tool.commit()

func sow(parent,v,c,material,crop:=false):
	# The dummy renderer cannot return MultiMesh instance buffers for LOD
	# duplication. These patches are visual only, never physics or navigation.
	if DisplayServer.get_name()=="headless" and RenderingServer.get_rendering_device()==null:
		return
	var quality=preload("res://quality/access.gd").current()
	if not sprigs:
		sprigs=make_tuft(18,material)
		distant=make_tuft(4,material)
	var parts={}
	for j in range(0,v.size(),3):
		var p=(v[j]+v[j+1])*.5
		var chunk=Vector2i(floori(p.x/24.),floori(p.z/24.))
		if not parts.has(chunk):parts[chunk]=[]
		parts[chunk].append(j)
	for chunk in parts:
		var seeds=parts[chunk]
		var patch=MultiMesh.new()
		patch.transform_format=MultiMesh.TRANSFORM_3D
		patch.use_colors=true
		patch.instance_count=seeds.size()
		for i in seeds.size():
			var j=seeds[i]
			var p=(v[j]+v[j+1])*.5
			var b=Basis(Vector3.UP,p.x*2.6+p.z).scaled(Vector3(1.,v[j+2].y-p.y,1.))
			patch.set_instance_transform(i,Transform3D(b,p))
			patch.set_instance_color(i,c[j])
		# Duplicate before thinning. Both levels must pick the same seeds.
		var far_patch=patch.duplicate()
		for lod in 2:
			var field=MultiMeshInstance3D.new()
			field.multimesh=far_patch if lod else patch
			field.multimesh.mesh=distant if lod else sprigs
			quality.distance(field,"scenery" if crop else "plants",60. if lod else 0.,187. if lod else 60.)
			if not crop:quality.scatter(field)
			field.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			parent.add_child(field)

extends RefCounted
## The new lamps in their streets. The town's own night work (river, food street) stays.
const Rig = preload("res://night/rig.gd")
func build(w):
	Rig.dark(w)
	if w.district in ["fogport","star"]:
		load("res://night/%s.gd"%{"fogport":"quay","star":"food"}[w.district]).new().build(w)
	var K = load(OS.get_environment("LAMP4")+"/lamp4.gd")
	var s = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LAMP4")+"/street.json"))[w.district]
	K.SUB = "out" if OS.get_environment("TALL")=="" else "final"
	if OS.has_environment("WHO"):
		var h := OS.get_environment("WHO").split_floats(","); var g := Rig.ground(w,h[0],h[1])+.13
		for q in [[.19,.92,.98],[.115,.27,1.52],[.07,.80,.42]]:
			for e in ([-1.,1.] if q[0]<.1 else [0.]):
				var m := MeshInstance3D.new(); var c := CapsuleMesh.new(); c.radius = q[0]; c.height = q[1]; m.mesh = c; m.position = Vector3(h[0]+e*.085,g+q[2],h[1]); var mt := StandardMaterial3D.new(); mt.albedo_color = Color("5a4a6a"); mt.roughness = 1.; m.material_override = mt; w.add_child(m)
	var f := OS.get_environment("NEAR").split_floats(",")
	for l in s.lamps:
		var far := 1e9
		for q in range(0,f.size(),2): far = minf(far,Vector2(l[0],l[1]).distance_to(Vector2(f[q],f[q+1])))
		var o: Node3D = K.make(s.form+OS.get_environment("TALL"),far<55.)
		o.position = Vector3(l[0],Rig.ground(w,l[0],l[1])+{"kiln":.09,"maple":.17,"fogport":.12,"star":.13}.get(w.district,.13),l[1])
		if l[2] != null: o.position += Vector3(cos(l[2]),0,sin(l[2]))*{"kiln":.30,"maple":.20}.get(w.district,0.) # to the kerb
		if l[2] != null: o.rotation.y = atan2(cos(l[2]),sin(l[2]))
		w.add_child(o)

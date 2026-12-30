extends SceneTree
## Compare the runtime close geometry with the original GLTFDocument import.
func embedded_faces(model: ArrayMesh) -> int:
	var total := 0
	for i in model.get_surface_count():
		var data := model.surface_get_arrays(i)
		var verts: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var count := 0
		for v in verts:
			if v.y < 0.:
				assert(is_equal_approx(v.y,-.05))
				count += 1
		if count==0:continue
		var first := verts.size()-2*count
		var top := verts.slice(0,first)
		var sides := verts.slice(first)
		assert(first>0 and count%2==0)
		for j in range(0,sides.size(),4):
			var a := sides[j]
			var b := sides[j+1]
			assert(a.y==0 and b.y==0 and a!=b and top.has(a) and top.has(b))
			assert(b==sides[(j+4)%sides.size()])
			assert(sides[j+2].is_equal_approx(b+Vector3.DOWN*.05))
			assert(sides[j+3].is_equal_approx(a+Vector3.DOWN*.05))
		total+=count
	assert(total>=8)
	return total

func _initialize() -> void:
	var bank = preload("res://terrain/signals/library.gd").new()
	var base := OS.get_cmdline_user_args()[0]
	var paths := DirAccess.get_files_at(base)
	var seen := 0
	for path in paths:
		if not path.ends_with(".glb"):continue
		var doc := GLTFDocument.new()
		var st := GLTFState.new()
		assert(doc.append_from_file(base.path_join(path),st)==OK)
		var node := doc.generate_scene(st)
		var style := path.get_basename()
		var actual: ArrayMesh = bank.mesh(style,false)
		var lod: ArrayMesh = bank.mesh(style,true)
		assert(lod==bank.mesh(style,true) and actual==bank.mesh(style,false))
		assert(lod.get_surface_count()==actual.get_surface_count())
		for c in node.find_children("*","MeshInstance3D",true,false):
			seen += 1
			var src: Mesh = c.mesh
			assert(src.get_surface_count()==actual.get_surface_count())
			var close := 0
			var far := 0
			var close_base := embedded_faces(actual)
			var far_base := embedded_faces(lod)
			var pos := 0.
			var normal := 0.
			for i in src.get_surface_count():
				var label := src.surface_get_material(i).resource_name
				assert(label==actual.surface_get_name(i) and label==lod.surface_get_name(i))
				var a := src.surface_get_arrays(i)
				var b := actual.surface_get_arrays(i)
				assert(a[Mesh.ARRAY_COLOR]==b[Mesh.ARRAY_COLOR].slice(0,a[Mesh.ARRAY_COLOR].size()))
				assert(a[Mesh.ARRAY_INDEX]==b[Mesh.ARRAY_INDEX].slice(0,a[Mesh.ARRAY_INDEX].size()))
				assert(a[Mesh.ARRAY_VERTEX].size()<=b[Mesh.ARRAY_VERTEX].size())
				for k in a[Mesh.ARRAY_VERTEX].size():
					pos=maxf(pos,a[Mesh.ARRAY_VERTEX][k].distance_to(b[Mesh.ARRAY_VERTEX][k]))
					normal=maxf(normal,a[Mesh.ARRAY_NORMAL][k].distance_to(b[Mesh.ARRAY_NORMAL][k]))
				close+=actual.surface_get_array_index_len(i)/3
				far+=lod.surface_get_array_index_len(i)/3
			assert(far <= 1996 and pos < .00013 and normal < .003)
			print("ASSETS ",style," ",close," ",far," ",src.get_surface_count()," ",pos," ",normal," ",close_base," ",far_base)
		node.free()
	assert(seen==17)
	quit()

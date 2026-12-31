extends RefCounted
# Reuse only the raised caps from the Sakura tile. The base and longitudinal
# rib are already part of each station's platform, including its crossfall.
static func caps(material):
	var folder="res://terrain/sakura_stop/"
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(folder+"tactile.bin"),folder,state)!=OK:
		push_error("Cannot read Sakura tactile tile")
		return null
	var scene=doc.generate_scene(state)
	var mesh=scene.find_children("*","MeshInstance3D",true,false)[0].mesh
	scene.free()
	var a=mesh.surface_get_arrays(0)
	var v=a[Mesh.ARRAY_VERTEX]
	var ids=a[Mesh.ARRAY_INDEX]
	var keep=PackedInt32Array()
	for i in range(0,ids.size(),3):
		if maxf(v[ids[i]].y,maxf(v[ids[i+1]].y,v[ids[i+2]].y))>.0085:
			keep.append_array(ids.slice(i,i+3))
	for j in v.size():v[j]-=Vector3(.15,.004,2.70)
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_INDEX]=keep
	var result=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	result.surface_set_material(0,material)
	return result

static func build(site,folder,material,angle):
	var model=caps(material)
	if not model:return
	# Strip samples in platform coordinates, from the upper yellow paving faces.
	var strips=JSON.parse_string(FileAccess.get_file_as_string(folder+"tactile.json"))
	for strip in strips:
		var x=strip[2]
		for chunk in range(0,int(strip[3]),40):
			var dots=MultiMesh.new()
			dots.transform_format=MultiMesh.TRANSFORM_3D
			dots.mesh=model
			dots.instance_count=mini(40,int(strip[3])-chunk)
			for j in dots.instance_count:
				var i=chunk+j
				var pos=Vector3(x[mini(i,x.size()-1)],strip[1]-.0003,strip[0]+.30*i)
				var turn=0.
				if x.size()>1:
					var left=maxi(0,i-1)
					var right=mini(x.size()-1,i+1)
					turn=atan2(x[right]-x[left],.3*(right-left))
				dots.set_instance_transform(j,Transform3D(Basis(Vector3.UP,angle+turn-PI*.5),pos.rotated(Vector3.UP,angle)))
			var part=MultiMeshInstance3D.new()
			part.multimesh=dots
			part.visibility_range_end=25. # quality: ok individual raised tactile dots
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			site.add_child(part)

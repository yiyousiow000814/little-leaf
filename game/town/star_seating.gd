extends RefCounted

# Star workstations share the same vertex groups across their three finishes.
# Tuck the seats inside. Collision follows the tabletop, even when the back
# of a chair sits a few centimetres beyond it.
static func stow(arrays: Array, key: String, mesh: ArrayMesh):
	if not key.begins_with("工作台_") and not key.begins_with("缝纫桌_"):
		return
	var pts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	if key.begins_with("缝纫桌_") and pts.size()==746:
		for j in range(578,746):
			pts[j].z -= .276
		mesh.set_meta("table_footprint",AABB(Vector3(-.6,0.,-.3),Vector3(1.2,1.03,.60)))
	elif key.begins_with("工作台_") and pts.size()==1262:
		# The low shelf supports the drawers and tool chest. Keep both
		# supports and leave a central opening for the 34 cm stool.
		var shelf := pts.slice(96,120)
		for j in 24:
			if pts[96+j].x>0.:pts[96+j].x=-.14
			if shelf[j].x<0.:shelf[j].x=.25
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var extra := PackedInt32Array()
		for i in indices:
			if i>=96 and i<120:
				extra.append(pts.size()+i-96)
		assert(extra.size()==36)
		indices.append_array(extra)
		arrays[Mesh.ARRAY_INDEX]=indices
		for attr in [Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
			var values=arrays[attr]
			values.append_array(values.slice(96,120))
			arrays[attr]=values
		pts.append_array(shelf)
		for j in range(120,188):
			pts[j]+=Vector3(.052,0.,-.48)
		mesh.set_meta("table_footprint",AABB(Vector3(-.8,0.,-.35),Vector3(1.6,1.301,.70)))
	arrays[Mesh.ARRAY_VERTEX]=pts

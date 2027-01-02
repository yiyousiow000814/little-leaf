extends RefCounted

# Only the short repair props are in this bank. Preserve the window spacing,
# panel thickness and wheel profiles. Widen the coach, never the wheel gauge.
static func workshop_car(arrays: Array):
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in points.size():
		var p := points[i]
		var x := absf(p.x)
		if x >= 1.2:
			# Outermost faces of the three existing repair meshes.
			p.x += .380 if p.x > 0. else -.384
		elif absf(x-.80) < .051 and p.y < 1.01:
			p.x -= .08*signf(p.x)
		# Lift only above the sill. Keep wheel radii and underframe intact.
		if p.y > 1.12:
			p.y = 1.12 + (p.y-1.12)*(4.2-1.12)/(3.64-1.12)
		points[i] = p
	arrays[Mesh.ARRAY_VERTEX] = points

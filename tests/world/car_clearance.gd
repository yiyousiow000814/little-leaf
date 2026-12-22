extends RefCounted
# Project the two full-size chassis onto both sets of axes. Adjacent
# lanes are closer than the sum of their bounding-circle radii.
static func body_gap(car,other):
	var gap=-INF
	var delta=other.position-car.position
	var h=car.heading
	for axis in [Vector2.UP,Vector2.RIGHT,h,h.orthogonal()]:
		var radius=2.71*(absf(h.dot(axis))+absf(axis.y))+1.40*(absf(h.orthogonal().dot(axis))+absf(axis.x))
		gap=maxf(gap,absf(delta.dot(axis))-radius)
	return gap

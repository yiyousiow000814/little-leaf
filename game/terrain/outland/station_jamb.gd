extends RefCounted
## Station 16633 abuts the 1932 glass entrance. The middle portal frame
## formerly stood on the sill. Seat it beside the opening, on the fixed
## side of the ticket lane, with the rear foot clear of the station wall.
const SIDE := -1.33
const SETBACK := .36

static func shell(models: Array):
	var arrays: Array = models[0][0][1]
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	if vertices.size() != 948*3: return
	var right := Vector3(-.5617,0,-.8274).normalized()
	var inward := Vector3(right.z,0,-right.x)
	var origin := Vector3(6698.48,56.30,7759.27)
	# Three matching bays. The middle one includes both plinths, posts,
	# knee braces and tie beam. Keep sections rigid, shorten only the beam.
	for i in range(468*3,684*3):
		var v := (vertices[i]-origin).dot(inward)
		var pull := 0.
		if i>=660*3:
			pull=SETBACK*clampf((v-.20)/2.20,0.,1.)
		elif i>=564*3:
			pull=SETBACK
		vertices[i]+=right*SIDE-inward*pull
	arrays[Mesh.ARRAY_VERTEX]=vertices

static func room(rows: PackedFloat32Array, kind: int):
	# Keep the children's height marks on the front column and use the
	# same centres for the embedded collision shapes and visible shaft.
	if kind==0 and rows.size()==17*20:
		for i in 16: rows[20*i+3]+=SIDE
	elif kind==1 and rows.size()==6*20:
		rows[2*20+3]+=SIDE
		rows[3*20+3]+=SIDE
		rows[3*20+11]+=SETBACK

extends RefCounted
## Boat house 344, workshop only. Work in the same frame as the interior
## so neither the water channel nor the adjoining boat bay is resurfaced.
const ORIGIN := Vector3(22747.45,1.67,14765.66)
const RIGHT := Vector3(-.9725,0.,-.2328)
const INWARD := Vector3(-.2328,0.,.9725)

static func finish(packet: int, geometry: Array) -> void:
	var cap := packet==83818
	if not cap and packet!=109192:return
	var vertices: PackedVector3Array=geometry[0].to_vector3_array()
	var colours: PackedColorArray=geometry[2].to_color_array()
	# The workshop partition already has a framed doorway. Cut both
	# faces of the obsolete backing behind its clear span.
	var normals: PackedVector3Array=geometry[1].to_vector3_array()
	var faces := {}
	for start in range(0,vertices.size(),3):
		var first := vertices[start]-ORIGIN
		if first.length_squared()>170.:continue
		var lo := Vector3.INF
		var hi := -Vector3.INF
		for i in range(start,start+3):
			var delta := vertices[i]-ORIGIN
			var p := Vector3(delta.dot(RIGHT),delta.y,delta.dot(INWARD))
			lo=lo.min(p)
			hi=hi.max(p)
		if lo.x < -4.51 or hi.x > 4.51 or lo.z < -.01 or hi.z > 11.61:continue
		if not cap and hi.x-lo.x>8.5 and hi.y-lo.y>2.4 and hi.z-lo.z<.006:
			if absf(lo.z-4.91)<.007 or absf(lo.z-4.97)<.007:
				var near_side := lo.z<4.94
				if not faces.has(near_side):faces[near_side]=[]
				faces[near_side].append(start)
		if cap:
			# The old stone top sat 20 mm above the timber, through the
			# woven mat and stool feet. Recess it just below the boards.
			if lo.y<.018 or hi.y>.022 or hi.z>5.:continue
			for i in range(start,start+3):vertices[i].y=ORIGIN.y-.009
		else:
			# Warm backing on inward faces only. Keep stained exterior,
			# entrance cuts, glass, door leaves and the dark boat side.
			if lo.y<-.005 or hi.y>2.58:continue
			var side := hi.x-lo.x<.006 and absf(absf(lo.x)-4.34)<.007
			var lining := hi.z-lo.z<.006 and (absf(lo.z-.15)<.007 or absf(lo.z-4.91)<.007)
			if not side and not lining:continue
			for i in range(start,start+3):
				colours[i]=Color("d4bb92") if side else Color("e6d5b8")
	if faces.get(true,[]).size()==2 and faces.get(false,[]).size()==2:
		for near_side in [true,false]:
			var z := 4.91 if near_side else 4.97
			var first: int=faces[near_side][0]
			var normal := normals[first]
			var colour := colours[first]
			for rect in [Rect2(-4.3,.02,2.92,2.45),Rect2(-.18,.02,4.48,2.45),Rect2(-1.38,2.15,1.2,.32)]:
				var left: float=rect.position.x
				var right: float=rect.end.x
				var low: float=rect.position.y
				var high: float=rect.end.y
				var quad := [Vector2(left,low),Vector2(right,low),Vector2(right,high),Vector2(left,high)]
				var order := [0,2,1,0,3,2] if near_side else [0,1,2,0,2,3]
				for j in 6:
					var point: Vector2=quad[order[j]]
					var vertex := ORIGIN+RIGHT*point.x+INWARD*z+Vector3.UP*point.y
					if is_equal_approx(left,-4.3):
						vertices[faces[near_side][int(j>=3)]+j%3]=vertex
					else:
						vertices.append(vertex)
						normals.append(normal)
						colours.append(colour)
		geometry[1]=normals.to_byte_array()
	geometry[0]=vertices.to_byte_array()
	if not cap:geometry[2]=colours.to_byte_array()

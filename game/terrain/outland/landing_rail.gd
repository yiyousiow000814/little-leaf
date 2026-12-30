extends RefCounted
## Continue the handrail at both shoulders of the rest-area landing.
## Reuse the existing round posts, ferrules and rail sections, including
## their finish. The same triangles are drawn and used for walking.

static func finish(arrays:Array):
	var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	if v.size()!=512*3:return
	var n:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var c:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
	var right:=(v[248*3]-v[380*3]).normalized()
	var back:=right.cross(Vector3.UP)
	for side in [-1,1]:
		var out:Vector3=right*side
		var first:=248*3 if side==1 else 380*3
		var head:=Vector3.ZERO
		for i in range(first+60*3,first+72*3):head+=v[i]
		head/=36.

		for bay in [1.,1.96]:
			for i in range(first+42*3,first+72*3):
				v.append(v[i]+out*bay)
				n.append(n[i])
				c.append(c[i])
		var run:=(back*2.21-Vector3.UP*1.19).normalized()
		var turn:=Basis(out,Vector3.UP,out.cross(Vector3.UP))*Basis(run,right.cross(run),right).transposed()
		# Derive both tube centre lines from the slope of the stairs.
		for tube in 2:
			var start:int=first+21*3*tube
			var base:=head+Vector3.UP*(.93 if tube==0 else .49)
			for i in range(start,start+21*3):
				var delta:=v[i]-base
				var along:=delta.dot(run)
				var offset:=turn*(delta-run*along)
				v.append(base+out*(1.96 if along>1. else .0)+offset)
				n.append((turn*n[i]).normalized())
				c.append(c[i])
	arrays[Mesh.ARRAY_VERTEX]=v
	arrays[Mesh.ARRAY_NORMAL]=n
	arrays[Mesh.ARRAY_COLOR]=c

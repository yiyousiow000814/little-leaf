extends RefCounted
## One continuous eave loop per tier. Adjacent facets must agree on the
## distance around the roof. Reprojecting each face separately tears the rows.
static func unwrap(points:PackedVector3Array,plan:PackedVector2Array,height:PackedVector2Array)->bool:
	var start:=0
	var run:=0.
	var last:=-INF
	while start<points.size():
		var low:=points[start].y
		var high:=points[start+2].y
		if high<=low:return false
		if low!=last:run=0.
		var stop:=start
		var loops:=[{},{}]
		var span:=[0.,0.]
		var rise:=0.
		var edges:=0
		while stop<points.size():
			var a:=points[stop]
			var b:=points[stop+1]
			var c:=points[stop+2]
			if a.y!=low or c.y!=high:break
			if b.y==low:
				loops[0][a]=span[0]
				span[0]+=a.distance_to(b)
				rise+=minf(a.distance_to(c),b.distance_to(c))
				edges+=1
			else:
				loops[1][c]=span[1]
				span[1]+=c.distance_to(b)
			stop+=3
		if edges==0 or span[0]<.001:return false
		rise/=edges
		var rate:float=(span[1]-span[0])/rise
		for i in range(start,stop,3):
			var first:=points[i]
			if not loops[0].has(first):return false
			var phase:float=loops[0][first]/span[0]
			for k in range(i,i+3):
				var p:=points[k]
				var ring:=int(p.y==high)
				var u:float=loops[ring].get(p,0.)/maxf(.001,span[ring])
				if span[ring]<.001:u=phase
				# Keep the closing triangle on the short side of the wrap.
				u+=roundf(phase-u)
				plan[k]=Vector2(u,span[ring])
				height[k]=Vector2(run+rise*ring,rate)
		run+=rise
		start=stop
		last=high
	return true

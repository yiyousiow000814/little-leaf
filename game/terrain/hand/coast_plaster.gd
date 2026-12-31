extends RefCounted
## Legacy lime chips are detached triangles 26 mm in front of the plaster.
## Intersect with the original front wall strips, keeping a reveal around
## joinery. Neither the door geometry nor the house archive is rewritten.
const CHIP = 0xc4ae88
const LIME = [0xe6d3b0,0xe3c79c,0xe8dcc4,0xdfb58c,0xd99f80,0xcf8a5c,0xc9b58f]

static func fit(data:Array, on_leaf:=false) -> int:
	if data.is_empty():return 0
	var colors = data[2].to_color_array()
	var chips = {}
	for i in range(0, colors.size(), 3):
		if colors[i].to_rgba32() >> 8 == CHIP:chips[i]=true
	if chips.is_empty():return 0
	var pts = data[0].to_vector3_array()
	var normals = data[1].to_vector3_array()
	var keep = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var prev = 0
	for i in chips:
		for c in 3:
			var stride = 16 if c==2 else 12
			keep[c].append_array(data[c].slice(prev*stride,i*stride))
		prev=i+3
		if on_leaf:continue
		var a:Vector3 = pts[i]
		var across:Vector3 = (pts[i+2]-a).normalized()
		var back:Vector3 = across.cross(Vector3.UP)
		var width:float = a.distance_to(pts[i+2])
		var height:float = pts[i+1].y-a.y
		# Preserve the worn patch only where masonry spans its full height.
		var finish:Color = colors[i]
		var start = INF
		var end = -INF
		for j in range(0,colors.size(),3):
			if colors[j].to_rgba32() >> 8 not in LIME:continue
			if normals[j].dot(back)<.999:continue
			if absf((a-pts[j]).dot(back)-.026)>.005:continue
			var lo = minf(pts[j].y,minf(pts[j+1].y,pts[j+2].y))
			var hi = maxf(pts[j].y,maxf(pts[j+1].y,pts[j+2].y))
			if lo>a.y+.001 or hi<a.y+height+.09:continue
			var left = INF
			var right = -INF
			for m in range(j,j+3):
				var distance = (pts[m]-a).dot(across)
				left = minf(distance,left)
				right = maxf(distance,right)
			var l = maxf(0.,left+.12)
			var r = minf(width,right-.12)
			if r-l>end-start:
				finish=colors[j]
				start=l
				end=r
		if end-start<.12:continue
		# Keep the surveyed wear near the damp plinth. A shallow broken
		# edge blends into the lime instead of a separate upright wedge.
		var span = end-start
		var h = minf(height,span*.55)
		var root = a+across*start-back*.019
		var seed = int(round(width*1000))%13
		var tone = finish.lerp(colors[i],.38)
		var strip = PackedVector3Array()
		var count = maxi(5,ceili(span/.041))
		for j in count+1:
			var t = float(j)/count
			var rise = h*(.54+.14*sin(seed+9.*t)+.19*sin(41.*t+seed*2.))*(1.-absf(t*2.-1.))
			var foot = root+across*span*t
			if j>0:
				var q = strip[strip.size()-2]
				var r = strip[strip.size()-1]
				var peak = foot+Vector3.UP*rise
				if j>1:keep[0].append_array(PackedVector3Array([q,r,foot]).to_byte_array())
				if j<count:keep[0].append_array(PackedVector3Array([r,peak,foot]).to_byte_array())
			strip.append(foot)
			strip.append(foot+Vector3.UP*rise)
		for j in (count-1)*2:
			keep[1].append_array(data[1].slice(i*12,(i+3)*12))
			keep[2].append_array(PackedColorArray([tone,tone,tone]).to_byte_array())

	for c in 3:
		var stride = 16 if c==2 else 12
		keep[c].append_array(data[c].slice(prev*stride))
		data[c]=keep[c]
	return chips.size()

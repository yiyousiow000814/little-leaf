extends RefCounted
## Keep the position, width, crown and colour of each imported ash rib.
## The two sides were decimated separately in the GLB. Resample the room
## face once, then give both edges the same section so the joints line up.
const PROFILE=[
	Vector2(-1.55,2.30),Vector2(-1.527,2.445),Vector2(-1.434,2.57),
	Vector2(-1.24,2.66),Vector2(-.675,2.75),Vector2(-.278,2.92),
	Vector2(-.03,2.975),Vector2(.66,2.99),Vector2(1.14,2.915),
	Vector2(1.48,2.76),Vector2(1.684,2.532)]
const STEPS=5

static func refine(src):
	var v=src[Mesh.ARRAY_VERTEX]
	var source=src[Mesh.ARRAY_INDEX]
	var graph=[]
	graph.resize(v.size())
	for j in graph.size():graph[j]=[]
	for j in range(0,source.size(),3):
		for k in 3:
			graph[source[j+k]].append(source[j+(k+1)%3])
	var seen={}
	var removed={}
	var out=[]
	out.resize(Mesh.ARRAY_MAX)
	var points=PackedVector3Array()
	var normals=PackedVector3Array()
	var colors=PackedColorArray()
	var indices=PackedInt32Array()
	var count=0
	for start in graph.size():
		if start in seen or v[start].y<2.25:continue
		var group=[start]
		seen[start]=true
		var low=v[start]
		var high=low
		var cursor=0
		while cursor<group.size():
			var j=group[cursor]
			cursor+=1
			low=low.min(v[j])
			high=high.max(v[j])
			for k in graph[j]:
				if k not in seen:
					group.append(k)
					seen[k]=true
		var span=high-low
		# Exclude the much denser, wider glasshouse hoops.
		if group.size()<40 or group.size()>64 or span.z<3.2 or span.x>.06 or low.y<2.27 or low.y>2.35:continue
		var profile=[]
		for mark in PROFILE:
			var sample=mark
			var best=INF
			for k in group:
				var p=Vector2(v[k].z,v[k].y)
				# Prefer the inner edge where the crown rises toward the centre.
				var score=p.distance_squared_to(mark)+.048*(p.y-mark.y)
				if score<best:
					best=score
					sample=p
			profile.append(sample)
		for k in group:removed[k]=true
		count+=1
		var tint=src[Mesh.ARRAY_COLOR][start]
		var path=PackedVector2Array()
		for k in profile.size()-1:
			var a=profile[k]
			var b=profile[k+1]
			var pre=profile[maxi(0,k-1)]
			var post=profile[mini(k+2,profile.size()-1)]
			var r=a.distance_to(b)/3.
			for step in STEPS:
				path.append(a.bezier_interpolate(a+(b-pre).normalized()*r,b-(post-a).normalized()*r,b,float(step)/STEPS))
		path.append(profile[-1])
		for k in path.size():
			var p=path[k]
			var slope=(path[mini(k+1,path.size()-1)]-path[maxi(0,k-1)]).normalized()
			var up=Vector3(0.,slope.x,-slope.y)
			var center=Vector3((low.x+high.x)*.5,p.y,p.x)
			var dx=Vector3.RIGHT*.0205
			var dy=up*.042
			var base=points.size()
			for corner in [center-dx,center+dx,center+dx+dy,center-dx+dy]:
				points.append(corner)
			var bevel=[-up-Vector3.RIGHT,-up+Vector3.RIGHT,up+Vector3.RIGHT,up-Vector3.RIGHT]
			for j in 4:
				normals.append(bevel[j].normalized())
				# The recess is dimmer toward the concealed face.
				tint.a=1. if j<2 else 0.
				colors.append(tint)
			if k>0:
				for j in 4:
					var a=base+j
					var b=base+(j+1)%4
					indices.append_array(PackedInt32Array([a-4,a,b-4,b-4,a,b]))
			if k==0:indices.append_array(PackedInt32Array([base,base+1,base+2,base,base+2,base+3]))
			if k==path.size()-1:indices.append_array(PackedInt32Array([base,base+2,base+1,base,base+3,base+2]))
	if not count:return null
	var remain=PackedInt32Array()
	for k in source:
		if k not in removed:remain.append(k)
	src[Mesh.ARRAY_INDEX]=remain
	out[Mesh.ARRAY_VERTEX]=points
	out[Mesh.ARRAY_NORMAL]=normals
	out[Mesh.ARRAY_COLOR]=colors
	out[Mesh.ARRAY_INDEX]=indices
	return out

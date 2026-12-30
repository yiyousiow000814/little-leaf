extends RefCounted
# Measured profiles for two raised streets. Interior floors stay fixed.
const STREET := [
	[Vector3(10177.7,87.8,10195.1),Vector3(10187.7,88.6,10192.9),Vector3(10197.6,89.56,10190.6),Vector3(10207.6,90.93,10188.4)],
	[Vector3(10175.7,85.82,10212.9),Vector3(10185.2,86.6,10214.4),Vector3(10194.7,87.4,10215.9),Vector3(10204.2,87.92,10217.4)],
]
static func profile(p: Vector3, spawn: bool, span:=2.65) -> float:
	if p.x<10174. or p.x>10208. or p.z<10184. or p.z>10223.:return -1.
	var north:=p.z<10203.
	var axis:Array=STREET[0 if north else 1]
	var start:Vector3=axis[0]
	var dir:Vector3=axis[1]-start
	dir.y=0.
	dir=dir.normalized()
	var along:=dir.dot(p-start)
	var cross:=absf(dir.cross(Vector3.UP).dot(p-start))
	var end:=29. if north else 23.
	if along<-.4 or along>end+(.0 if span<=2.65 else 3.2) or cross>(span if spawn else 6.5):return -1.
	var i:=0
	while i<2 and p.x>axis[i+1].x:i+=1
	var base:Vector3=axis[i]
	var v:Vector3=axis[i+1]-base
	var h:=v.y
	v.y=0.
	var datum:=base.y+h*(p-base).dot(v)/v.length_squared()
	# Blend back into the existing upper street, keeping both edges level
	# with the baked centreline at the uphill end of the cut.
	if north:
		datum+=.228*smoothstep(10.2,18.2,along)*(1.-smoothstep(20.,32.,along))
	if spawn:return datum
	var w:=(1.-smoothstep(end-4.,end,along))*(1.-smoothstep(5.,6.5,cross))
	return maxf(p.y,lerpf(p.y,datum,w))

# Fixed keys are offsets in houses00. IDs 3354, 5411, 3368 respectively.
# Threshold, local right, distance to kerb, previous porch vertex count, risers.
const STOOPS:={
	3424271:[Vector3(10182.993,86.47,10219.0206),Vector3(-.9875,0.,-.1573),1.908,558,0],
	8197861:[Vector3(10185.2984,88.6,10189.375),Vector3(.9757,0.,-.2192),1.209,558,1],
	3787716:[Vector3(10191.700,87.2,10210.300),Vector3(.9875,0.,.1573),2.065,450,1]
}
static func _normal(v: PackedVector3Array,n: PackedVector3Array,f:int):
	var normal:=(v[f+2]-v[f]).cross(v[f+1]-v[f]).normalized()
	if normal.dot(n[f])<0.:normal=-normal
	for i in range(f,f+3):n[i]=normal

static func _apron(g:Array,spec:Array):
	var v:PackedVector3Array=g[0].to_vector3_array()
	var n:PackedVector3Array=g[1].to_vector3_array()
	var c:PackedColorArray=g[2].to_color_array()
	var origin:Vector3=spec[0]
	var r:Vector3=spec[1]
	var out:=r.cross(Vector3.UP)
	var depth:float=spec[2]
	var cut:int=spec[3]
	# The former exposed steps and their rails all belong to this slab.
	if v.size()<=cut:return
	for i in cut:
		var d:=v[i]-origin
		if absf(d.dot(r))>.8 or d.dot(out)<-.01 or d.dot(out)>3.34:return
	var donor:=v.slice(0,36)
	var landing:=72 if spec[4]==0 else 36
	for i in landing:
		var d:=donor[i%36]-origin
		var side:=signf(d.dot(r))
		var p:=origin+r*side
		var top:=origin.y-.04
		if (d.dot(out)>.5 and landing==72 and i<36) or (d.dot(out)<=.5 and i>=36):
			p+=out*1.2
		elif d.dot(out)>.5:
			p+=out*(depth+.035)
			# The flush slab follows the crossfall. A one-step entry
			# takes its single rise at the street end of the landing.
			var street:=profile(p,true,3.6)
			if street<0.:return
			if spec[4]==0:top=street-.009
			else:top=origin.y-.04
		p.y=top if d.y>-.15 else 82.6
		v[i]=p
	for i in range(36,landing):
		n[i]=n[i-36]
		c[i]=c[i-36]
	for i in range(0,landing,3):_normal(v,n,i)
	g[0]=(v.slice(0,landing)+v.slice(cut)).to_byte_array()
	g[1]=(n.slice(0,landing)+n.slice(cut)).to_byte_array()
	g[2]=(c.slice(0,landing)+c.slice(cut)).to_byte_array()

static func _timber(v:PackedVector3Array,n:PackedVector3Array,c:PackedColorArray,a:Vector3,b:Vector3,wide:float,deep:float,tint:Color):
	var axis:=(b-a).normalized()
	var side:=Vector3.RIGHT if absf(axis.y)>.98 else Vector3.UP.cross(axis).normalized()
	var normal:=axis.cross(side).normalized()
	var pts:=PackedVector3Array()
	for end in [a,b]:
		for corner in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:
			pts.append(end+(side*corner.x*wide+normal*corner.y*deep)*.5)
	for face in [[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]:
		var nor:Vector3=(pts[face[2]]-pts[face[0]]).cross(pts[face[1]]-pts[face[0]]).normalized()
		for i in [0,1,2,2,3,0]:
			v.append(pts[face[i]])
			n.append(nor)
			c.append(tint)

# Timber posts and rails follow the street station. Stop at each threshold.
const GUARDS := [
	[[1.31,-2.64],[7.59,-2.64],[7.69,-3.78,88.56]],
	[[9.61,-3.78,88.56],[9.73,-2.64],[15.5,-2.69],[17.15,-2.72]],
	[[.11,2.63],[10.2,2.63],[14.9,2.6],[17.5,2.6],[20.3,2.57],[22.74,2.57]],
	[[.11,2.63],[.11,.94],[1.31,-2.64]],
	[[.32,-2.89],[14.33,-2.89],[14.44,-4.86,87.16]],
	[[16.36,-4.86,87.16],[16.48,-2.89],[21.1,-2.89]],
	[[.55,2.89],[7.10,2.89],[7.2,4.72,86.43]],
	[[9.12,4.72,86.43],[9.24,2.89],[19.75,2.89]],
	[[.32,-2.89],[.55,2.89]],
]
static func _guards(v:PackedVector3Array,n:PackedVector3Array,c:PackedColorArray):
	var posts:={}
	for idx in GUARDS.size():
		var axis:Array=STREET[0 if idx<4 else 1]
		var dir:Vector3=axis[1]-axis[0]
		dir.y=0.
		dir=dir.normalized()
		var past:=Vector3.INF
		for item in GUARDS[idx]:
			var p:Vector3=axis[0]+dir*item[0]+dir.cross(Vector3.UP)*item[1]
			p.y=item[2] if item.size()>2 else profile(p,true,3.6)
			var count:=1 if not past.is_finite() else ceili(p.distance_to(past)/1.45)
			var from:=past
			for j in range(1,count+1):
				var here:=p if j==count else from.lerp(p,float(j)/count)
				if not posts.has(here):
					posts[here]=true
					_timber(v,n,c,here-Vector3.UP*.14,here+Vector3.UP*1.155,.095,.095,Color("704937"))
					_timber(v,n,c,here+Vector3.UP*1.155,here+Vector3.UP*1.18,.11,.11,Color("a27449"))
				if past.is_finite():
					for h in [.32,.70,1.10]:
						var dy:Vector3=Vector3.UP*h
						_timber(v,n,c,past+dy,here+dy,.054 if h<1 else .084,.06 if h<1 else .074,Color("805432") if h<1 else Color("94663c"))
				past=here

static func fit(source:String,offset:int,g:Array):
	if source=="town/oldcity/houses00.bin" and STOOPS.has(offset):
		_apron(g,STOOPS[offset])
		return
	var deck:=source=="town/oldcity/streets00.bin" and offset==10324706
	var rail:=source=="town/oldcity/fixtures00.bin" and offset==6573450
	if source=="town/oldcity/earth00.bin" and offset in [3842408,3985542]:
		var prefix:=3564 if offset==3842408 else 8496
		if g[0].size()/12!=(4428 if offset==3842408 else 10962):return
		for j in 3:g[j]=g[j].slice(0,prefix*(16 if j==2 else 12))
		return
	if not (deck or rail):return
	var v:PackedVector3Array=g[0].to_vector3_array()
	var n:PackedVector3Array=g[1].to_vector3_array()
	var color:PackedColorArray=g[2].to_color_array()
	if rail:
		if v.size()!=19971:return
		v=v.slice(0,630)+v.slice(4599,5985)+v.slice(12222)
		n=n.slice(0,630)+n.slice(4599,5985)+n.slice(12222)
		color=color.slice(0,630)+color.slice(4599,5985)+color.slice(12222)
		_guards(v,n,color)
		g[0]=v.to_byte_array()
		g[1]=n.to_byte_array()
		g[2]=color.to_byte_array()
		return
	if v.size()!=8823:return
	var edges:={}
	for f in range(0,v.size(),3):
		if v[f].x<10172. or v[f].x>10210. or v[f].z<10182. or v[f].z>10226.:continue
		var changed:=false
		for j in range(f,f+3):
			var h:=profile(v[j],false)
			if h<0. or absf(h-v[j].y)<.0001:continue
			v[j].y=h
			changed=true
		if changed:_normal(v,n,f)
		for i in 3:
			var p:=v[f+i]
			var q:=v[f+(i+1)%3]
			var k:=Vector4(p.x,p.z,q.x,q.z) if p<q else Vector4(q.x,q.z,p.x,p.z)
			if edges.has(k):edges.erase(k)
			else:edges[k]=[p,q]
	if deck:
		for edge in edges.values():
			var a:Vector3=edge[0]
			var b:Vector3=edge[1]
			var mid:Vector3=(a+b)*.5
			if profile(mid,false)<0.:continue
			var base_a:=Vector3(a.x,82.,a.z)
			var base_b:=Vector3(b.x,82.,b.z)
			var normal:=(b-a).cross(Vector3.DOWN).normalized()
			if normal.length_squared()<.9:continue
			if a.distance_squared_to(b)>.001:
				# A shadow joint under the coping separates paving from the retaining wall.
				var lining:=normal*.019
				var cap:=lining+Vector3.DOWN*.115
				_timber(v,n,color,a+cap,b+cap,.093,.128,Color("ab9b7d"))
				cap+=Vector3.DOWN*.108
				_timber(v,n,color,a+cap,b+cap,.076,.052,Color("7d6d5a"))
			for point in [b,a,base_a,base_a,base_b,b]:
				v.append(point)
				n.append(normal)
				color.append(Color("907f69") if point.y<82.1 else Color("b7a38b"))
	g[0]=v.to_byte_array()
	g[1]=n.to_byte_array()
	g[2]=color.to_byte_array()

static func raised(walker, places)->bool:
	var p:Vector3=walker.foot
	var datum:=profile(p,true)
	if datum<0 or p.y>=datum-.14:return false
	var ray:=PhysicsRayQueryParameters3D.create(Vector3(p.x,datum+.16,p.z),Vector3(p.x,datum-.16,p.z),1|8)
	var result=walker.world.get_world_3d().direct_space_state.intersect_ray(ray)
	if result.is_empty() or result.normal.y<.94 or not places.is_ancestor_of(result.collider):return false
	if walker.barrier(result.position):return false
	walker.foot=result.position
	walker.world.cam.position=result.position+Vector3.UP*walker.EYE
	walker.spawn_retry=0.
	return true

static func masks()->Array:
	var plots:=[]
	for spec in STOOPS.values():
		var p:Vector3=spec[0]
		var r:Vector3=spec[1]
		var axis:=r.cross(Vector3.UP)
		var xy:=[]
		for u in [Vector2(-1.26,-.38),Vector2(-1.26,spec[2]+.22),Vector2(1.26,spec[2]+.22),Vector2(1.26,-.38)]:
			var v:Vector3=p+r*u.x+axis*u.y
			xy.append([v.x,v.z])
		plots.append(["oldcity",spec[0],xy])
	return plots

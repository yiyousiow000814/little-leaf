extends RefCounted
# Measured profiles for two raised streets. Interior floors stay fixed.
const STREET := [
	[Vector3(10177.7,87.8,10195.1),Vector3(10187.7,88.6,10192.9),Vector3(10197.6,89.56,10190.6),Vector3(10207.6,90.93,10188.4),Vector3(10209.23,91.25,10188.04),Vector3(10211.34,91.23,10187.58)],
	[Vector3(10175.7,85.82,10212.9),Vector3(10185.2,86.6,10214.4),Vector3(10194.7,87.4,10215.9),Vector3(10204.2,87.92,10217.4),Vector3(10213.7,89.07,10218.9),Vector3(10215.31,89.01,10219.17)],
]
static func profile(p: Vector3, spawn: bool, span:=2.65) -> float:
	if p.x<10174. or p.x>10218. or p.z<10184. or p.z>10223.:return -1.
	var north:=p.z<10203.
	var axis:Array=STREET[0 if north else 1]
	var start:Vector3=axis[0]
	var dir:Vector3=axis[1]-start
	dir.y=0.
	dir=dir.normalized()
	var along:=dir.dot(p-start)
	var cross:=absf(dir.cross(Vector3.UP).dot(p-start))
	var end:=33.7 if north else 39.7
	if along<-.4 or along>end+(.0 if span<=2.65 else 3.2) or cross>(span if spawn else 6.5):return -1.
	var i:=0
	while i<4 and p.x>axis[i+1].x:i+=1
	var base:Vector3=axis[i]
	var v:Vector3=axis[i+1]-base
	var h:=v.y
	v.y=0.
	var datum:=base.y+h*(p-base).dot(v)/v.length_squared()
	# Blend back into the existing upper street, keeping both edges level
	# with the baked centreline at the uphill end of the cut.
	if north:datum+=.073*smoothstep(end-6.,end,along)
	if spawn:return datum
	var w:=1.-smoothstep(3.,3.45,cross)
	return lerpf(p.y,datum,w)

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
	[[1.31,-2.64],[2.68,-2.64]],
	[[4.04,-2.64],[7.59,-2.64],[7.69,-3.78,88.56]],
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
		var axis:Array=STREET[0 if idx<5 else 1]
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

# The green door on 5411's west wall serves the upstairs dwelling.
static func _side(v:PackedVector3Array,n:PackedVector3Array,c:PackedColorArray):
	var home:=Vector3(10185.2984,88.6,10189.375)
	var u:=Vector3(.9757,0.,-.2192).normalized()
	var inward:=Vector3(u.z,0.,-u.x)
	var begin:=home-u*5.28-inward*1.238
	begin.y=profile(begin,true,3.6)
	var landing:=home-u*5.28+inward*4.23
	var end:=home-u*5.28+inward*5.55
	for pair in [[begin,landing],[landing,end]]:
		var a:Vector3=pair[0]
		var b:Vector3=pair[1]
		var bays:=ceili(a.distance_to(b)/.63)
		var prev:=a
		for j in range(1,bays+1):
			var knot:=a.lerp(b,float(j)/bays)
			var inset:=(knot-prev).normalized()*.002
			var strip:=Vector3.DOWN*.071
			_timber(v,n,c,prev+strip+inset,knot+strip-inset,1.2,.142,Color("c6b499"))
			prev=knot
		# The hewn slabs sit on a continuous stone bed, including at the joints.
		var bed:=Vector3.DOWN*.054
		_timber(v,n,c,a+bed,b+bed,1.193,.084,Color("948573"))
		for side in [-1.,1.]:
			var face:Vector3=u*.59*side
			var top_a:Vector3=a+face+Vector3.DOWN*.09
			var top_b:Vector3=b+face+Vector3.DOWN*.09
			var low_a:=Vector3(top_a.x,82.,top_a.z)
			var low_b:=Vector3(top_b.x,82.,top_b.z)
			var verts:=[top_a,top_b,low_b,low_b,low_a,top_a]
			if side<0.:verts.reverse()
			for point in verts:
				v.append(point)
				n.append(u*side)
				c.append(Color("a79278"))
	_timber(v,n,c,end-u*.59-Vector3.UP*3.33,end+u*.59-Vector3.UP*3.33,.055,6.45,Color("a79278"))
	for side in [-1.,1.]:
		var prev:=Vector3.INF
		var offset:Vector3=u*.55*side
		for j in 6:
			var here:Vector3=begin.lerp(landing,j/5.)+offset
			_arm(v,n,c,prev,here)
			prev=here
		if side<0.:
			_arm(v,n,c,prev,end+offset)
			_arm(v,n,c,end+offset,end-offset)

static func _arm(v:PackedVector3Array,n:PackedVector3Array,c:PackedColorArray,prev:Vector3,p:Vector3):
	_timber(v,n,c,p-Vector3.UP*.08,p+Vector3.UP*1.105,.085,.085,Color("704937"))
	if prev.is_finite():
		for h in [.32,.68,1.068]:
			var lift:Vector3=Vector3.UP*h
			_timber(v,n,c,prev+lift,p+lift,.068,.064,Color("875736"))

# Move each of the four bollards as one body. 1.5 m clear between caps.
static func _posts(g:Array):
	var v:PackedVector3Array=g[0].to_vector3_array()
	var orig:=Vector3(10216.6,0.,10219.58)
	# Heights on the four sidewalk triangles, post shoes sunk 6 cm.
	var bearing:=[89.2534,89.1634,89.1264,89.0966]
	var right:=Vector3(-.166,0.,.986).normalized()
	var row:=[Vector3(10216.8,89.07038,10217.3),Vector3(10216.5,89.00922,10218.8),
		Vector3(10216.4,88.97591,10220.4),Vector3(10216.9,88.96024,10221.9)]
	for j in v.size():
		if absf(v[j].x-orig.x)>1.:continue
		for i in 4:
			if v[j].distance_squared_to(row[i])<.57:
				v[j]+=orig+Vector3.UP*(float(bearing[i])-.06)+right*(i-1.5)*1.966-row[i]
				break
	g[0]=v.to_byte_array()

static func fit(source:String,offset:int,g:Array):
	preload("res://terrain/places/dock_grades.gd").fit(source, offset, g)
	if source=="town/oldcity/streets00.bin" and offset==19219791:_posts(g)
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
		if v[f].x<10172. or v[f].x>10220. or v[f].z<10182. or v[f].z>10226.:continue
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
		_side(v,n,color)
		for edge in edges.values():
			var a:Vector3=edge[0]
			var b:Vector3=edge[1]
			var mid:Vector3=(a+b)*.5
			if profile(mid,false)<0. or mid.x>10206.:continue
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

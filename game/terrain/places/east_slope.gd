extends RefCounted
## East slope. Work in metres in each house's own frame. Clip clapboards
## to the surveyed wall triangles so the reveals and all exits stay open.
const Kit=preload("res://town/homes/homes.gd")
const SIDES={10388674:10761,10397403:10761,10400394:10762,10409362:10762,10596322:10774,10605590:10774,1706572:4270,1728509:4270}
const ROOFS={10386028:10761,10398660:10762,10592596:10774,1711567:4270}
const PAINT={10761:"a9c0c4",10762:"c4cdb4",10774:"e9e0d0",4270:"d08a74"}
var frames={}
func _init():
	var anchors=JSON.parse_string(FileAccess.get_file_as_string("res://town/fogport/houses.json")).anchors
	for id in PAINT:
		var r=anchors[str(id)]
		frames[id]=Transform3D(Basis(Vector3.UP,-r[5]),Vector3(r[0],r[1],r[2]))

func apply(source,key,geo,homes,meshes,shops):
	if source=="town/fogport/streets00.bin" and key in [13844619,13874228,14011802,14012644]:
		# The port's deck boards share a stream with darker submerged piles.
		var c=geo[2].to_color_array()
		for i in range(c.size()):
			var t:Color=c[i]
			if t.r<.40 or t.r>.50 or absf(t.g-.755*t.r)>.009 or absf(t.b-.598*t.r)>.009:continue
			c[i]=Color("d7c19d").darkened((.49-t.r)*1.48)
		geo[2]=c.to_byte_array()
		return
	if source=="town/fogport/yards00.bin" and key==3768520:
		garden(geo,homes,meshes)
		return
	if source!="town/fogport/houses00.bin":return
	if key in PANES:
		reveals(PANES[key],geo,homes,meshes)
		return
	if key==1711567:
		# The export ended 16 cm inside each gable. Continue both the
		# slate and its soffit through the bargeboards.
		var roof_frame:Transform3D=frames[4270]
		var verts=geo[0].to_vector3_array()
		for j in verts.size():
			var z=(roof_frame.affine_inverse()*verts[j]).z
			if absf(z+5.88)<.01 or absf(z-5.80)<.01:
				verts[j]+=roof_frame.basis.z*signf(z)*.34
		geo[0]=verts.to_byte_array()
	if ROOFS.has(key):
		eaves(ROOFS[key],homes,meshes)
		shops.tiled_faces(geo,homes,meshes,frames[ROOFS[key]],[null,null,null,null,"577283"],true)
		return
	if not SIDES.has(key):return
	var id:int=SIDES[key]
	var at:Transform3D=frames[id]
	var loc:PackedVector3Array=at.affine_inverse()*geo[0].to_vector3_array()
	var col:PackedColorArray=geo[2].to_color_array()
	var b=Kit.Body.new()
	for i in range(0,loc.size(),3):
		if col[i].to_html(false)!=PAINT[id]:continue
		var tri=[loc[i],loc[i+1],loc[i+2]]
		var n:Vector3=(tri[1]-tri[0]).cross(tri[2]-tri[0]).normalized()
		if absf(n.y)>.02:continue
		if n.dot(tri[0])<0.:n=-n
		var v=Vector3.UP.cross(n).normalized()
		var plane=n.dot(tri[0])
		var points=[]
		for p in tri:points.append(Vector2(v.dot(p),p.y))
		if id==4270:
			courses(b,points,v,n,plane,0.,13.4,.113,.325,"d08a74",false)
		else:
			if id==10761:
				# The timber stops at floor level, while the exposed plinth
				# continues down to the sloping lawn. Follow each bottom edge
				# once so the door and the recessed wing stay open.
				var foot=[]
				for p in points:
					if absf(p.y)<.001:foot.append(p.x)
				if foot.size()==2 and absf(foot[0]-foot[1])>.01:
					var left:float=minf(foot[0],foot[1])
					var right:float=maxf(foot[0],foot[1])
					var skirt=[Vector2(left,-.43),Vector2(right,-.43),Vector2(right,0.),Vector2(left,0.)]
					courses(b,skirt,v,n,plane+.052,-.645,0.,.215,.61,"bfb29e",false)
			courses(b,points,v,n,plane+.052,-.215,.86,.215,.61,"bfb29e",false)
			courses(b,points,v,n,plane,.897,11.,.17,3.23,PAINT[id],true)
	if key==10596322:
		# Oak returns under the three panes of the projecting window.
		var run=[Vector3(-.935,4.28,5.05),Vector3(-.55,4.28,5.73),Vector3(.55,4.28,5.73),Vector3(.935,4.28,5.05)]
		for j in 3:
			var a=run[j]
			var end=run[j+1]
			var normal=(end-a).normalized().cross(Vector3.UP)
			for h in [-.024,1.866]:
				var shift=Vector3.UP*h+normal*.018
				shops.beam(b,a+shift,end+shift,Kit.ink("705340"),normal,.078,.097)
	if key==1706572:
		for x in [-5.24,5.26]:
			var rail=Vector3(x-signf(x)*.062,7.477,-.04)
			var ext=Vector3(.096,.103,5.994)
			b.box(rail-ext,rail+ext,Kit.DRESSED,Kit.ink("765749"))
		for x in [-5.24,5.26]:
			for z in [-6.04,5.96]:
				for j in 14:
					var w=.34 if j%2 else .23
					var half=Vector3(w,.289,.57-w)*.5
					var p=Vector3(x-signf(x)*(half.x-.075),3.2+j*.3,z-signf(z)*(half.z-.075))
					b.box(p-half,p+half,Kit.DRESSED,Kit.ink("dcc7a7"))
	if not b.v.is_empty():meshes.append([Kit._turn(b,at.basis),homes.slot,null,at.origin])

const PANES={10591666:10774,10385516:10761,10397766:10762}
func reveals(id,raw,homes,meshes):
	var at:Transform3D=frames[id]
	var v=at.affine_inverse()*raw[0].to_vector3_array()
	var fabric={}
	var b=Kit.Body.new()
	for i in range(0,v.size()-5,6):
		var box=AABB(v[i],Vector3.ZERO)
		for j in range(i+1,i+6):box=box.expand(v[j])
		if absf(box.position.y-1.)>.01 or absf(box.size.y-1.5)>.01:continue
		var c=box.get_center()
		var n=Vector3.BACK*signf(c.z) if box.size.x>box.size.z else Vector3.RIGHT*signf(c.x)
		var u=Vector3.UP.cross(n)
		var bottom=c-Vector3.UP*.75+n*.123
		var w=maxf(box.size.x,box.size.z)
		var room=Transform3D(Basis(u,Vector3.UP,n),bottom)
		Kit.add(fabric,"window_curtain",room.scaled_local(Vector3(w,1.5/1.45,1.)))
		# Project a sill clear of the existing jamb. Leave the sash untouched.
		var centre=bottom-Vector3.UP*.079+n*.113
		var half=u.abs()*(w*.5+.15)+Vector3.UP*.042+n.abs()*.106
		b.box(centre-half,centre+half,Kit.DRESSED,Kit.ink("d9cdb9"))
	if not b.v.is_empty():meshes.append([Kit._turn(b,at.basis),homes.slot,null,at.origin])
	if not fabric.is_empty():meshes.append(["homes",at,fabric,str(id)+"_cloth",null])

# Local eave ends of the outer slopes only. Inner valleys, including
# the recessed dormer of 10774, are not free edges.
const EDGES={
	10761:[[-5.069,2.95,-3.02,4.381,-1.,.72],[3.18,3.45,-6.19,3.51,1.,.99]],
	10762:[[-6.521,3.45,-5.754,5.746,-1.,1.],[6.479,3.45,-5.754,5.746,1.,1.]],
	10774:[[-6.05,4.15,-5.35,5.35,-1.,1.06],[6.05,4.15,-5.35,5.35,1.,1.06]],
	4270:[[-5.4,7.65,-6.22,6.14,-1.,1.03],[5.42,7.65,-6.22,6.14,1.,1.03]]
}
func eaves(id,homes,meshes):
	var parts={}
	var dice=RandomNumberGenerator.new()
	dice.seed=id
	for edge in EDGES[id]:
		var a=Vector3(edge[0],edge[1],edge[2])
		var b=Vector3(edge[0],edge[1],edge[3])
		var side=Vector3.RIGHT*edge[4]
		homes._eave(a,b,side,(Vector3.UP+side*edge[5]).normalized(),Kit.ink("748e99"),parts,dice,{},0.)
	meshes.append(["homes",frames[id],parts,str(id)+"_east_eaves",null])

func cut(points:Array, axis:int, edge:float, over:bool):
	var ret=[]
	if points.is_empty():return ret
	var prev:Vector2=points[-1]
	for cur in points:
		var inside=(cur[axis]>=edge)==over
		if inside!=((prev[axis]>=edge)==over):
			ret.append(prev.lerp(cur,(edge-prev[axis])/(cur[axis]-prev[axis])))
		if inside:ret.append(cur)
		prev=cur
	return ret

# Offset from the core and return under each board to cast a narrow shadow.
func courses(b,points,u:Vector3,n:Vector3,d:float,start,stop,h,w,colour,board):
	var bounds=Rect2(points[0],Vector2.ZERO)
	for p in points:bounds=bounds.expand(p)
	var tint=Kit.ink(colour)
	var gap=.001 if board else .004
	for i in range(maxi(0,floori((bounds.position.y-start)/h)),ceili((minf(bounds.end.y,stop)-start)/h)):
		var y=start+i*h
		var row=cut(cut(points,1,y+gap,true),1,y+h-gap,false)
		if row.size()<3:continue
		var off=(i%2)*.5*w
		for j in range(floori((bounds.position.x-off)/w),ceili((bounds.end.x-off)/w)):
			var x=off+w*j
			var poly=cut(cut(row,0,x+.004,true),0,x+w-.004,false)
			if poly.size()<3:continue
			var v=[]
			var shade=[]
			for p in poly:
				var a=(p.y-y)/h
				var depth=lerpf(.038,.014,a) if board else .046
				v.append(n*(d+depth)+p.x*u+Vector3.UP*p.y)
				shade.append(1.-.25*a if board else .98)
			var paint=tint.darkened(.022*(1.+sin(18.*i+31.*j)))
			if board:
				# Match the grain shader's single period to the exposed lap.
				var grain=[]
				for p in poly:grain.append(Vector2(p.x,(p.y-start)*.12/h))
				b.face(v,(n+Vector3.UP*(.024/h)).normalized(),grain,Kit.BOARD,paint,shade)
			else:
				b.face(v,n,poly,Kit.DRESSED,paint,shade)
			for k in v.size():
				if absf(poly[k].y-y-gap)>.0001 or absf(poly[k-1].y-y-gap)>.0001:continue
				var back=n*(.034 if board else .043)
				b.face([v[k],v[k-1],v[k-1]-back,v[k]-back],Vector3.DOWN,[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.DRESSED,paint.darkened(.19 if board else .0),[.67,.67,.55,.55])

func garden(raw,homes,meshes):
	var b=Kit.Body.new()
	var origin=Vector3(24106.56,9.62,13215.64)
	var v=raw[0].to_vector3_array()
	var col=raw[2].to_color_array()
	for i in range(0,v.size(),3):
		var p:Vector3=(v[i]+v[i+1]+v[i+2])/3.-origin
		if absf(p.x+5.)>12. or absf(p.z)>15.:continue
		if col[i].to_html(false) not in ["a79f8b","a19987"]:continue
		var tri=[v[i]-origin,v[i+1]-origin,v[i+2]-origin]
		var n:Vector3=(tri[2]-tri[0]).cross(tri[1]-tri[0]).normalized()
		if absf(n.y)>.02:continue
		var u=Vector3.UP.cross(n).normalized()
		var pts=[]
		for q in tri:pts.append(Vector2(u.dot(q),q.y))
		courses(b,pts,u,n,n.dot(tri[0]),-.52,1.21,.254,.64,"cec7c0",false)
	if b.v.is_empty():return
	meshes.append([Kit._turn(b,Basis.IDENTITY),homes.slot,null,origin])
	var blossoms={}
	var leaves=Kit.Leaves.new()
	var dice=RandomNumberGenerator.new()
	dice.seed=10774
	for j in 7:
		var z=.45+j*.654
		var p=Vector3(.45+.272*z,1.012-z*.019,z)
		for k in 24:
			var tip=p+Vector3(dice.randf_range(-.14,.15),dice.randf_range(-.05,.12),dice.randf_range(-.27,.27))
			leaves.cluster(tip,Vector3(-.9,.35,.24),dice.randf_range(.19,.31),dice.randf_range(.5,.89),dice)
		var pose=Transform3D(Basis(Vector3.UP,-1.30).scaled_local(Vector3(.71,dice.randf_range(.42,.64),.84)),p+Vector3(.03,.048,.0))
		Kit.add(blossoms,"window_flowers",pose)
	var frame=Transform3D(Basis.IDENTITY,origin)
	meshes.append(["homes",frame,leaves.data,"10774_leaf",null])
	meshes.append(["homes",frame,blossoms,"10774_blossoms",null])

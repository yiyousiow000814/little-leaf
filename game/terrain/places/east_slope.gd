extends RefCounted
## East slope. Work in metres in each house's own frame. Clip clapboards
## to the surveyed wall triangles so the reveals and all exits stay open.
const Kit=preload("res://town/homes/homes.gd")
const BASES={10387108:10761,10399219:10762,10595045:10774}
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
	if ROOFS.has(key):
		eaves(ROOFS[key],homes,meshes)
		shops.tiled_faces(geo,homes,meshes,frames[ROOFS[key]],[null,null,null,null,"577283"],true)
		return
	var below=BASES.has(key)
	if not below and not SIDES.has(key):return
	var id:int=BASES[key] if below else SIDES[key]
	var at:Transform3D=frames[id]
	var loc:PackedVector3Array=at.affine_inverse()*geo[0].to_vector3_array()
	var col:PackedColorArray=geo[2].to_color_array()
	var b=Kit.Body.new()
	for i in range(0,loc.size(),3):
		if col[i].to_html(false)!=("bcb7b2" if below else PAINT[id]):continue
		var tri=[loc[i],loc[i+1],loc[i+2]]
		var n:Vector3=(tri[1]-tri[0]).cross(tri[2]-tri[0]).normalized()
		if absf(n.y)>.02:continue
		if n.dot(tri[0])<0.:n=-n
		var v=Vector3.UP.cross(n).normalized()
		var plane=n.dot(tri[0])
		var points=[]
		for p in tri:points.append(Vector2(v.dot(p),p.y))
		if below:
			# Only the foundation skirt extends this far below the sill.
			# The step riser and the stone face above grade must stay clear.
			if minf(tri[0].y,minf(tri[1].y,tri[2].y))<-.25:
				courses(b,points,v,n,plane-.06,-.45,0.,.225,.656,"cbbd9c",false,true)
		elif id==4270:
			courses(b,points,v,n,plane,0.,13.4,.113,.325,"d08a74",false)
		else:
			courses(b,points,v,n,plane,-.45,.90,.225,.656,"cbbd9c",false,true)
			courses(b,points,v,n,plane,.897,11.,.17,3.23,PAINT[id],true)
	if key==1706572:
		for x in [-5.24,5.26]:
			for z in [-6.04,5.96]:
				for j in 14:
					var w=.34 if j%2 else .23
					var half=Vector3(w,.149,.57-w)*.5
					var p=Vector3(x-signf(x)*(half.x-.053),3.2+j*.3,z-signf(z)*(half.z-.053))
					b.box(p-half,p+half,Kit.DRESSED,Kit.ink("dcc7a7"))
	if not b.v.is_empty():meshes.append([Kit._turn(b,at.basis),homes.slot,null,at.origin])

# Local eave ends of the outer slopes only. Inner valleys, including
# the recessed dormer of 10774, are not free edges.
const EDGES={
	10761:[[-5.069,2.95,-3.02,4.381,-1.,.72],[3.18,3.45,-6.19,3.51,1.,.99]],
	10762:[[-6.521,3.45,-5.754,5.746,-1.,1.],[6.479,3.45,-5.754,5.746,1.,1.]],
	10774:[[-6.05,4.15,-5.35,5.35,-1.,1.06],[6.05,4.15,-5.35,5.35,1.,1.06]],
	4270:[[-5.4,7.65,-5.88,5.8,-1.,1.03],[5.42,7.65,-5.88,5.8,1.,1.03]]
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
func courses(b,points,u:Vector3,n:Vector3,d:float,start,stop,h,w,colour,board,stone:=false):
	var bounds=Rect2(points[0],Vector2.ZERO)
	for p in points:bounds=bounds.expand(p)
	var tint=Kit.ink(colour)
	var gap=.001 if board else (.006 if stone else .004)
	for i in range(maxi(0,floori((bounds.position.y-start)/h)),ceili((minf(bounds.end.y,stop)-start)/h)):
		var y=start+i*h
		var row=cut(cut(points,1,y+gap,true),1,y+h-gap+(.037 if stone else 0.),false)
		if row.size()<3:continue
		var off=(i%2)*.5*w
		for j in range(floori((bounds.position.x-off)/w)-1,ceili((bounds.end.x-off)/w)+1):
			var x=off+w*j
			# Each neighbour uses the same joint position, even across source triangles.
			var left=x+(.006 if stone else .004)+(.094*sin(13.*i+25.6*j) if stone else 0.)
			var right=x+w-(.006 if stone else .004)+(.094*sin(13.*i+25.6*(j+1)) if stone else 0.)
			var cap=y+h-gap
			var relief=.046
			if stone:
				relief=.098+.008*sin(23.*j+13.*i)
				if stop>0. and y+h>stop-.001:cap+=.036*sin(j*11.+2.)
			var poly=cut(cut(row,0,left,true),0,right,false)
			if stone:poly=cut(poly,1,cap,false)
			if poly.size()<3:continue
			var v=[]
			var shade=[]
			for p in poly:
				var a=(p.y-y)/h
				var depth=lerpf(.038,.014,a) if board else relief
				v.append(n*(d+depth)+p.x*u+Vector3.UP*p.y)
				shade.append(1.-.14*a if board else (.72+.28*smoothstep(-.17,.19,p.y) if stone else .98))
			var paint=tint.darkened((.058 if stone else .022)*(1.+sin(18.*i+31.*j)))
			b.face(v,n,poly,Kit.DRESSED,paint,shade)
			for k in v.size():
				if stone:
					var axis=Vector3.ZERO
					for edge in [[0,left,-u],[0,right,u],[1,cap,Vector3.UP],[1,y+gap,Vector3.DOWN]]:
						if absf(poly[k][edge[0]]-edge[1])<.0001 and absf(poly[k-1][edge[0]]-edge[1])<.0001:
							axis=edge[2]
							break
					if not axis.is_zero_approx():
						var inset=n*relief
						b.face([v[k],v[k-1],v[k-1]-inset,v[k]-inset],axis,[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.DRESSED,paint,[.92,.92,.59,.59])
					continue
				if absf(poly[k].y-y-gap)>.0001 or absf(poly[k-1].y-y-gap)>.0001:continue
				var back=n*(.034 if board else .043)
				b.face([v[k],v[k-1],v[k-1]-back,v[k]-back],Vector3.DOWN,[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.DRESSED,paint,[.67,.67,.55,.55])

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
		courses(b,pts,u,n,n.dot(tri[0]),-.52,1.21,.254,.64,"c6bbac",false)
	if b.v.is_empty():return
	meshes.append([Kit._turn(b,Basis.IDENTITY),homes.slot,null,origin])
	var blossoms={}
	var leaves=Kit.Leaves.new()
	var dice=RandomNumberGenerator.new()
	dice.seed=10774
	for j in 7:
		var z=.45+j*.654
		var p=Vector3(.45+.272*z,1.012-z*.019,z)
		for k in 17:
			var tip=p+Vector3(dice.randf_range(-.14,.15),dice.randf_range(-.05,.12),dice.randf_range(-.27,.27))
			leaves.cluster(tip,Vector3(-.9,.35,.24),dice.randf_range(.19,.31),dice.randf_range(.5,.89),dice)
		var pose=Transform3D(Basis(Vector3.UP,-1.30).scaled_local(Vector3(.61,.84,.78)),p+Vector3(.12,.12,.0))
		Kit.add(blossoms,"window_flowers",pose)
	var frame=Transform3D(Basis.IDENTITY,origin)
	meshes.append(["homes",frame,leaves.data,"10774_leaf",null])
	meshes.append(["homes",frame,blossoms,"10774_blossoms",null])

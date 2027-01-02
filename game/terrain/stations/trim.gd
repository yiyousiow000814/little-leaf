extends RefCounted
## Leaf is live. Coast and canopy still use their survey versions only on request.
const ORIGINS=[Vector3(9333,65.1,7115),Vector3(3988,76.8,7840),Vector3(6149.55,20.4,10849.54)]
const BOUNDS=[Rect2(9292,7044,94,175),Rect2(3934,7778,84,156),Rect2(6083,10757,101,160)]
static func enabled():
	return "--station-survey" in OS.get_cmdline_user_args()

static func area(box:AABB):
	var rect=Rect2(box.position.x,box.position.z,box.size.x,box.size.z)
	for i in BOUNDS.size():
		if rect.intersects(BOUNDS[i]) and (i==0 or enabled()):return i
	return -1

static func line(p:Vector3,k:int):
	match k:
		0:return p.x>9320. and p.x<9356. and p.z>=7057. and p.z<=(7169. if p.x>9347. else 7205.)
		1:return p.x>3984. and p.x<4009. and p.z>=7778. and p.z<=7934.
		_:
			var a=Vector2(p.x-6142.09,p.z-10788.1).rotated(deg_to_rad(6.92))
			return a.x>=-3. and a.x<=21. and a.y>=0. and a.y<129.

static func retired(p:Vector3,k:int,building:bool):
	match k:
		0:
			if p.x<9297. or p.x>9374. or p.z<7054. or p.z>7205.:return false
			if p.x<9311.:return p.z>7077. and p.z<7153. and (building or p.y>70.15)
			if p.x>9366.:return p.z>7093. and p.z<7126. and p.y>69.
			return true
		1:
			if p.z<7778. or p.z>7934. or p.x>4016.:return false
			if p.x>3948. and p.x<3961. and p.z>7804. and p.z<7874. and p.y>69.5:return true
			if p.x>=3979.:return true
			return (p.x>3957. and p.z>7796. and p.z<7880.) or (p.x>3951. and p.z>7803. and p.z<7875.)
		_:
			var a=Vector2(p.x-6142.09,p.z-10788.1).rotated(deg_to_rad(6.92))
			if a.y < -3. or a.y>127. or a.x>22.:return false
			if a.x> -11.:return true
			# The previous footpath rose through the paving in front of the
			# benches. The new western edge is at x=-37.7 m or farther here.
			if not building and a.x> -37.55 and a.y>47. and a.y<88.:return true
			return (a.x> -31. and a.y>25. and a.y<112.) or (p.x>6115. and p.x<6124. and p.z>10817. and p.z<10826.)

static func clear_old(batch:Array,k:int,kind:int):
	if k<0 or kind==3:return
	for ix in range(batch.size()-1,-1,-1):
		var item=batch[ix]
		if item.size()!=2 or not item[0] is Array or item[0].size()!=Mesh.ARRAY_MAX:continue
		var v:PackedVector3Array=item[0][Mesh.ARRAY_VERTEX]
		if k==0 and kind==1:
			preload("res://terrain/stations/leaf_walk.gd").lower_old(v)
			item[0][Mesh.ARRAY_VERTEX]=v
		if item[0][Mesh.ARRAY_INDEX]!=null:continue
		var keep=PackedInt32Array()
		for i in range(0,v.size()-2,3):
			var p=(v[i]+v[i+1]+v[i+2])/3.
			# Post 12316 was baked into two packets (456 body faces, 24 lens faces).
			if k==2 and absf(p.x-6115.44)<.36 and absf(p.z-10866.82)<.36 and p.y>12.34 and p.y<16.70:
				if kind==1:
					for j in range(i,i+3):v[j].y=11.8
				continue
			if not retired(p,k,kind==0):
				if kind!=1 or k==1:
					keep.append(i)
					keep.append(i+1)
					keep.append(i+2)
				continue
			if kind==1 and k!=1:
				for j in range(i,i+3):
					var pt=v[j]
					if k==0 and pt.x<9366. and pt.x>=9311.:pt.y=minf(62.84,pt.y)
					if k==2:
						# Keep the old terrace below the plaza until past the
						# inner face of the arched wall (local x = -8.88).
						var cross=Joint.local(pt,2).x
						pt.y=minf(pt.y,18.38 if cross> -6.7 else 11.85)
					v[j]=pt
		if kind==1 and k!=1:item[0][Mesh.ARRAY_VERTEX]=v
		elif keep.is_empty():batch.remove_at(ix)
		elif keep.size()<v.size():item[0][Mesh.ARRAY_INDEX]=keep

# Keep the outside network and the authored station on opposite sides of one plane.
static func along(p:Vector3,k:int):
	if k!=2:return p.z
	return (p.x-6142.09)*sin(deg_to_rad(6.92))+(p.z-10788.1)*cos(deg_to_rad(6.92))

const Joint=preload("res://terrain/stations/joint.gd")

static func rails(a,origin,k,inside=false):
	var v=a[Mesh.ARRAY_VERTEX]
	var n=a[Mesh.ARRAY_NORMAL]
	var c=a[Mesh.ARRAY_COLOR]
	var uv=a[Mesh.ARRAY_TEX_UV]
	var keep=PackedInt32Array()
	var ids=a[Mesh.ARRAY_INDEX]
	var cuts=PackedFloat32Array()
	for i in v.size():
		var p=origin+v[i]
		var t=along(p,k)
		cuts.append(t)
	for i in range(0,ids.size(),3):
		var center=origin+(v[ids[i]]+v[ids[i+1]]+v[ids[i+2]])/3.
		if not inside and k!=2 and not line(Vector3(center.x,center.y,7115. if k==0 else 7840.),k):
			keep.append_array(ids.slice(i,i+3))
			continue
		if k==2 and not inside:
			var across=Vector2(center.x-6142.09,center.z-10788.1).rotated(deg_to_rad(6.92)).x
			if across < -3. or across>21.:
				keep.append_array(ids.slice(i,i+3))
				continue
		var mid=along(center,k)
		var start=7057. if k==0 else (7778. if k==1 else 0.)
		var end=(7169. if center.x>9347. else 7205.) if k==0 else (7934. if k==1 else 129.)
		var top=mid>(start+end)*.5
		var bound=end if top else start
		var direction=1. if top!=inside else -1.
		var count=0
		for j in 3:
			if (cuts[ids[i+j]]-bound)*direction>=0.:count+=1
		if count==3:
			keep.append(ids[i])
			keep.append(ids[i+1])
			keep.append(ids[i+2])
		elif count:
			var polygon=[]
			for j in 3:
				var p=ids[i+(j+2)%3]
				var q=ids[i+j]
				var x=(cuts[p]-bound)*direction
				var y=(cuts[q]-bound)*direction
				if x*y<0.:
					var t=x/(x-y)
					polygon.append(v.size())
					v.append(v[p].lerp(v[q],t))
					n.append(n[p].lerp(n[q],t).normalized())
					c.append(c[p].lerp(c[q],t))
					if uv!=null:uv.append(uv[p].lerp(uv[q],t))
				if y>=0.:polygon.append(q)
			for j in range(2,polygon.size()):
				keep.append_array(PackedInt32Array([polygon[0],polygon[j-1],polygon[j]]))
	if not inside:
		# Clip first so both rails meet their measured end at the exact cut plane.
		for i in v.size():
			var p=origin+v[i]
			var bed=c[i].r>1.17*c[i].b
			v[i]+=Joint.adjust(p,k,not bed)
			var weight=Joint.blend(k,p)
			if bed:c[i]=c[i].lerp(Color(.159,.126,.096),.96*weight)
			else:
				var head=smoothstep(.45,.9,n[i].y)
				var metal=Color(.162,.117,.11).lerp(Color(.32,.295,.275),head)
				c[i]=c[i].lerp(metal,weight)
				# Alpha carries the approach blend. The shader stays opaque.
				c[i].a=1.-weight
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=c
	a[Mesh.ARRAY_TEX_UV]=uv
	a[Mesh.ARRAY_INDEX]=keep

static func approach(m,origin):
	var mesh=ArrayMesh.new()
	for i in m.mesh.get_surface_count():
		var a=m.mesh.surface_get_arrays(i)
		# No station shader uses tangent space. Clipping adds vertices.
		a[Mesh.ARRAY_TANGENT]=null
		rails(a,origin,2,true)
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		mesh.surface_set_material(i,m.mesh.surface_get_material(i))
	m.mesh=mesh

static func sleepers(field,origin,k,frames=null):
	var data=field.to_float32_array()
	var keep=PackedFloat32Array()
	for i in range(0,data.size(),16):
		var p=origin+Vector3(data[i+3],data[i+7],data[i+11])
		var tie=absf(data[i+2])+absf(data[i+10])>2.
		var pos=Joint.seat_tie(p,k) if tie else p
		if pos==null:continue
		if not line(p,k):
			if tie:
				var delta=Joint.adjust(pos,k,false)+pos-p
				data[i+3]+=delta.x
				data[i+7]+=delta.y
				data[i+11]+=delta.z
				var w=Joint.blend(k,p)
				if frames!=null and w>.35:
					var across=Vector3(data[i+2],0,data[i+10]).normalized()
					var at=Vector3(data[i+3],data[i+7]+.25,data[i+11])
					frames.append(Transform3D(Basis(across,Vector3.UP,across.cross(Vector3.UP)),at))
					continue
				data[i+12]=lerpf(data[i+12],.231,w)
				data[i+13]=lerpf(data[i+13],.141,w)
				data[i+14]=lerpf(data[i+14],.086,w)
			keep.append_array(data.slice(i,i+16))
	return keep.to_byte_array()

static func grade(world,origin:Vector2i,im:Image):
	var tile=Rect2i(origin,Vector2i(769,769))
	for k in 3:
		if k!=0 and not enabled():continue
		var patch=Rect2i(BOUNDS[k]).intersection(tile)
		if not patch.has_area():continue
		var rim=FileAccess.get_file_as_bytes("res://terrain/stations/coast/rim.bin").to_float32_array() if k==2 else PackedFloat32Array()
		for x in range(patch.position.x,patch.end.x):
			for z in range(patch.position.y,patch.end.y):
				var at=Vector2i(x,z)-origin
				var base=world.height_at(x,z)
				var y=im.get_pixelv(at).r+base
				var target=y
				if k==0:
					var run=smoothstep(7044.,7056.,z)*(1.-smoothstep(7205.,7219.,z))
					# The small plaza fans up from the doors to the street.
					# A constant street height across its width pierces the centre door.
					var road=70.9-.024*maxf(z-7095.,0.)-.01*maxf(z-7115.,0.)
					var lip=9371.1+.20*clampf(z-7095.,0.,30.)
					var east=lerpf(70.1,road,clampf((x-9366.)/(lip-9366.),0.,1.))-.18
					var west=lerpf(y,70.04,smoothstep(7050.,7056.,z)*(1.-smoothstep(7179.,7192.,z)))
					target=lerpf(west,62.84,smoothstep(9310.,9311.,x))
					var plaza=smoothstep(7083.,7095.,z)*(1.-smoothstep(7125.,7134.,z))
					target=lerpf(target,lerpf(y,east,plaza),smoothstep(9356.+9.*plaza,9367.,x))
					target=lerpf(target,y,smoothstep(lerpf(9367.,lip,plaza),lerpf(9374.,lip+1.6,plaza),x))
					target=lerpf(y,target,run*smoothstep(9297.,9309.,x))
					if x<=9310:
						var weight=smoothstep(9293.,9295.,x)*smoothstep(7075.,7078.,z)*(1.-smoothstep(7152.,7156.,z))
						target=lerpf(target,69.97,weight)
					target=preload("res://terrain/stations/freight.gd").ground(x,z,target)
				if k==1:
					var run=smoothstep(7778.,7785.,z)*(1.-smoothstep(7906.,7934.,z))
					target=lerpf(69.26,72.63,smoothstep(3959.,3967.,x))
					target=lerpf(target,74.78,smoothstep(3979.,3981.,x))
					target=lerpf(target,77.08,smoothstep(4008.,4010.,x))
					target=lerpf(y,target,run*smoothstep(3935.,3945.,x)*(1.-smoothstep(4010.,4018.,x)))
				if k==2:
					var a=Vector2(x-6142.09,z-10788.1).rotated(deg_to_rad(6.92))
					target=lerpf(11.92,12.72,smoothstep(-37.,-20.,a.x))
					target=lerpf(target,18.38,smoothstep(-8.,-6.,a.x))
					var run=smoothstep(-2.,8.,a.y)*(1.-smoothstep(121.,126.,a.y))
					target=lerpf(y,target,run*smoothstep(-53.,-42.,a.x)*(1.-smoothstep(21.,26.,a.x)))
					if a.y<10. and a.y> -27.:
						var weight=smoothstep(-27.,-11.,a.y)*(1.-smoothstep(5.,10.,a.y))
						weight*=smoothstep(-5.,-2.,a.x)*(1.-smoothstep(19.5,23.,a.x))
						target=lerpf(target,minf(target,18.48+.041*maxf(0.,-a.y-4.)),weight)
				if k==2 and x>=6080 and x<6155 and z>=10810 and z<10925:
					var offset=((z-10810)*75+x-6080)*2
					target=lerpf(rim[offset+1]-.10,target,smoothstep(1.2,5.,rim[offset]))
				im.set_pixelv(at,Color(target-base,0,0))

const CLOSED={"leaf":["13308","13310","1929","1925"],"canopy":["54","5401","5402","5403","16604","16602","16603"],"coast":["55","56","57","16607","16605","16606"]}

extends RefCounted
## Cut only in the survey build. The legacy navigation is still tied to the old decks.
const ORIGINS=[Vector3(9333,65.1,7115),Vector3(3988,76.8,7840),Vector3(6149.55,20.4,10849.54)]
const BOUNDS=[Rect2(9297,7054,77,151),Rect2(3934,7778,84,156),Rect2(6083,10781,101,136)]
static func enabled():
	return "--station-survey" in OS.get_cmdline_user_args()

static func area(box:AABB):
	var rect=Rect2(box.position.x,box.position.z,box.size.x,box.size.z)
	for i in BOUNDS.size():
		if rect.intersects(BOUNDS[i]):return i
	return -1

static func line(p:Vector3,k:int):
	match k:
		0:return p.x>9320. and p.x<9356. and p.z>=7054.69 and p.z<=7211.
		1:return p.x>3984. and p.x<4009. and p.z>=7778.31 and p.z<=7934.
		_:
			var a=Vector2(p.x-6142.09,p.z-10788.1).rotated(deg_to_rad(6.92))
			return a.x>=-3. and a.x<=21. and a.y>=-58. and a.y<122.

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
			return (a.x> -31. and a.y>25. and a.y<112.) or (p.x>6115. and p.x<6124. and p.z>10817. and p.z<10826.)

static func clear_old(batch:Array,k:int,kind:int):
	if k<0 or kind==3:return
	for ix in range(batch.size()-1,-1,-1):
		var item=batch[ix]
		if item.size()!=2 or not item[0] is Array or item[0].size()!=Mesh.ARRAY_MAX:continue
		var v:PackedVector3Array=item[0][Mesh.ARRAY_VERTEX]
		if item[0][Mesh.ARRAY_INDEX]!=null:continue
		var keep=PackedInt32Array()
		for i in range(0,v.size()-2,3):
			var p=(v[i]+v[i+1]+v[i+2])/3.
			if not retired(p,k,kind==0):
				if kind!=1 or k==1:
					keep.append(i)
					keep.append(i+1)
					keep.append(i+2)
				continue
			if kind==1 and k!=1:
				for j in range(i,i+3):
					var pt=v[j]
					if k==0 and pt.x<9366. and pt.x>=9311.:pt.y=minf(63.,pt.y)
					if k==2:pt.y=minf(pt.y,18.38 if pt.x>6140.+(pt.z-10850.)*.121 else 11.85)
					v[j]=pt
		if kind==1 and k!=1:item[0][Mesh.ARRAY_VERTEX]=v
		elif keep.is_empty():batch.remove_at(ix)
		elif keep.size()<v.size():item[0][Mesh.ARRAY_INDEX]=keep

static func rails(a,origin,k):
	var v=a[Mesh.ARRAY_VERTEX]
	var keep=PackedInt32Array()
	var ids=a[Mesh.ARRAY_INDEX]
	for i in range(0,ids.size(),3):
		if not line(origin+(v[ids[i]]+v[ids[i+1]]+v[ids[i+2]])/3.,k):
			keep.append(ids[i])
			keep.append(ids[i+1])
			keep.append(ids[i+2])
	a[Mesh.ARRAY_INDEX]=keep

static func sleepers(field,origin,k):
	var data=field.to_float32_array()
	var keep=PackedFloat32Array()
	for i in range(0,data.size(),16):
		if not line(origin+Vector3(data[i+3],data[i+7],data[i+11]),k):
			keep.append_array(data.slice(i,i+16))
	return keep.to_byte_array()

static func grade(world,origin:Vector2i,im:Image):
	var tile=Rect2i(origin,Vector2i(769,769))
	for k in 3:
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
					var run=smoothstep(7054.,7069.,z)*(1.-smoothstep(7180.,7205.,z))
					var east=70.1-.024*maxf(z-7117.,0.)
					target=lerpf(70.04,63.,smoothstep(9310.,9311.,x))
					target=lerpf(target,east,smoothstep(9365.,9367.,x))
					target=lerpf(target,y,smoothstep(9367.,9374.,x))
					target=lerpf(y,target,run*smoothstep(9297.,9309.,x))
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
				if k==2 and x>=6080 and x<6155 and z>=10810 and z<10925:
					var offset=((z-10810)*75+x-6080)*2
					target=lerpf(rim[offset+1]-.10,target,smoothstep(1.2,5.,rim[offset]))
				im.set_pixelv(at,Color(target-base,0,0))

const CLOSED={"leaf":["13308","13310","1929"],"canopy":["54","5401","5402","5403","16604","16602","16603"],"coast":["55","56","57","16607","16605","16606"]}

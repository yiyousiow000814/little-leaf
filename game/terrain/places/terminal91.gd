extends RefCounted
const ORIGIN=Vector3(9881.99,88.3,9859.27)
const RIGHT=Vector3(.9394,0.,-.3429)
const INWARD=Vector3(-.3429,0.,-.9394)
const FOOTPRINT=AABB(Vector3(9819,86,9795),Vector3(110,24,100))
const CLOCK=[0x453e38,0xbc9150,0xf5e2ac]

static func partition(data):
	var pts=data[0].to_vector3_array()
	var nor=data[1].to_vector3_array()
	var tint=data[2].to_color_array()
	var v=PackedVector3Array()
	var n=PackedVector3Array()
	var c=PackedColorArray()
	var keep=0
	for i in range(0,pts.size(),3):
		var col=tint[i].to_rgba32()>>8
		var mid=(pts[i]+pts[i+1]+pts[i+2])/3.-ORIGIN
		var u=RIGHT.dot(mid)
		var depth=INWARD.dot(mid)
		var clock=col in CLOCK and depth< -3.5
		var kind=0
		if col in [0x6f8a86,0x617975,0x7c948a] and mid.y>11.26:continue
		if col==0x5f7a72 and depth< -1.3 and absf(u)<2.81:continue
		if col==0x59636e:kind=2
		if col==0xb9674d:kind=4
		if col==0x51717d:kind=3
		for j in range(i,i+3):
			if kind!=0:
				var paint=tint[j]
				paint.a=kind/255.
				v.append(pts[j])
				n.append(nor[j])
				c.append(paint)
			else:
				pts[keep]=pts[j]+(INWARD*(-.32)+Vector3.UP*2.23 if clock else Vector3.ZERO)
				nor[keep]=nor[j]
				tint[keep]=Color('fff6d8') if clock and col==0xf5e2ac else tint[j]
				keep+=1
	pts.resize(keep)
	nor.resize(keep)
	tint.resize(keep)
	data[0]=pts.to_byte_array()
	data[1]=nor.to_byte_array()
	data[2]=tint.to_byte_array()
	return [v.to_byte_array(),n.to_byte_array(),c.to_byte_array()]

static func deck(data):
	# Same stones, platform heights, yellow band and joint locations.
	var colors=data[2].to_color_array()
	for i in colors.size():
		var color=colors[i]
		match color.to_rgba32()>>8:
			0xe6b857,0xab8239:color.a=7./255.
			0xd1bfa8,0xa99783:color.a=5./255.
			0x857d72:color.a=1./255.
			_:color.a=0.
		colors[i]=color
	data[2]=colors.to_byte_array()

# Seat each complete fixture on the design floor. Move the noticeboard
# and ticket machines into the two recessed wings to clear the arches.
static func fit_floor(pts,begin,end,dx=0.,dv=0.,lift=0.):
	var low=INF
	for i in range(begin,end):low=minf(low,pts[i].y)
	var delta=RIGHT*dx+INWARD*dv+Vector3.UP*(ORIGIN.y+lift-low)
	for i in range(begin,end):pts[i]+=delta

# Old Town only. The streets stream also contains markings for nearby roads.
# Remove the six disconnected bay meshes and their duplicated white stripes.
static func retire_bays(source,offset,data):
	if source=="town/oldcity/earth00.bin" and offset in [2533313,3772662]:
		var ranges=[[3210,24285],[26010,26271],[26307,26487]] if offset==2533313 else [[54,1782]]
		assert(data[0].size()==ranges[-1][1]*12)
		for i in 3:
			var stride=16 if i==2 else 12
			var kept=PackedByteArray()
			for pair in ranges:kept.append_array(data[i].slice(pair[0]*stride,pair[1]*stride))
			data[i]=kept
	elif source=="town/oldcity/streets00.bin" and offset==6386752:
		var points=data[0].to_vector3_array()
		var count=0
		for i in range(0,points.size(),3):
			var local=points[i]-ORIGIN
			var x=local.dot(RIGHT)
			var v=local.dot(INWARD)
			if x> -38. and x< -10. and v> -16. and v< -9.:continue
			if count!=i:
				for j in 3:
					var stride=16 if j==2 else 12
					for k in range(3*stride):data[j][count*stride+k]=data[j][i*stride+k]
			count+=3
		for i in 3:data[i].resize(count*(16 if i==2 else 12))

# Transform the entire body with its wheels. Use the four tyre centres
# to recover each original camber and pitch. Keep the surveyed bay centres.
static func park(pts,normals,first):
	var wheels=[]
	var pivot=Vector3.ZERO
	for i in 4:
		var wheel=Vector3.ZERO
		for k in 72:wheel+=pts[first+384+i*78+k]-ORIGIN
		wheels.append(wheel/72.)
		pivot+=wheel/288.
	var lateral=(wheels[0]-wheels[1]+wheels[2]-wheels[3]).normalized()
	var axis=(wheels[0]-wheels[2]+wheels[1]-wheels[3]).normalized()
	var target=(Vector3.UP+RIGHT*.035).normalized()
	var rot=Basis(Quaternion(lateral.cross(axis).normalized(),target))
	var low=INF
	for j in range(first,first+696):
		var rel=pivot+rot*(pts[j]-ORIGIN-pivot)
		low=minf(low,rel.y-1.67+.035*(rel.dot(RIGHT)+9.94))
		pts[j]=ORIGIN+rel
		normals[j]=rot*normals[j]
	for j in range(first,first+696):pts[j].y-=low

# Axial offset, radius and finish. Build one turned profile for all three
# cars. Eight alternating pairs of spoke faces sit behind the outer lip.
static func wheel_profile():
	var points=PackedVector3Array()
	var normals=PackedVector3Array()
	var colors=PackedColorArray()
	var profile=[[-.118,0.],[-.118,.356],[-.098,.409],[-.074,.426],[.074,.426],
		[.103,.414],[.122,.384],[.127,.303],[.132,.293],[.13,.26],[.11,.244],
		[.104,.235],[.108,.136],[.133,.114],[.153,.089],[.158,0.]]
	var paint=["35333b","302f37","393840","393840","414049","4b4950","3d3c43",
		"292931","e0d7c0","969899","4a515b","b4b8b6","878985","e7e1cf","b0aaa2"]
	for j in 48:
		var a=TAU*j/48.
		var b=TAU*(j+1)/48.
		var r0=Vector3(0.,cos(a),sin(a))
		var r1=Vector3(0.,cos(b),sin(b))
		for i in paint.size():
			var left=profile[i]
			var right=profile[i+1]
			var color=Color(paint[i])
			if i==11 and j%6<3:color=Color("424957")
			var p=Vector3.RIGHT*left[0]
			var q=Vector3.RIGHT*right[0]
			var ring=[p+r0*left[1],p+r1*left[1],q+r1*right[1],q+r0*right[1]]
			var axis=Vector3.RIGHT*(left[1]-right[1])
			var n0=(axis+r0*(right[0]-left[0])).normalized()
			var n1=(axis+r1*(right[0]-left[0])).normalized()
			for k in ([0,3,2] if i==0 else [0,2,1] if i==paint.size()-1 else [0,2,1,0,3,2]):
				points.append(ring[k])
				normals.append(n0 if k==0 or k==3 else n1)
				colors.append(color)
	return [points,normals,colors]

# Lamp surveys use the original vertex numbers. Only the leading seven
# lamp spans (5,922 vertices) may be removed before wheel refinement.
static func replace_wheels(data):
	var pts=data[0].to_vector3_array()
	var first=pts.size()-7167
	if first!=0 and first!=5922:
		push_error("Unexpected Old Town traffic page after lamp cuts")
		return
	var shape=wheel_profile()
	var mesh=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var up=(Vector3.UP+RIGHT*.035).normalized()
	var start=0
	for car in [first,first+696,first+1392]:
		for channel in 3:
			var stride=16 if channel==2 else 12
			mesh[channel].append_array(data[channel].slice(start*stride,(car+384)*stride))
		for i in 4:
			var center=Vector3.ZERO
			for k in 72:center+=pts[car+384+i*78+k]-ORIGIN
			center/=72.
			var radius=absf(center.dot(up)-(1.67-.035*9.94)*up.y)
			var axle=INWARD.cross(up).normalized()*(1. if i%2==0 else -1.)
			var basis=Basis(axle,up,axle.cross(up))
			var wheel=Transform3D(basis.scaled(Vector3.ONE*radius/.426),ORIGIN+center)
			mesh[0].append_array((wheel*shape[0]).to_byte_array())
			mesh[1].append_array((Transform3D(basis,Vector3.ZERO)*shape[1]).to_byte_array())
			mesh[2].append_array(shape[2].to_byte_array())
		start=car+696
	for i in 3:
		mesh[i].append_array(data[i].slice(start*(16 if i==2 else 12)))
		data[i]=mesh[i]

static func kiosks(data):
	var pts=data[0].to_vector3_array()
	if pts.size()!=13089:return
	# Split the cycle stands around the east wing door at u=25.10.
	for i in range(8262,10287,135):fit_floor(pts,i,i+135,2. if i in [9612,9747,9882] else 0.)
	fit_floor(pts,10287,10581,3.119,.29,.06)
	fit_floor(pts,10581,10875,3.12,.37,.06)
	var normals=data[1].to_vector3_array()
	for start in [5922,6618,7314]:park(pts,normals,start)
	# Face the route map into the lower walk at the retaining wall.
	fit_floor(pts,10875,11523)
	var old=ORIGIN-RIGHT*4.596-INWARD*5.91
	var dest=ORIGIN-RIGHT*16.98-INWARD*8.42
	for i in range(10875,11523):
		pts[i]=dest+(pts[i]-old)*Vector3(-1,1,-1)
		normals[i]*=Vector3(-1,1,-1)
	data[1]=normals.to_byte_array()
	data[0]=pts.to_byte_array()

static func seating(data):
	var pts=data[0].to_vector3_array()
	if pts.size()!=594:return
	fit_floor(pts,0,270,2.65,1.)
	fit_floor(pts,270,594)
	data[0]=pts.to_byte_array()

# A second clock face from the fixtures stream was lying flat across
# the entrance. The vertical station facade uses houses00.
static func entrance(data):
	if data[0].size()!=3552*12:return
	var pts=data[0].to_vector3_array()
	for i in range(2016,3552,384):fit_floor(pts,i,i+384,0.,.46)
	data[0]=pts.to_byte_array()
	for i in 3:
		var step=16 if i==2 else 12
		var row=data[i].slice(0,1260*step)
		row.append_array(data[i].slice(2016*step))
		data[i]=row

static func paving_mask():
	# The narrow bed has its own clipped tufts. Exclude the old metre
	# grid scatter from the forecourt and the three platforms including
	# the intervening track beds. Outer edges use the surveyed platform ends.
	var outline=[]
	for uv in [Vector2(-40.35,-23.1),Vector2(-10.,-20.6),Vector2(14.,-18.8),
			Vector2(30.,-16.9),Vector2(43.58,-16.9),Vector2(43.,-12.),Vector2(44.7,-2.6),Vector2(40.6,12.9),
			Vector2(71.,12.9),Vector2(71.,48.46),Vector2(-70.9,48.46),
			Vector2(-70.9,12.9),Vector2(-38.,12.9),Vector2(-38.,-2.5),Vector2(-40.35,-2.5)]:
		var p=ORIGIN+uv.x*RIGHT+uv.y*INWARD
		outline.append([p.x,p.z])
	return [0,0,outline]

static func square(data):
	var pts=data[0].to_vector3_array()
	var n=data[1].to_vector3_array()
	var colors=data[2].to_color_array()
	var count=0
	for i in range(0,pts.size(),3):
		var mid=(pts[i]+pts[i+1]+pts[i+2])/3.-ORIGIN
		var col=colors[i].to_rgba32()>>8
		if col==0xe2ae65 and mid.dot(INWARD)< -3. and mid.dot(RIGHT)<42.:continue
		var turn=col==0xe1c69c and mid.dot(RIGHT)>39. and mid.dot(RIGHT)<44. and mid.dot(INWARD)>-15.1 and mid.dot(INWARD)<-3.
		if col==0xd5bf9f or turn:continue
		for j in range(i,i+3):
			pts[count]=pts[j]
			n[count]=n[j]
			colors[count]=colors[j]
			count+=1
	pts.resize(count)
	n.resize(count)
	colors.resize(count)
	data[0]=pts.to_byte_array()
	data[1]=n.to_byte_array()
	data[2]=colors.to_byte_array()

# The checked tile finish is in the interior render stream, not the
# walker's exterior mesh stream. Mount the floor with the sliding pair.
static func hall_floor(parent):
	var body=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.rotation.y=atan2(-RIGHT.z,RIGHT.x)
	body.position=ORIGIN-Vector3.UP*.08
	# Finished ground floor volumes (u_min,v_min,u_max,v_max), including thresholds.
	for span in [Vector4(-6.4,-3.5,6.6,11.5),Vector4(-23.45,0.,-6.4,11.),
			Vector4(6.6,0.,23.6,11.),Vector4(-36.45,-3.5,-23.45,12.5),Vector4(23.6,-3.5,36.6,12.5)]:
		var slab=CollisionShape3D.new()
		slab.shape=BoxShape3D.new()
		slab.shape.size=Vector3(span.z-span.x,.16,span.w-span.y)
		slab.position=Vector3((span.x+span.z)*.5,0.,-(span.y+span.w)*.5)
		body.add_child(slab)
	parent.add_child(body)

static func avenue(parent,places):
	for i in 3:
		var tree=MeshInstance3D.new()
		tree.mesh=places.tree_model("station_round",[1,3,2][i],false)
		# grove_town fits the leaf cards, including their shader expansion.
		var radius=[2.33,2.14,2.36][i]
		tree.scale=Vector3(radius,6.41+.2*sin(float(i)*4.),radius)
		tree.rotation.y=1.5+i*2.44
		tree.position=ORIGIN+RIGHT*(14.+5.*i)-INWARD*10.96
		# Only the trunk blocks a walker. Wind-driven foliage is above head height.
		var trunk=StaticBody3D.new()
		trunk.position=tree.position
		trunk.collision_layer=8
		trunk.collision_mask=0
		var hit=CollisionShape3D.new()
		hit.shape=CylinderShape3D.new()
		hit.shape.radius=.19
		hit.shape.height=2.3
		hit.position.y=1.15
		trunk.add_child(hit)
		parent.add_child(trunk)
		tree.add_to_group("loose_leaves")
		parent.add_child(tree)

static func rear_sign(parent):
	var label=Label3D.new()
	var font=SystemFont.new()
	font.font_names=PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC","PingFang SC"])
	label.font=font
	label.text="旧 城 车 站"
	label.font_size=96
	label.outline_size=0
	label.pixel_size=.475/96.
	label.modulate=Color("395851")
	label.position=ORIGIN+RIGHT*.1+INWARD*11.864+Vector3.UP*4.107
	label.rotation.y=.35+PI
	label.double_sided=false
	parent.add_child(label)

	for side in [-1,1]:
		var board=Label3D.new()
		board.font=font
		board.text="旧 城 车 站"
		board.font_size=96
		board.outline_size=0
		board.pixel_size=.438/96.
		board.modulate=Color("38594e")
		board.position=ORIGIN-RIGHT*13.8+INWARD*(25.29+side*.095)+Vector3.UP*3.57
		board.rotation.y=.35+(PI if side>0 else 0.)
		board.double_sided=false
		parent.add_child(board)

static func signboard(parent):
	rear_sign(parent)
	var font=SystemFont.new()
	font.font_names=PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC","PingFang SC"])
	for k in 2:
		var label=Label3D.new()
		label.text="旧 城 车 站" if k==0 else "Old Town Station"
		label.font=font
		label.font_size=96
		label.outline_size=0
		label.pixel_size=(.609 if k==0 else .143)/96.
		label.modulate=Color("395851")
		label.double_sided=false
		label.rotation.y=.35
		label.position=ORIGIN+RIGHT*.1-INWARD*6.25+Vector3.UP*(4.266 if k==0 else 3.864)
		label.visibility_range_end=90. # quality: ok lettering smaller than a pixel beyond the plaza
		parent.add_child(label)

static func grade(world,origin,im):
	var limits=FileAccess.get_file_as_bytes("res://terrain/places/terminal91_ground.bin")
	for i in range(0,limits.size(),8):
		var x=limits.decode_u16(i)
		var z=limits.decode_u16(i+2)
		var at=Vector2i(x,z)-origin
		var cap=limits.decode_float(i+4)-world.height_at(x,z)
		var p=Vector3(x,ORIGIN.y,z)-ORIGIN
		var u=p.dot(RIGHT)
		var v=p.dot(INWARD)
		var level=u> -37.9 and u<37.9 and v< -3.49 and v>(-8.7 if u< -9.94 else -12.5)
		if level or im.get_pixelv(at).r>cap:im.set_pixelv(at,Color(cap,0,0))


# Continue the short lawn a half cell under the curved return of the
# eastern footpath. The triangles, not nearest-neighbour cells, own the edge.
static func east_lawn(origin,data):
	var scale=data.get_width()/768.
	var center=ORIGIN+RIGHT*43.5-INWARD*10.
	var start=Vector2i((Vector2(center.x,center.z)-Vector2(origin))*scale)
	var reach=ceili(9.*scale)
	for x in range(start.x-reach,start.x+reach):
		for z in range(start.y-reach,start.y+reach):
			var offset=Vector3(origin.x+(x+.5)/scale,0.,origin.y+(z+.5)/scale)-ORIGIN
			var u=offset.dot(RIGHT)
			var v=offset.dot(INWARD)
			if u>41.88 and u<46. and v> -15.38 and v< -4.:
				if data.get_pixel(x,z).r<.001:data.set_pixel(x,z,Color8(1,0,0,255))

# Preserve the original timber leaves and opening travel on the five
# secondary entrances. Only extend the cut edges to meet the rebate.
static func close_seams(gate,data):
	var p=Vector3(gate[1],gate[2],gate[3])
	var axis=Vector3(gate[4],0,gate[5]).normalized()
	var pts=data[0].to_vector3_array()
	for i in pts.size():
		var local=pts[i]-p
		var u=axis.dot(local)
		if absf(u)<.024:
			pts[i]+=axis*((-.0007 if int(gate[8])==3 else .0007)-u)
		elif absf(u)>gate[6]*.5-.024:
			pts[i]+=axis*signf(u)*.023
		if local.y<.034:pts[i].y=p.y+.002
		elif local.y>gate[7]-.029:pts[i].y=p.y+gate[7]-.001
	data[0]=pts.to_byte_array()

extends RefCounted
const ORIGIN=Vector3(9881.99,88.3,9859.27)
const RIGHT=Vector3(.9394,0.,-.3429)
const INWARD=Vector3(-.3429,0.,-.9394)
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
				tint[keep]=tint[j]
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

# The old ticket kiosks straddled the wall by 55 cm even before adding
# the stone courses. Move each case with its screen, coin slot and hood.
static func kiosks(data):
	var pts=data[0].to_vector3_array()
	if pts.size()!=13089:return
	for i in range(10287,10875):
		pts[i]+=-INWARD*1.05+Vector3.UP*(.36 if i<10581 else .42)
	data[0]=pts.to_byte_array()

# A second clock face from the fixtures stream was lying flat across
# the entrance. The vertical station facade uses houses00.
static func entrance(data):
	if data[0].size()!=3552*12:return
	for i in 3:
		var step=16 if i==2 else 12
		var row=data[i].slice(0,1260*step)
		row.append_array(data[i].slice(2016*step))
		data[i]=row

static func paving_mask():
	# The narrow bed has its own clipped tufts. Exclude the old metre
	# grid scatter from here and from the adjoining parking apron.
	var outline=[]
	for uv in [Vector2(-36.3,-22.8),Vector2(-10.,-20.6),Vector2(14.,-18.8),
			Vector2(30.,-16.9),Vector2(40.6,-16.9),Vector2(40.6,-2.5),Vector2(-36.3,-2.5)]:
		var p=ORIGIN+uv.x*RIGHT+uv.y*INWARD
		outline.append([p.x,p.z])
	return [0,0,outline]

static func square(data):
	var pts=data[0].to_vector3_array()
	var n=data[1].to_vector3_array()
	var colors=data[2].to_color_array()
	var v=PackedVector3Array()
	var normal=PackedVector3Array()
	var tint=PackedColorArray()
	var count=0
	for i in range(0,pts.size(),3):
		var mid=(pts[i]+pts[i+1]+pts[i+2])/3.-ORIGIN
		var col=colors[i].to_rgba32()>>8
		if col==0xe2ae65 and mid.dot(INWARD)< -3. and mid.dot(RIGHT)<42.:continue
		var turn=col==0xe1c69c and mid.dot(RIGHT)>39. and mid.dot(RIGHT)<44. and mid.dot(INWARD)>-15.1 and mid.dot(INWARD)<-3.
		var apron=col==0xd5bf9f or turn
		for j in range(i,i+3):
			if apron:
				var stone=colors[j]
				stone.a=9./255.
				tint.append(stone)
				v.append(pts[j])
				normal.append(n[j])
			else:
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
	return [v.to_byte_array(),normal.to_byte_array(),tint.to_byte_array()]

static func signboard(parent):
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
		if im.get_pixelv(at).r>cap:im.set_pixelv(at,Color(cap,0,0))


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

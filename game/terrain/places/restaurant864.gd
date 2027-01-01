extends RefCounted
## #740 B17. Only the 864 wall and glazing streams use the new openings.
## The roof, dormer, shop signs, street lights and entry joinery stay live.
var hinges: Array
var contents: Array
var floor_data: PackedByteArray
var walls: Array
var glass: Array

func _init():
	var file = FileAccess.open("res://terrain/places/restaurant864.bin", FileAccess.READ)
	var size = file.get_32()
	var data = StreamPeerBuffer.new()
	data.data_array = file.get_buffer(file.get_length()-4).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var info = JSON.parse_string(data.get_utf8_string(data.get_u32()))
	hinges = info[0]
	contents = info[1]
	floor_data = data.get_data(data.get_u32())[1]
	for page in [walls,glass]:
		for i in 3:page.append(data.get_data(data.get_u32())[1])

func fit(key:int, raw:Array, edges:Array, meshes:Array, moving:Dictionary, frame:Transform3D, source:Array):
	match key:
		12014934,12019589:
			# Replace the entire moving panel, including the sill and glass
			# slivers left on the wall by the generic 0.76 m clearance cut.
			var opening = key==12014934
			var channel = 1 if opening else 0
			var count = 2 if opening else 34
			var leaf = moving["leaf:452"][1][channel]
			for i in 3:
				var cut = count*(48 if i==2 else 36)
				leaf[i]=source[i].slice(0,cut)
				raw[i]=source[i].slice(cut)
	if key==12018088:
		var rock:PackedVector3Array=raw[0].to_vector3_array()
		for i in rock.size():
			if absf(rock[i].y-64.5)<.001:rock[i].y-=.25
			elif absf(rock[i].y-64.485)<.002:rock[i].y=64.114
		raw[0]=rock.to_byte_array()
	match key:
		12014934:
			for i in 3:raw[i]=glass[i]
			edges.clear()
		12024625:
			# Keep the separate dormer faces above the second storey.
			for i in 3:
				var stride=48 if i==2 else 36
				assert(raw[i].size()==1321*stride)
				raw[i]=walls[i]+raw[i].slice(1305*stride)
			edges.clear()
			meshes.append([hinges,-11089])
		12019589,12018088:
			var stone = key==12018088
			var pts:PackedVector3Array = frame.affine_inverse()*raw[0].to_vector3_array()
			var rear=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
			var main=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
			for i in range(0,pts.size(),3):
				var p=(pts[i]+pts[i+1]+pts[i+2])/3.
				# The original step projected 1.20 m across the sidewalk.
				if stone and i<36:continue
				var group=rear if not stone and p.z < -4.7 else main
				for j in 3:
					var stride=16 if j==2 else 12
					group[j].append_array(raw[j].slice(i*stride,(i+3)*stride))
			for i in 3:raw[i]=main[i]
			if stone:return
			assert(rear[0].size()==34*36)
			var at=frame*Vector3(1.85,0.,-5.04)
			var dir=-frame.basis.x
			moving["rear:864"]=[["864",at.x,at.y,at.z,dir.x,dir.z,.9,2.1,0],{0:rear}]

static func front(gate:Array,chunks:Array):
	var points=chunks[0].to_vector3_array()
	for i in points.size():points[i].y-=.17
	chunks[0]=points.to_byte_array()
	gate[2]=64.33
	gate[8]=preload("res://terrain/places/entries.gd").SWING_OUT

static func approach(raw:Array):
	# Lower the back edge only. Shared vertices on kerb and paving use
	# the same falloff. The carriageway and neighbouring frontage stay put.
	var v:PackedVector3Array=raw[0].to_vector3_array()
	for i in v.size():
		var a=v[i]-Vector3(8879.4,64.33,7044.914)
		if absf(a.x)>2.7 or absf(a.z)>2. or absf(a.y)>.5:continue
		var x=a.dot(Vector3(-.9955,0.,-.0945))
		var z=a.dot(Vector3(.0945,0.,-.9955))
		var weight=(1.-smoothstep(.72,1.85,absf(x)))*(1.-smoothstep(1.04,1.91,z))
		if z>-.01 and a.y>0.:v[i].y-=weight*a.y
	raw[0]=v.to_byte_array()

static func grade(world,origin:Vector2i,im:Image):
	# Keep the soil below the paving and the recessed threshold.
	var clip=Rect2i(8878,7043,4,4).intersection(Rect2i(origin,im.get_size()))
	for x in range(clip.position.x,clip.end.x):
		for z in range(clip.position.y,clip.end.y):
			var at=Vector2i(x,z)-origin
			var u=(x-3.)/6.
			var v=(z-3.)/6.
			var i=floori(u)
			var j=floori(v)
			var dem=world.dem
			var base=lerpf(lerpf(dem.get_pixel(i,j).r,dem.get_pixel(i+1,j).r,u-i),lerpf(dem.get_pixel(i,j+1).r,dem.get_pixel(i+1,j+1).r,u-i),v-j)
			im.set_pixelv(at,Color(minf(im.get_pixelv(at).r,64.21-base),0,0))

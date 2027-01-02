extends RefCounted
# Shared by the arch, pavement, rails, ballast and sleeper instances.
const TINT=Color("ffd08a")
const REACH=9.
const COUNT=8
const WIDTH=1088
var fixtures:PackedVector3Array
var page:ImageTexture
var cells:ImageTexture
var lights:ImageTexture
var pool:Array[OmniLight3D]=[]
var sectors:Dictionary={}
var previous:=Vector3.INF

func load_map(parent:Node3D):
	var src:=FileAccess.open("res://terrain/tunnels/lamps.bin",FileAccess.READ)
	var n:=src.get_32()
	var h:=src.get_32()
	fixtures=src.get_buffer(n*12).to_vector3_array()
	var first=1024*512*4
	var raw:=src.get_buffer(src.get_length()-src.get_position()).decompress(first+WIDTH*h*8,FileAccess.COMPRESSION_DEFLATE)
	page=ImageTexture.create_from_image(Image.create_from_data(1024,512,false,Image.FORMAT_RF,raw.slice(0,first)))
	cells=ImageTexture.create_from_image(Image.create_from_data(WIDTH,h,false,Image.FORMAT_RGBAH,raw.slice(first)))
	lights=ImageTexture.create_from_image(Image.create_from_data(n,1,false,Image.FORMAT_RGBF,fixtures.to_byte_array()))
	var survey=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/bore.json"))
	for at in fixtures:
		var loop:=at.y>180. and at.x>4040. and at.x<4240. and at.z>2770. and at.z<2920.
		var east:=at.x>14530. and at.x<14980. and at.z>6770. and at.z<6890.
		if east or loop:
			var road=survey[39 if east else 26]
			var retired:=false
			for p in road:
				if Vector2(at.x,at.z).distance_to(Vector2(p[0],p[1]))<11.:
					retired=true
					break
			if retired:continue
		if at.x>24986. and at.x<25048. and at.z>7202. and at.z<7225.:continue
		var key=Vector2i(floori(at.x/40.),floori(at.z/40.))
		if not sectors.has(key):sectors[key]=[]
		sectors[key].append(at)
	for i in COUNT:
		var lamp=OmniLight3D.new()
		lamp.visible=false
		lamp.shadow_enabled=false
		lamp.light_color=TINT
		lamp.omni_range=REACH
		lamp.omni_attenuation=.72
		lamp.light_specular=.12
		parent.add_child(lamp)
		pool.append(lamp)

var surfaces:Array[ShaderMaterial]=[]
var last_night:=-1.

func exposure(night:float):
	if is_equal_approx(last_night,night):return
	last_night=night
	for mat in surfaces:mat.set_shader_parameter("tunnel_night",night)

func bind(mat:ShaderMaterial):
	surfaces.append(mat)
	mat.set_shader_parameter("tunnel_night",maxf(0.,last_night))
	mat.set_shader_parameter("has_tunnels",true)
	mat.set_shader_parameter("tunnel_index",page)
	mat.set_shader_parameter("tunnel_cells",cells)
	mat.set_shader_parameter("tunnel_lights",lights)
	mat.set_shader_parameter("lamp_color",TINT)
	mat.set_shader_parameter("lamp_radius",REACH)

func focus(eye:Vector3):
	if eye.distance_squared_to(previous)<.16:return
	previous=eye
	var key:=Vector2i(floori(eye.x/40.),floori(eye.z/40.))
	var nearby:Array[Vector3]=[]
	for x in range(-1,2):
		for z in range(-1,2):
			for at in sectors.get(key+Vector2i(x,z),[]):
				if eye.distance_squared_to(at)<1024.:nearby.append(at)
	nearby.sort_custom(func(a,b):return a.distance_squared_to(eye)<b.distance_squared_to(eye))
	for i in pool.size():
		var lamp:=pool[i]
		lamp.visible=i<nearby.size()
		if lamp.visible:
			lamp.position=nearby[i]+Vector3.DOWN*.17
			lamp.light_energy=4.5*(1.-smoothstep(18.,32.,eye.distance_to(nearby[i])))

# A single shadow-only hood per nearby bore. Both windings block light.
var bores:Array=[]
var hoods:Dictionary={}

func shields(parent:Node3D,eye:Vector3):
	if bores.is_empty():
		var lines=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/bore.json"))
		for i in lines.size():
			if i in [26,39,49]:continue # Supplied shell owns this entire siding.
			var ridge=PackedVector3Array()
			var bounds:AABB
			for row in lines[i]:
				var p=Vector3(row[0],row[2],row[1])
				if i==23 and p.x>24986.:
					ridge.append(Vector3(24986.,10.372,7206.))
					break
				bounds=AABB(p,Vector3.ZERO) if ridge.is_empty() else bounds.expand(p)
				ridge.append(p)
			bores.append([bounds.grow(185.),ridge,lines[i][0][3],i<24 or i==49])
	for i in bores.size():
		var item=bores[i]
		if not item[0].has_point(eye):
			if hoods.has(i):
				hoods[i].queue_free()
				hoods.erase(i)
			continue
		if hoods.has(i):continue
		var points:PackedVector3Array=item[1]
		var faces:=PackedVector3Array()
		var prior:PackedVector3Array
		for j in points.size():
			var center=points[j]
			var tangent=points[mini(j+1,points.size()-1)]-points[maxi(j-1,0)]
			var side=Vector3.UP.cross(tangent).normalized()*(item[2]+.26)
			var high=center+Vector3.UP*(6.58 if item[3] else 5.68)
			var row=PackedVector3Array([center-side,high-side,high+side,center+side])
			if j:
				for k in 3:
					var a=prior[k]
					var b=prior[k+1]
					var c=row[k+1]
					var d=row[k]
					faces.append_array(PackedVector3Array([a,b,c,a,c,d,a,c,b,a,d,c]))
			prior=row
		var arrays=[]
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=faces
		var node=MeshInstance3D.new()
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		node.mesh=ArrayMesh.new()
		node.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		parent.add_child(node)
		hoods[i]=node

extends RefCounted
# Grouped instance buffers, two crown types per 240 m cell.
var data:PackedFloat32Array
var cells={}
var under=[]
var active={}
var shapes=[]
var previous=Vector2(-1000.,-1000.)
var material=ShaderMaterial.new()
var host
var quality
var mask:ImageTexture
var horizon:float
var crown_detail:float
var last_eye:=Vector3.INF

static func tri(buf,a,b,c,value):
	for point in [a,b,c]:
		buf.set_color(Color(value,clampf(point.y*.093,0.,1.),0.,1.))
		buf.add_vertex(point)

static func crown(buf,origin,r,h,n,tier,seed,pine):
	var prev=[]
	for layer in 3:
		var pts=[]
		for i in n:
			var angle=(float(i)+layer*.24)*TAU/n+seed
			var breadth=1.+.141*sin(7.8*i+seed)+.071*cos(3.7*i+layer)
			var rad=breadth*r*([1.,.67,.044][layer] if pine else [.57,1.,.53][layer])
			var y=h*([.09,.46,.965][layer] if pine else [.018,.45,.87][layer])
			pts.append(origin+Vector3(rad*cos(angle),y+.116*h*sin(angle*3.+seed),rad*sin(angle)))
		for j in n:
			var a=pts[j-1]
			var b=pts[j]
			if layer==0:
				tri(buf,origin-Vector3.UP*.126*h,a,b,tier*.66)
			else:
				var tint=tier*(.857+layer*.073+.06*sin(j*4+seed))
				tri(buf,prev[j-1],prev[j],a,tint)
				tri(buf,a,prev[j],b,tint)
				if layer==2:tri(buf,a,b,origin+Vector3.UP*h,tier*1.04)
		prev=pts

static func bough(buf,base,end,spread,tint,phase):
	var ray=end-base
	var side=ray.cross(Vector3.UP).normalized()
	var mid=base+ray*.52+Vector3.UP*spread*.43
	for sign_x in [-1.,1.]:
		var wing=mid+side*spread*sign_x-Vector3.UP*spread*.46
		tri(buf,base,wing,mid,tint*.8)
		tri(buf,mid,wing,end,tint)
		for j in 3:
			var knot=base.lerp(end,.15+j*.223)
			var edge=knot+side*spread*sign_x*(1.26-.16*j)+ray*.27+Vector3.UP*.19*sin(phase+j)
			tri(buf,knot,edge,knot+ray*.468,tint*(.91+.1*j))

static func tree(pine,rich):
	var buf=SurfaceTool.new()
	buf.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base=Vector3(0,-2.31,0)
	for i in 6:
		var a=Vector3.RIGHT.rotated(Vector3.UP,i*PI/3.)
		var b=Vector3.RIGHT.rotated(Vector3.UP,(i+1)*PI/3.)
		var upper=Vector3(.06,6.,.075)
		tri(buf,base+a*.273,base+b*.273,upper+a*.117,0.)
		tri(buf,upper+a*.117,upper+b*.117,base+b*.273,0.)
	if pine:
		for j in (5 if rich else 3):
			var t=j/(4. if rich else 2.)
			if rich:
				for i in 13:
					var a=i*2.4+2.1*j
					var pt=Vector3(0,3.16+7.88*t+.32*cos(a),0)
					var length=(3.38-t*1.86)*(.93+.137*sin(j*3.12+i*2.675))
					bough(buf,pt,pt+Vector3(cos(a),-.32+.17*sin(i),sin(a))*length,length*.265,.766+.19*t+.071*cos(i*3.87),a)
			crown(buf,Vector3(0,1.58+6.8*t,0),2.21-1.31*t,5.53-1.68*t,10 if rich else 6,.71+.24*t,j*3.41,true)
	else:
		crown(buf,Vector3(0,2.42,0),3.28,6.72,9 if rich else 6,.798,4.,false)
		for i in (10 if rich else 3):
			var a=i*2.399
			var y=i/(10. if rich else 3.)
			var off=Vector3(cos(a),0.,sin(a))*(2.45-1.27*y)+Vector3.UP*(2.71+4.18*y)
			crown(buf,off,1.94-.396*y,3.84-1.13*y,7 if rich else 5,.73+.21*y,a,false)
			if rich:
				for k in 19:
					var u=k*2.399+i*1.673
					var t=(k+.5)/19.
					var r=2.54*sqrt(1.-pow(t*2.-1.,2.))*(1.+.145*sin(k*9.+a))
					var center=off+Vector3.UP*1.9
					var ray=Vector3(cos(u)*r,4.9*(t-.5),sin(u)*r)
					bough(buf,center+ray*.51,center+ray,.46,.743+.178*y+.058*sin(k*5.1),u)
				var join=off+Vector3.UP*1.5
				for j in 3:
					var pt=Vector3(.197*cos(j*TAU/3.),1.65,.197*sin(j*TAU/3.))
					tri(buf,pt,pt.rotated(Vector3.UP,TAU/3.),join,0.)
	return buf.commit()

func ground_cover(spacing):
	var buf=SurfaceTool.new()
	buf.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 23:
		var d=Vector3.RIGHT.rotated(Vector3.UP,i*2.39)
		var side=d.cross(Vector3.UP)*(.041+.023*sin(i*17))
		var pt=d*(.28+.28*sin(i*4.17))
		var tip=pt+d*.21+Vector3.UP*(.46+.21*cos(i*7.6))
		buf.set_color(Color(.342,0,0))
		buf.add_vertex(pt-side-Vector3.UP*.104)
		buf.add_vertex(pt+side-Vector3.UP*.104)
		buf.set_color(Color(1,0,0))
		buf.add_vertex(tip)
		if i%5==0:
			buf.set_color(Color(1,1,0))
			for j in 4:
				var u=Vector3.RIGHT.rotated(Vector3.UP,j*PI*.5)*.138
				buf.add_vertex(tip)
				buf.add_vertex(tip+u+Vector3.UP*.051)
				buf.add_vertex(tip+u.rotated(Vector3.UP,1.36)+Vector3.UP*.044)
	var batch=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.use_custom_data=true
	batch.mesh=buf.commit()
	var radius:float=quality.reach("plants",54.)
	var side:=ceili(radius)+2
	var width:=2*side+1
	batch.instance_count=width*width
	for j in width:
		for i in width:
			batch.set_instance_transform(j*width+i,Transform3D.IDENTITY)
			batch.set_instance_custom_data(j*width+i,Color(i-side,j-side,0.,1.))
	var layer=ShaderMaterial.new()
	layer.shader=preload("res://terrain/understory.gdshader")
	for prop in ["ground","banks","zones","shape_map","coast","minerals","runoff"]:
		layer.set_shader_parameter(prop,host.mats[0].get_shader_parameter(prop))
	layer.set_shader_parameter("habitat",mask)
	layer.set_shader_parameter("grain",host.fields[5])
	layer.set_shader_parameter("spacing",spacing)
	layer.set_shader_parameter("radius",radius)
	var node=MultiMeshInstance3D.new()
	node.multimesh=batch
	node.material_override=layer
	node.custom_aabb=AABB(Vector3(-10,-130,-10),Vector3(28028,1180,17624))
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	host.add_child(node)
	quality.scatter(node)
	under.append(node)

func load_data(scene):
	host=scene
	quality=host.get_node("/root/Quality")
	var sun=DirectionalLight3D.new()
	sun.look_at_from_position(Vector3(-.806,.454,.405),Vector3.ZERO)
	sun.shadow_enabled=true
	sun.shadow_bias=.031
	sun.shadow_normal_bias=.61
	quality.sun(sun,268.)
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	host.add_child(sun)
	var f=FileAccess.open("res://terrain/groves.bin",FileAccess.READ)
	var cover=Image.create_from_data(4668,2934,false,Image.FORMAT_RGBA8,host.chunk(f))
	cover.generate_mipmaps()
	mask=ImageTexture.create_from_image(cover)
	for idx in [0,4]:
		host.mats[idx].set_shader_parameter("habitat",mask)
		host.mats[idx].set_shader_parameter("receive_canopy",true)
	var offsets=host.chunk(f).to_int32_array()
	data=host.chunk(f).to_float32_array()
	var a=0
	for j in range(0,offsets.size(),2):
		var b=a+offsets[j+1]*16
		cells[offsets[j]]=Vector2i(a,b)
		a=b
	assert(a==data.size())
	material.shader=preload("res://terrain/groves.gdshader")
	material.set_shader_parameter("grain",host.fields[5])
	for rich in [false,true]:
		for pine in [false,true]:shapes.append(tree(pine,rich))

	quality.changed.connect(_quality_changed)
	_quality_changed(["plants"])

func _quality_changed(keys:Array):
	if not ("plants" in keys or "scenery" in keys or "horizon" in keys):return
	horizon=quality.reach("horizon",1420.)
	crown_detail=quality.reach("scenery",298.)
	material.set_shader_parameter("canopy_fade",Vector2(quality.reach("horizon",735.),quality.reach("horizon",1180.)))
	if "plants" in keys:
		for node in under:
			node.visible=false
			node.queue_free()
		under.clear()
		for spacing in [.82,2.39]:ground_cover(spacing)
	if last_eye.is_finite():
		previous=Vector2.INF
		follow(last_eye)

func follow(eye):
	last_eye=eye
	var here=Vector2(eye.x,eye.z)
	if here.distance_to(previous)<32.:return
	previous=here
	var ix=floori(here.x/240.)
	var iy=floori(here.y/240.)
	var used={}
	var radius:=ceili(horizon/240.)
	for y in range(maxi(0,iy-radius),mini(74,iy+radius+1)):
		for x in range(maxi(0,ix-radius),mini(117,ix+radius+1)):
			var d=here.distance_to(Vector2(x+.5,y+.5)*240.)
			if d>horizon:continue
			for kind in 2:
				var key=(y*128+x)*2+kind
				if not cells.has(key):continue
				var detailed=d<crown_detail and eye.y<560.
				var model=shapes[kind+(2 if detailed else 0)]
				used[key]=true
				if active.has(key):
					if active[key].multimesh.mesh!=model:active[key].multimesh.mesh=model
					continue
				var span=cells[key]
				var node=MultiMeshInstance3D.new()
				var batch=MultiMesh.new()
				batch.transform_format=MultiMesh.TRANSFORM_3D
				batch.use_custom_data=true
				batch.mesh=model
				batch.instance_count=(span.y-span.x)>>4
				batch.buffer=data.slice(span.x,span.y)
				node.multimesh=batch
				node.material_override=material
				node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
				active[key]=node
				host.add_child(node)
	for key in active.keys():
		if not used.has(key):
			active[key].queue_free()
			active.erase(key)

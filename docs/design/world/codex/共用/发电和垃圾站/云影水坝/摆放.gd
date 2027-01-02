extends SceneTree
const W="换成你们的路径/dam/"
func _initialize():run.call_deferred()
func settle(stage):
	var d=stage.get_node("places")
	var t0=Time.get_ticks_msec()
	for q in 6000:
		d._process(0.)
		d.lock.lock()
		var done=d.work.is_empty() and d.busy==-2147483648 and d.results.is_empty()
		d.lock.unlock()
		if done and d.uploading.is_empty():break
		if Time.get_ticks_msec()-t0>60000:break
		OS.delay_msec(3)
	for f in 14:await process_frame
func snap(path):
	RenderingServer.render_loop_enabled=true
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(path,.94)
	RenderingServer.render_loop_enabled=false
func tex(p):
	var im=Image.load_from_file(p);im.generate_mipmaps();return ImageTexture.create_from_image(im)
func shader(name):
	var sh=Shader.new();sh.code=FileAccess.get_file_as_string(W+name+".gdshader").replace("//LIB",FileAccess.get_file_as_string(W+"lib.txt"));return sh
func load_mesh(k):
	var f=FileAccess.open(W+"out/%s.mesh"%k,FileAccess.READ);var n=f.get_32();var a=[];a.resize(Mesh.ARRAY_MAX)
	var O=Vector3(9092,60,4400);var v=f.get_buffer(n*12).to_vector3_array()
	for i in v.size():v[i]-=O
	a[0]=v;a[1]=f.get_buffer(n*12).to_vector3_array();a[Mesh.ARRAY_TEX_UV]=f.get_buffer(n*8).to_vector2_array();a[Mesh.ARRAY_COLOR]=f.get_buffer(n*16).to_color_array()
	var am=ArrayMesh.new();am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);return am
func ground(stage):
	var G=JSON.parse_string(FileAccess.get_file_as_string(W+"ground.json"));var dl=FileAccess.get_file_as_bytes(W+"out/lift.f32").to_float32_array()
	var id="11_5.bin";var src=FileAccess.open("res://terrain/atlas/"+id,FileAccess.READ)
	var im=Image.create_from_data(769,769,false,Image.FORMAT_RF,stage.chunk(src))
	if stage.foundations.has(id):
		var q:PackedByteArray=stage.foundations[id]
		for k in range(0,q.size(),8):
			var ix=q.decode_u32(k);im.set_pixel(ix%769,floori(ix/769.),Color(q.decode_float(k+4),0,0))
	else:stage.foundations[id]=PackedByteArray()
	var add=PackedByteArray();var c=0
	for r in int(G.h):
		for k in int(G.w):
			var d=dl[r*int(G.w)+k]
			if absf(d)<.004:continue
			var px=int(G.x0)+k-8451;var py=int(G.y0)+r-3843;var at=add.size();add.resize(at+8)
			add.encode_u32(at,py*769+px);add.encode_float(at+4,im.get_pixel(px,py).r+d);c+=1
	stage.foundations[id].append_array(add);print("动土格 ",c," 原来的抬高 ",im.get_pixel(9040-8451,4400-3843).r)
func water(stage):
	var inl=stage.levels97;var riv=stage.rivers
	for q in JSON.parse_string(FileAccess.get_file_as_string(W+"water.json")):
		var k=int(q[0]);var r=int(q[1]);var s=q[2];var n=q[3]
		if s<48 or s>204:continue
		if s<150 and n>-9 and r*6+3<4446 and n<60:
			inl.set_pixel(k,r,Color(0,0,0));riv.set_pixel(k,r,Color(66.6 if n<0 else 56.0,0,0))
		elif n<=-9 and s>58:
			inl.set_pixel(k,r,Color(1,1,1));riv.set_pixel(k,r,Color(66.6,0,0))
	stage.fields[1].update(riv);stage.mats[1].get_shader_parameter("inland").update(inl)
	# 补一块湖面到闸前，再补一段河面
	var P=JSON.parse_string(FileAccess.get_file_as_string(W+"patch.json"))
	for key in P:
		var v=PackedVector3Array();var u=PackedVector2Array()
		for t in P[key]:v.append(Vector3(t[0]-9092.,t[1],t[2]-4400.));u.append(Vector2(0,2))
		var a=[];a.resize(Mesh.ARRAY_MAX);a[0]=v;a[Mesh.ARRAY_TEX_UV]=u;var am=ArrayMesh.new();am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		var mi=MeshInstance3D.new();mi.mesh=am;mi.material_override=stage.mats[1];mi.position=Vector3(9092,0,4400);stage.add_child(mi)
func hide_old(stage):
	var old=JSON.parse_string(FileAccess.get_file_as_string(W+"old.json"));var n=0
	for m in stage.find_children("*","MultiMeshInstance3D",true,false):
		if not m.multimesh:continue
		for q in m.multimesh.instance_count:
			var p=m.global_transform*m.multimesh.get_instance_transform(q).origin
			if absf(p.x-9090)>120 or absf(p.z-4410)>60:continue
			for o in old:
				if absf(p.x-o[0])<1.2 and absf(p.z-o[1])<1.2:
					m.multimesh.set_instance_transform(q,Transform3D(Basis().scaled(Vector3.ONE*.0001),p-Vector3(0,60,0)));n+=1;break
	for nm in ["Plot_94_45","Plot_95_45","Plot_94_46","Plot_95_46","Plot_93_45"]:
		var z=stage.get_node_or_null("meadows/"+nm)
		if z:z.hide()
	print("拿掉旧物件 ",n)
	if OS.has_environment("WHO"):
		for m in stage.find_children("*","MeshInstance3D",true,false):
			if m.mesh==null or str(m.name).begins_with("dam_"):continue
			var b=m.global_transform*m.get_aabb()
			if b.size.x<400 and b.intersects(AABB(Vector3(8998,50,4382),Vector3(180,30,60))):print("在这里 ",m.get_path()," ",b)
var MATS={}
func put(stage):
	for k in ["stone","rock","steps","dress","pave","iron","lampframe","path","gate","copper","slate","pipe","wood","glow","glass","fall","pool"]:
		var mt=ShaderMaterial.new();var sh={"stone":"stone","rock":"stone","steps":"stone","dress":"stone","pave":"stone","path":"stone","glow":"glow","glass":"glass","fall":"fall","pool":"pool"}.get(k,"metal");mt.shader=shader(sh)
		if sh=="stone":
			var t={"rock":"dress","steps":"dress","path":"dress"}.get(k,k);mt.set_shader_parameter("col",tex(W+"out/%s_col.png"%t));mt.set_shader_parameter("nor",tex(W+"out/%s_nor.png"%t));mt.set_shader_parameter("size",{"stone":6.,"pave":4.}.get(k,2.))
			mt.set_shader_parameter("tint",{"stone":Vector3(.95,.965,1.0),"dress":Vector3(.95,.955,.97),"steps":Vector3(.92,.94,.96)}.get(k,Vector3.ONE))
			if k=="rock":mt.set_shader_parameter("tint",Vector3(.74,.76,.76))
			if k in ["dress","steps"]:mt.set_shader_parameter("bump",.45)
			if k=="path":mt.set_shader_parameter("tint",Vector3(1.02,.92,.76))
			if k=="pave":mt.set_shader_parameter("tint",Vector3(.98,.96,.93))
		if sh=="metal":
			var c={"iron":["3d4a4c","4d5a58",.25,0],"lampframe":["3d4a4c","4d5a58",.2,0],"gate":["2f6a72","3c7a7c",.32,0],"copper":["5f9c8c","86b8a4",.22,1],"slate":["515a68","636b77",.15,0],"pipe":["7d8c8c","93a09a",.35,0],"wood":["7d573c","92694a",.05,0]}[k]
			mt.set_shader_parameter("paint",Color(c[0]));mt.set_shader_parameter("paint2",Color(c[1]));mt.set_shader_parameter("shine",c[2]);mt.set_shader_parameter("kind",float(c[3]))
		if sh in ["fall","pool"]:mt.set_shader_parameter("t",3.7)
		MATS[k]=mt
		var mi=MeshInstance3D.new();mi.mesh=load_mesh(k);mi.material_override=mt;mi.name="dam_"+k;stage.add_child(mi);mi.position=Vector3(9092,60,4400)
		if sh in ["fall","pool","glow"]:mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
func run():
	var a=OS.get_cmdline_user_args();RenderingServer.render_loop_enabled=false
	var rows=JSON.parse_string(FileAccess.get_file_as_string(a[0]));DirAccess.make_dir_recursive_absolute(a[1])
	var only=a[2].split(",") if a.size()>2 else []
	var stage=load("res://terrain/world.tscn").instantiate();root.add_child(stage);stage.set_process(false)
	print("场景好了 ",Time.get_ticks_msec())
	ground(stage);water(stage);put(stage)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA);root.msaa_3d=Viewport.MSAA_4X
	var cam=stage.cam;cam.near=.09;cam.far=13000
	for r in rows:
		if only.size()>0 and not (r[0] in only):continue
		var p=Vector3(r[1][0],r[1][1],r[1][2]);var t=Vector3(r[2][0],r[2][1],r[2][2])
		cam.fov=r[4]
		for k in 2:cam.look_at_from_position(p,t);stage.update_lod(true)
		stage.atmosphere(float(r[3]))
		if r.size()>5 and stage.sky:stage.sky.set("hour",r[3])
		await settle(stage);hide_old(stage);cam.near=.09
		await snap(a[1]+"/%s.jpg"%r[0]);print(r[0]," 拍好 ",Time.get_ticks_msec())
	quit()

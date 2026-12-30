extends SceneTree
const W="换成你们的路径/solar/"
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
	var O=Vector3.ZERO;var v=f.get_buffer(n*12).to_vector3_array()
	for i in v.size():v[i]-=O
	a[0]=v;a[1]=f.get_buffer(n*12).to_vector3_array();a[Mesh.ARRAY_TEX_UV]=f.get_buffer(n*8).to_vector2_array();a[Mesh.ARRAY_COLOR]=f.get_buffer(n*16).to_color_array()
	var am=ArrayMesh.new();am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);return am
func ground(stage):
	var G=JSON.parse_string(FileAccess.get_file_as_string(W+"ground.json"));var dl=FileAccess.get_file_as_bytes(W+"out/lift.f32").to_float32_array()
	for pz in range(int((G.y0-3)/768.),int((G.y0+G.h-3)/768.)+1):
		for pn in range(int((G.x0-3)/768.),int((G.x0+G.w-3)/768.)+1):
			var id="%d_%d.bin"%[pn,pz];if not FileAccess.file_exists("res://terrain/atlas/"+id):print("没有页 ",id);continue
			var src=FileAccess.open("res://terrain/atlas/"+id,FileAccess.READ);var im=Image.create_from_data(769,769,false,Image.FORMAT_RF,stage.chunk(src))
			if stage.foundations.has(id):
				var q:PackedByteArray=stage.foundations[id]
				for k in range(0,q.size(),8):
					var ix=q.decode_u32(k);im.set_pixel(ix%769,floori(ix/769.),Color(q.decode_float(k+4),0,0))
			else:stage.foundations[id]=PackedByteArray()
			var add=PackedByteArray()
			for r in int(G.h):
				for k in int(G.w):
					var d=dl[r*int(G.w)+k]
					if absf(d)<.004:continue
					var px=int(G.x0)+k-(pn*768+3);var py=int(G.y0)+r-(pz*768+3)
					if px<0 or py<0 or px>768 or py>768:continue
					var at=add.size();add.resize(at+8);add.encode_u32(at,py*769+px);add.encode_float(at+4,im.get_pixel(px,py).r+d)
			stage.foundations[id].append_array(add);print("动土页 ",id," ",add.size()/8)
func hide_old(stage):
	var n=0
	for m in stage.find_children("*","MultiMeshInstance3D",true,false):
		if not m.multimesh or str(m.name).begins_with("sol_"):continue
		if str(m.get_path()).contains("/meadows/") or str(m.get_path()).contains("/crossings/"):
			for q in m.multimesh.instance_count:
				var p=m.global_transform*m.multimesh.get_instance_transform(q).origin
				for r in OLD:
					if (str(m.get_path()).contains("/crossings/") and absf(p.x-r[0])<.6 and absf(p.z-r[1])<.6) or (str(m.get_path()).contains("/meadows/") and p.x>12641 and p.x<13019 and p.z>6729 and p.z<7031):
						m.multimesh.set_instance_transform(q,Transform3D(Basis().scaled(Vector3.ONE*.0001),p-Vector3(0,90,0)));n+=1;break
	for i in range(131,136):
		for j in range(69,75):
			var z=stage.get_node_or_null("meadows/Plot_%d_%d"%[i,j]);if z:z.hide()
	print("拿掉旧物件 ",n)
var OLD=JSON.parse_string(FileAccess.get_file_as_string(W+"old.json"))
func water(_s):pass
func put(stage):
	var J=JSON.parse_string(FileAccess.get_file_as_string(W+"inst.json"));var X=Vector3(J.u[0],0,J.u[1]);var B=Basis(X,Vector3.UP,X.cross(Vector3.UP))
	for k in ["frame","panel","steel","foot","drive","glow","earth","cap"]:
		var mt=ShaderMaterial.new();var sh={"panel":"panel","foot":"stone","earth":"stone","cap":"stone","glow":"glow"}.get(k,"metal");mt.shader=shader(sh)
		if sh=="stone":
			var t={"earth":"stone"}.get(k,"dress");mt.set_shader_parameter("col",tex("换成你们的路径/dam/out/%s_col.png"%t));mt.set_shader_parameter("nor",tex("换成你们的路径/dam/out/%s_nor.png"%t));mt.set_shader_parameter("size",{"earth":6.}.get(k,2.))
			mt.set_shader_parameter("tint",{"earth":Vector3(1.10,.93,.70),"cap":Vector3(1.08,.93,.72),"foot":Vector3(.95,.93,.90)}[k]);mt.set_shader_parameter("bump",.5)
		if sh=="metal":
			var c={"frame":["b9c2cb","c9d0d6",.5],"steel":["8d989f","a3acb1",.35],"drive":["d9a441","cf9636",.2]}[k]
			mt.set_shader_parameter("paint",Color(c[0]));mt.set_shader_parameter("paint2",Color(c[1]));mt.set_shader_parameter("shine",c[2]);mt.set_shader_parameter("kind",0.)
		var me=load_mesh(k)
		if k in ["earth","cap"]:
			var mi=MeshInstance3D.new();mi.mesh=me;mi.material_override=mt;mi.name="sol_"+k;stage.add_child(mi);mi.position=Vector3(12830,70,6880)
			mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED;continue
		var mm=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D;mm.mesh=me;mm.instance_count=J.p.size()
		var i=0
		for p in J.p:mm.set_instance_transform(i,Transform3D(B,Vector3(p[0]-12830.,p[1]-70.,p[2]-6880.)));i+=1
		var mi=MultiMeshInstance3D.new();mi.multimesh=mm;mi.material_override=mt;mi.name="sol_"+k;mi.position=Vector3(12830,70,6880);stage.add_child(mi);mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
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

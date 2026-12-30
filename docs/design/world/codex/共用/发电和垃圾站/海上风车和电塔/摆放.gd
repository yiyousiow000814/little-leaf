extends SceneTree
const W="换成你们的路径/wind/"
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
func ground(_s):pass
func water(_s):pass
var T=JSON.parse_string(FileAccess.get_file_as_string(W+"turbines.json"))
func hide_old(stage):
	var n=0
	for m in stage.find_children("*","MultiMeshInstance3D",true,false):
		if not m.multimesh or str(m.name).begins_with("w_"):continue
		if not str(m.get_path()).contains("/crossings/"):continue
		for q in m.multimesh.instance_count:
			var p=m.global_transform*m.multimesh.get_instance_transform(q).origin
			for r in T+[[9009.,4454.]]:
				if absf(p.x-r[0])<4. and absf(p.z-r[1])<4.:
					m.multimesh.set_instance_transform(q,Transform3D(Basis().scaled(Vector3.ONE*.0001),p-Vector3(0,900,0)));n+=1;break
	for m in stage.find_children("*","MeshInstance3D",true,false):
		if str(m.name).begins_with("w_") or not str(m.get_path()).contains("/crossings/"):continue
		var p=m.global_transform*m.get_aabb().get_center()
		for r in T:
			if Vector2(p.x-r[0],p.z-r[1]).length()<30. and p.y>-20.:m.hide();n+=1;break
	print("拿掉旧物件 ",n)
var MT={}
func mat(k):
	if MT.has(k):return MT[k]
	var mt=ShaderMaterial.new();var sh={"foot":"stone","glow":"glow"}.get(k,"metal");mt.shader=shader(sh)
	if sh=="stone":
		mt.set_shader_parameter("col",tex("换成你们的路径/dam/out/dress_col.png"));mt.set_shader_parameter("nor",tex("换成你们的路径/dam/out/dress_nor.png"));mt.set_shader_parameter("size",2.);mt.set_shader_parameter("bump",.5);mt.set_shader_parameter("tint",Vector3(.93,.95,.97))
	if sh=="metal":
		var c={"white":["eef1ee","e2e8e8",.38],"seam":["8f9aa3","9aa5ad",.3],"band":["e2684f","d95f4a",.3],"yellow":["e9b23c","dfa634",.25],"steel":["8d989f","a3acb1",.3],"galv":["93a3a3","a7b4b1",.28],"insul":["6fa39b","8dbdb0",.7]}[k]
		mt.set_shader_parameter("paint",Color(c[0]));mt.set_shader_parameter("paint2",Color(c[1]));mt.set_shader_parameter("shine",c[2]);mt.set_shader_parameter("kind",2. if k=="white" else 0.)
	MT[k]=mt;return mt
func model(stage,dir,xf):
	for f in DirAccess.get_files_at(W+"out/"+dir):
		var k=f.trim_suffix(".mesh");var me=load_mesh(dir+"/"+k)
		for x in xf:
			var mi=MeshInstance3D.new();mi.mesh=me;mi.material_override=mat(k);mi.name="w_"+k;stage.add_child(mi);mi.global_transform=x;mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
func put(stage):
	var a=[];var b=[];var i=0
	for t in T:
		var B=Basis(Vector3.UP,.55);var o=Vector3(t[0],0,t[1]);a.append(Transform3D(B,o))
		b.append(Transform3D(B*Basis(Vector3(0,0,1),i*1.73),o+B*Vector3(0,80.,4.9)));i+=1
	model(stage,"塔",a);model(stage,"转子",b)
	model(stage,"电塔",[Transform3D(Basis(Vector3.UP,1.3),Vector3(9009,58.9,4454))])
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

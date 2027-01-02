# 一夹 glb 在 Godot 里一次载入：只印不合格的，每个拍一张（近、中、远三份并排）
# xvfb-run godot --rendering-driver opengl3 --path 空工程 -s 载入看一次.gd -- glb夹 出图夹 [画法.gdshader]
# 查：载入错误、缺近中远、没有材质、贴图没读出来、玻璃不透明、中远档跟近档大小差超过 3%（天线细杆除外，自己看一眼）
extends SceneTree
const KIND={"paint":0,"wood":1,"cloth":2,"metal":3,"rubber":4,"glass":5,"light":6}
var bad=0
func no(a):bad+=1;print("不合格 ",a)
func _initialize():run()
func run():
	await process_frame
	var A=OS.get_cmdline_user_args();var sh:Shader=null
	if A.size()>2:sh=Shader.new();sh.code=FileAccess.get_file_as_string(A[2])
	var want=[]
	for f in DirAccess.get_files_at(A[0]):
		if f.ends_with(".glb"):want.append(f.get_basename())
	get_root().size=Vector2i(1500,560)
	var w=Node3D.new();get_root().add_child(w)
	var e=Environment.new();e.background_mode=Environment.BG_COLOR;e.background_color=Color(.62,.78,.92);e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;e.ambient_light_color=Color(.75,.83,.95);e.ambient_light_energy=.4;e.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	var we=WorldEnvironment.new();we.environment=e;w.add_child(we)
	var sun=DirectionalLight3D.new();sun.rotation_degrees=Vector3(-42,35,0);sun.light_energy=.75;sun.shadow_enabled=true;sun.directional_shadow_max_distance=400;w.add_child(sun)
	var sea=MeshInstance3D.new();var pm=PlaneMesh.new();pm.size=Vector2(3000,3000);sea.mesh=pm;var sm=StandardMaterial3D.new();sm.albedo_color=Color(.16,.40,.55);sm.roughness=.35;sea.material_override=sm;w.add_child(sea)
	var cam=Camera3D.new();cam.far=3000;w.add_child(cam);cam.current=true;cam.fov=30
	for n in want:
		var hs=[];var L=Vector3.ZERO
		for lod in ["近","中","远"]:
			var d=GLTFDocument.new();var st=GLTFState.new()
			if d.append_from_file(A[0].path_join(n+".glb"),st)!=OK:no(n+" 载入错误");break
			var h=d.generate_scene(st);w.add_child(h);hs.append(h)
			for q in ["近","中","远"]:
				var x=h.find_child(q,true,false)
				if not x:no(n+" 缺 "+q)
				else:x.visible=q==lod
			var box=AABB();var first=true;var r=h.find_child(lod,true,false)
			for m in r.find_children("*","MeshInstance3D",true,false):
				var bb=m.global_transform*m.get_aabb();box=bb if first else box.merge(bb);first=false
				for i in m.mesh.get_surface_count():
					var old=m.mesh.surface_get_material(i) as BaseMaterial3D
					if not old:no(n+" "+lod+" 没有材质");continue
					var k=KIND.get(str(old.resource_name),0)
					if k==5:
						if old.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:no(n+" 玻璃不透明")
						old.vertex_color_use_as_albedo=true;old.roughness=.1;continue
					if old.albedo_texture and old.albedo_texture.get_width()<2:no(n+" "+lod+" 贴图是空的")
					if not sh:continue
					var s=ShaderMaterial.new();s.shader=sh;s.set_shader_parameter("kind",k);s.set_shader_parameter("glow",.8 if k==6 else 0.)
					if old.albedo_texture:
						var im=old.albedo_texture.get_image();im.generate_mipmaps();s.set_shader_parameter("skin",ImageTexture.create_from_image(im))
					m.set_surface_override_material(i,s)
			if lod=="近":L=box.size
			for a in 3:
				if absf(box.size[a]-L[a])>maxf(.03*L[a],.05):no("%s %s 档大小 %s，近档 %s"%[n,lod,box.size.snappedf(.01),L.snappedf(.01)]);break
		if hs.size()<3:continue
		var R=Vector3(.62,0,-.785).normalized();var gap=L[0]*.98
		for i in 3:hs[i].position=R*gap*(i-1)
		var D=Vector3(.785,.42,.62).normalized();cam.global_position=D*L[0]*2.25+Vector3(0,L[1]*.25,0);cam.look_at(Vector3(0,L[1]*.25,0))
		for i in 4:await process_frame
		await RenderingServer.frame_post_draw
		get_root().get_texture().get_image().save_jpg(A[1].path_join(n+".jpg"),.9)
		for h in hs:h.queue_free()
		await process_frame
	print("看完 ",want.size()," 个，不合格 ",bad);quit()

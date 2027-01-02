extends SceneTree
# 五个着色器，关着的时候跟 765 原来的逐点比。用法：godot --path game --script 关着一样吗.gd -- <放原来五个着色器的文件夹>
const F:=["town/shell","terrain/places/street_stone","terrain/places/distant","terrain/hand/lime","terrain/hand/snowgate"]
func _initialize():run.call_deferred()
func run():
	root.size=Vector2i(480,480)
	var w:=Node3D.new();root.add_child(w)
	var e:=WorldEnvironment.new();e.environment=Environment.new();e.environment.background_mode=Environment.BG_COLOR;e.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;e.environment.ambient_light_color=Color(.1,.12,.2);w.add_child(e)
	var cam:=Camera3D.new();w.add_child(cam);cam.look_at_from_position(Vector3(1.2,1.5,2.2),Vector3(0,.3,0));cam.current=true
	for k in 2:
		var l:Light3D=OmniLight3D.new() if k==0 else SpotLight3D.new()
		l.light_energy=3.;l.light_size=.18
		if k==0:l.omni_range=6.9;l.omni_attenuation=1.25;l.position=Vector3(-.9,.02,0)   # 贴着地面斜照，离球一米左右
		else:l.spot_range=6.;l.position=Vector3(1.,1.,-.6);w.add_child(l);l.look_at(Vector3.ZERO)
		if k==0:w.add_child(l)
	var meshes:=[]
	for m in [SphereMesh.new(),PlaneMesh.new()]:
		if m is PlaneMesh:m.size=Vector2(4,4);m.subdivide_width=8;m.subdivide_depth=8
		else:m.radius=.5;m.height=1.
		var st:=SurfaceTool.new();st.create_from(m,0);var a:Array=st.commit_to_arrays();var n:int=a[Mesh.ARRAY_VERTEX].size()
		var c:=PackedColorArray();c.resize(n);c.fill(Color(.7,.62,.5));a[Mesh.ARRAY_COLOR]=c
		var u:=PackedVector2Array();u.resize(n);u.fill(Vector2(0,.6));a[Mesh.ARRAY_TEX_UV2]=u
		var am:=ArrayMesh.new();am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		var i:=MeshInstance3D.new();i.mesh=am;i.position.y=.35 if m is SphereMesh else 0.;w.add_child(i);meshes.append(i)
	var bad:=0
	for f in F:
		var new:Shader=load("res://"+f+".gdshader");var was:=Shader.new();was.code=FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0].path_join(f.get_file()+".txt"))
		var shots:=[]
		for s in ["原来","现在关着","现在开着","开了再关"]:
			var mat:=ShaderMaterial.new();mat.shader=was if s=="原来" else new
			if f.ends_with("shell"):mat.set_shader_parameter("tint",Color.WHITE)
			if s=="现在开着":new.code="#define DD_LIT\n"+new.code
			if s=="开了再关":new.code=new.code.trim_prefix("#define DD_LIT\n")
			for i in meshes:i.material_override=mat
			for j in 5:await process_frame
			await RenderingServer.frame_post_draw
			shots.append(root.get_texture().get_image())
		var out:=[]
		for s in [1,2,3]:
			var d:=0.;var c:=0
			for y in 480:for x in 480:
				var p:Color=shots[0].get_pixel(x,y);var q:Color=shots[s].get_pixel(x,y);var z:=maxf(absf(p.r-q.r),maxf(absf(p.g-q.g),absf(p.b-q.b)))*255.
				d=maxf(d,z);if z>0.:c+=1
			out.append([roundi(d),c])
		if out[0][0]>0 or out[2][0]>0:bad+=1
		print(f,"  关着：最大差 ",out[0][0],"（",out[0][1]," 点）  写了 light() 但 dd_look=0：最大差 ",out[1][0],"（",out[1][1]," 点）  开了再关：最大差 ",out[2][0],"  画面中间 ",shots[0].get_pixel(240,260))
	print("不一样的着色器 ",bad)
	quit()

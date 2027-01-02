extends SceneTree
# godot --path . --script test.gd -- walk | shots <json>
var S:Node3D
func _initialize():run()
func run():
	var a=OS.get_cmdline_user_args();S=load("res://leaf_clock/clock_square.tscn").instantiate();root.add_child(S);await process_frame
	if a[0]=="walk":await walk()
	else:await shots(a[1])
	quit()
func walk():
	var n=S.find_children("*","MeshInstance3D",true,false);var bad=0
	for m in n:
		for i in m.mesh.get_surface_count():
			if m.get_active_material(i)==null or not (m.get_active_material(i) is ShaderMaterial):bad+=1
	print("网格 ",n.size(),"  没有材质的 ",bad)
	var c=CharacterBody3D.new();var s=CollisionShape3D.new();var q=CapsuleShape3D.new();q.radius=.28;q.height=1.7;s.shape=q;s.position.y=.85;c.add_child(s);root.add_child(c);c.floor_snap_length=.35
	c.position=Vector3(0,.4,-12);S.open_door(0.);print("门关着，往里走停在 z=",snappedf((await go(c,[Vector2(0,-3)],3.)).z,.01))
	S.open_door(1.);await physics_frame;c.position=Vector3(0,.4,-12)
	var r=[["一楼",[Vector2(0,-3.4)]]]
	for f in ["二楼","三楼","钟室"]:r.append([f,[Vector2(-2.62,-2.2),Vector2(-2.62,2.35),Vector2(-3.74,2.35),Vector2(-3.74,-2.2)]])
	r.append(["钟室北边拱洞",[Vector2(0,-3.3),Vector2(0,-9)]])
	for g in r:
		var p=await go(c,g[1],12. if g[0]!="钟室北边拱洞" else 4.);print(g[0]," 到了 ",p.snappedf(.01))
	c.position=Vector3(-7.,.6,-16.5);print("绕广场一圈 ",(await go(c,[Vector2(-5,-16),Vector2(4,-15.8),Vector2(8.2,-15.8),Vector2(8.,-4),Vector2(8.,8),Vector2(4.8,12),Vector2(-4,11.),Vector2(-7.5,8),Vector2(-8,-3),Vector2(-6.8,-9)],60.)).snappedf(.01))
func go(c,w,lim):
	var t=0.
	for p in w:
		while t<lim:
			await physics_frame;t+=1./60.;var d=Vector2(p.x-c.position.x,p.y-c.position.z)
			if d.length()<.12:break
			d=d.normalized()*2.6;c.velocity=Vector3(d.x,c.velocity.y-9.8/60. if not c.is_on_floor() else -.1,d.y);c.move_and_slide()
	if t>=lim:print("   走不到，停在 ",c.position.snappedf(.01))
	return c.position
func shots(f):
	var J=JSON.parse_string(FileAccess.get_file_as_string(f));S.set_process(false)
	var e=Environment.new();e.background_mode=Environment.BG_COLOR;var we=WorldEnvironment.new();we.environment=e;root.add_child(we)
	var L=DirectionalLight3D.new();root.add_child(L);L.shadow_enabled=true;L.directional_shadow_max_distance=90.;L.shadow_normal_bias=1.6;L.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	var C=Camera3D.new();root.add_child(C);C.current=true
	for s in J:
		root.size=Vector2i(s.w,s.h);e.background_color=Color(s.get("bg","#dfe9ef"));var n=s.get("night",0.)
		RenderingServer.global_shader_parameter_set("mai_cycle",Vector4(1,n,0,0));L.light_energy=1. if n<.5 else 0.;var sd=s.get("sun",[-.5,-1.,.62]);L.look_at_from_position(Vector3.ZERO,Vector3(sd[0],sd[1],sd[2]))
		S.set_time(s.get("hour",10.));S.open_door(s.get("door",0.));S.get_node("Square").visible=s.get("square",true);S.get_node("Tower/vane").rotation.y=-.7
		for k in s.get("hide",[]):S.get_node(k).visible=false
		var p=Vector3(s.eye[0],s.eye[1],s.eye[2]);var q=Vector3(s.at[0],s.at[1],s.at[2])
		if s.has("size"):C.projection=Camera3D.PROJECTION_ORTHOGONAL;C.size=s.size;C.near=s.get("near",.05);C.far=s.get("far",120.)
		else:C.projection=Camera3D.PROJECTION_PERSPECTIVE;C.fov=s.fov;C.near=.05;C.far=400.
		C.look_at_from_position(p,q,Vector3(0,0,-1) if absf((q-p).normalized().y)>.99 else Vector3.UP)
		for i in 4:await process_frame
		await RenderingServer.frame_post_draw;root.get_texture().get_image().save_jpg(s.out,.95) if s.out.ends_with("jpg") else root.get_texture().get_image().save_png(s.out)
		for k in s.get("hide",[]):S.get_node(k).visible=true
	print("拍好 ",J.size())

extends Node3D
# 参数：glb 图 眼x,y,z 看x,y,z 角度 day|dusk [打开]
func v(s):
	var a=s.split(","); return Vector3(float(a[0]),float(a[1]),float(a[2]))
func _ready():
	var A=OS.get_cmdline_user_args()
	var d=GLTFDocument.new(); var st=GLTFState.new()
	print("读 ",d.append_from_file(A[0],st))
	var n=d.generate_scene(st); add_child(n)
	var mv=0; var tri=0; var sur=0
	for m in n.find_children("*","MeshInstance3D",true,false):
		if str(m.name).begins_with("动_"): mv+=1
		sur+=m.mesh.get_surface_count()
		for i in m.mesh.get_surface_count():
			var a=m.mesh.surface_get_arrays(i); tri+=a[Mesh.ARRAY_INDEX].size()/3
		if A.size()>6 and str(m.name).begins_with("动_窗帘"): m.rotation.x=0.25
	var day=A[5]=="day"
	var Q=preload("res://装车厢.gd")
	Q.装(n,A[0].get_file().begins_with("2") or A[0].contains("/b"),Color(.86,.91,.97) if day else Color(.66,.56,.76),Color(.86,.79,.70) if day else Color(.42,.28,.38))
	RenderingServer.global_shader_parameter_set("train_lamp",0.25 if day else 1.0)
	var e=Environment.new(); e.background_mode=Environment.BG_COLOR; e.background_color=Color("8ec4e6") if day else Color("8a6fae")
	e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color=Color("e8f0f4") if day else Color("d8b4b8"); e.ambient_light_energy=0.0
	var w=WorldEnvironment.new(); w.environment=e; add_child(w)
	var s=DirectionalLight3D.new(); s.light_color=Color("fff0d8") if day else Color("ffb080"); s.light_energy=0.9; s.shadow_enabled=true; add_child(s); s.look_at_from_position(Vector3(-4,7,8),Vector3.ZERO)
	var c=Camera3D.new(); c.fov=float(A[4]); c.near=0.03; add_child(c); c.look_at_from_position(v(A[2]),v(A[3])); c.current=true
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	print("动的 ",mv," 三角形 ",tri," 面 ",sur," 每帧画几次 ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	get_viewport().get_texture().get_image().save_png(A[1]); get_tree().quit()

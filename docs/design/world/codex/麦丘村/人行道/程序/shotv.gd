extends Node3D
## 街上的机位：地图坐标。CAMS="名字,…"，/tmp/pv/cam.json {名字:{e:[x,y,离路高],t:[...],f}}
func _ready():
	var C=JSON.parse_string(FileAccess.get_file_as_string("/tmp/pv/cam.json"));var o=C["原点"]
	var W0=Node3D.new();W0.position=Vector3(-o[0],0,-o[1]);add_child(W0)
	var H=load("res://maiqiu_houses/house_11090/house_11090.tscn").instantiate();H.position=H.world_position;H.rotation.y=deg_to_rad(H.world_rotation_y);W0.add_child(H)
	W0.add_child(load("res://maiqiu_houses/yard/yard_11090.tscn").instantiate())
	var h2=load("res://house_11082/house_11082.tscn").instantiate();h2.position=Vector3(7287.26,64.20,8528.13);h2.rotation.y=deg_to_rad(231.34);W0.add_child(h2)
	var P=load("res://maiqiu_houses/street/pavement.tscn").instantiate();W0.add_child(P)
	var X=load("res://ctx_street.glb").instantiate();X.position=Vector3(C["底"][0],C["底"][1],C["底"][2]);W0.add_child(X)
	for m in X.find_children("*","MeshInstance3D",true,false):m.material_override=H._made["pavement"]
	if OS.get_environment("FLAT")!="":
		for m in P.find_children("近*","MeshInstance3D",true,false):m.hide()
		for m in P.find_children("远*","MeshInstance3D",true,false):m.visibility_range_begin=0.
	var Z=load("res://zhima/zhima.tscn").instantiate();W0.add_child(Z);Z.position=Vector3(C["芝麻"][0],C["芝麻"][1],C["芝麻"][2]);Z.rotation.y=C["芝麻"][3];Z.set_exposure(1.,false);Z.face()
	var night=OS.get_environment("NIGHT")!=""
	for h in [H,h2]:
		h.set_light(1.,false)
		if night:Z.hide()
		if night:h.set_light(1.,false,Vector3(.115,.19,.40),Vector3(.15,.22,.43));h.set_lamps(1.)
	var W:=WorldEnvironment.new();var e:=Environment.new();e.background_mode=Environment.BG_COLOR;e.background_color=Color("#8ec6ee") if not night else Color("#1a2b5c");e.tonemap_mode=Environment.TONE_MAPPER_LINEAR;e.adjustment_enabled=true;W.environment=e;add_child(W)
	var sk=ProceduralSkyMaterial.new();sk.sky_top_color=Color("#4f9be0") if not night else Color("#0e1f55");sk.sky_horizon_color=Color("#cfe8f7") if not night else Color("#46629f");sk.ground_horizon_color=sk.sky_horizon_color;sk.ground_bottom_color=Color("#a9c98a") if not night else Color("#1a2b5c");sk.sun_angle_max=0.;sk.sky_curve=.25
	e.background_mode=Environment.BG_SKY;e.sky=Sky.new();e.sky.sky_material=sk
	e.glow_enabled=true;e.glow_intensity=.45;e.glow_hdr_threshold=.93
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;sun.directional_shadow_max_distance=60.;sun.shadow_blur=.6;sun.shadow_normal_bias=1.6;add_child(sun)
	var az:=deg_to_rad(228.);var el:=deg_to_rad(36.);var s:=Vector3(sin(az)*cos(el),sin(el),-cos(az)*cos(el));sun.look_at_from_position(s*20.,Vector3.ZERO)
	var c:=Camera3D.new();add_child(c);c.current=true;c.near=.05;c.far=600.
	for n in OS.get_environment("CAMS").split(","):
		var q=C[n];c.fov=q.f
		c.look_at_from_position(Vector3(q.e[0]-o[0],q.e[2],q.e[1]-o[1]),Vector3(q.t[0]-o[0],q.t[2],q.t[1]-o[1]))
		for i in 4:await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("/tmp/pv/v_"+n+("_n" if night else "")+".jpg",.92);print("拍 ",n," 三角形 ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	get_tree().quit()

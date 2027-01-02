extends Node3D
const HEX=["ede0c4","c4b591","e06a3c","9dbd6c","7ea65a","2f6b52","b98f63","5a4636","c9d6e0","8a8f98","f3ead6","3a3a40"]
# 三排：朝阳的地面；受光的墙；背光的墙
func _ready():
	var modes=["game14","ours"]
	for mode in modes:
		for c in get_children():c.queue_free()
		await get_tree().process_frame
		var e=Environment.new();e.background_mode=Environment.BG_COLOR;e.background_color=Color.BLACK;e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
		var sh
		var l=DirectionalLight3D.new();l.shadow_enabled=true
		if mode=="game14":
			e.tonemap_mode=Environment.TONE_MAPPER_ACES;e.tonemap_exposure=.80;e.ambient_light_color=Color("8aa2f2");e.ambient_light_energy=.74;l.light_color=Color("fff0d2");l.light_energy=2.85;sh=load("res://c.gdshader")
		else:
			e.tonemap_mode=Environment.TONE_MAPPER_LINEAR;e.tonemap_exposure=1.;e.ambient_light_color=Color("a69fb1");e.ambient_light_energy=1.;l.light_color=Color("fffeb2");l.light_energy=0.150;sh=load("res://t.gdshader")
		var w=WorldEnvironment.new();w.environment=e;add_child(w);add_child(l)
		var sun=Vector3(-.49,.83,.264).normalized();l.look_at_from_position(Vector3.ZERO,-sun,Vector3.UP)
		var cam=Camera3D.new();add_child(cam);cam.projection=Camera3D.PROJECTION_ORTHOGONAL;cam.size=6.;cam.position=Vector3(6,0,20);cam.current=true
		var ns=[Vector3(0,1,0),Vector3(-.49,0,.264).normalized(),Vector3(.49,0,-.264).normalized()]
		for r in 3:
			for i in HEX.size():
				var st=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
				for p in [Vector2(0,0),Vector2(0,1),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(1,0)]:
					st.set_normal(ns[r]);st.add_vertex(Vector3(i+p.x,3-2*r-2+p.y*2,0))
				var mi=MeshInstance3D.new();mi.mesh=st.commit();var m=ShaderMaterial.new();m.shader=sh;var c=Color(HEX[i]);m.set_shader_parameter("c",c);mi.material_override=m;add_child(mi)
		for k in 6:await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://%s.png"%mode)
	get_tree().quit()

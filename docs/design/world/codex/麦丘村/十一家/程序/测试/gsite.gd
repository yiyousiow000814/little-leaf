extends Node3D
## 总平面底图：房子、整平的院子、人行道一起从正上方拍，方向照房子（下面是街）
func _ready():
	var h=OS.get_environment("HID");var Q=JSON.parse_string(FileAccess.get_file_as_string("/tmp/w/site%s.json"%h))
	var H=load("res://maiqiu_houses/house_%s/house_%s.tscn"%[h,h]).instantiate();add_child(H);H.set_light(1.,false);H.get_node("far").visible=false
	var W:=Node3D.new();add_child(W);W.transform=Transform3D(Basis(Vector3.UP,deg_to_rad(H.world_rotation_y)),H.world_position).affine_inverse()
	var n:=Node3D.new();n.set_script(load("res://mqyard/整平场景.gd"));n.模型=load("res://mqyard/院子_%s.glb"%h);n.重复件="/tmp/gt/mqyard/重复件_%s.bin"%h;n.形状=load("res://mqyard/重复件形状.glb");n.明暗=load("res://maiqiu_houses/materials/yard.gdshader");n.叶子=load("res://maiqiu_houses/materials/leaf.gdshader");W.add_child(n)
	W.add_child(load("res://maiqiu_houses/street/pavement.tscn").instantiate())
	for m in find_children("*","GeometryInstance3D",true,false):
		if m.visibility_range_begin>0.:m.visible=false
		m.visibility_range_end=0;m.visibility_range_begin=0
		if m is MeshInstance3D and m.mesh:
			for i in m.mesh.get_surface_count():
				var q=m.get_surface_override_material(i)
				if q is ShaderMaterial:q.set_shader_parameter("exposure",1.);q.set_shader_parameter("aces",false)
		if m.material_override is ShaderMaterial:m.material_override.set_shader_parameter("exposure",1.);m.material_override.set_shader_parameter("aces",false)
	var vp:=SubViewport.new();vp.own_world_3d=false;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;vp.msaa_3d=Viewport.MSAA_4X;vp.transparent_bg=true;add_child(vp)
	var c:=Camera3D.new();c.projection=Camera3D.PROJECTION_ORTHOGONAL;vp.add_child(c);c.current=true
	var e:=Environment.new();e.background_mode=Environment.BG_CLEAR_COLOR;e.tonemap_mode=Environment.TONE_MAPPER_LINEAR;c.environment=e
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;add_child(sun);sun.directional_shadow_max_distance=80.;sun.shadow_blur=.6;sun.look_at_from_position(Vector3(-9,15,12),Vector3.ZERO)
	vp.size=Vector2i(int(Q.w*Q.ppm),int(Q.h*Q.ppm));c.size=Q.h;c.near=.1;c.far=60.;c.look_at_from_position(Vector3(Q.at[0],30.,Q.at[1]),Vector3(Q.at[0],0,Q.at[1]),Vector3(0,0,-1))
	for i in 5:await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png("/tmp/w/ort%s/总平面.png"%h);get_tree().quit()

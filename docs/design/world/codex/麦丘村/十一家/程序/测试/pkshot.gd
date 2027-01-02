extends Node3D
func _ready():
	var D=load("res://maiqiu_houses/house_day.gd")
	var e:=Environment.new();e.background_mode=Environment.BG_COLOR;e.background_color=Color(.55,.72,.9);e.tonemap_mode=Environment.TONE_MAPPER_ACES;e.tonemap_exposure=.725;e.adjustment_enabled=true;var we:=WorldEnvironment.new();we.environment=e;add_child(we)
	var s:=DirectionalLight3D.new();s.shadow_enabled=true;s.shadow_normal_bias=1.6;s.directional_shadow_max_distance=60.;add_child(s);s.look_at_from_position(Vector3(-6,9,8),Vector3.ZERO)
	var c:=Camera3D.new();add_child(c);c.fov=50
	for id in OS.get_environment("HIDS").split(","):
		var H=load("res://maiqiu_houses/house_%s/house_%s.tscn"%[id,id]).instantiate();add_child(H)
		c.look_at_from_position(Vector3(-5,2.4,12.5),Vector3(0,2.2,0))
		for n in 2:
			s.visible=n==0;e.background_color=Color(.55,.72,.9) if n==0 else Color(.05,.08,.16)
			if n==0:D.set_light(.725,true)
			else:D.set_light(.725,true,Vector3(.115,.19,.40),Vector3(.15,.22,.43))
			H.set_lamps(float(n))
			for i in 5:await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("/tmp/v/pk_%s_%d.jpg"%[id,n])
		H.free()
	get_tree().quit()

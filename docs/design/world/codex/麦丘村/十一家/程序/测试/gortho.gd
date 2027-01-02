extends Node3D
## 正投影：从模型直接拍立面、平面和每件物件，出图用
func _ready():
	var H=load("res://maiqiu_houses/house_%s/house_%s.tscn"%[OS.get_environment("HID"),OS.get_environment("HID")]).instantiate();add_child(H)
	# 会动的件（燕子、风向标）平时挂在 alive 底下，出图时照 放哪里.json 摆一份不动的
	if H.has_node("Outside/alive") or H.has_node("Outside/living"):
		for a in ["Outside/alive","Outside/living"]:
			if H.has_node(a):H.get_node(a).free()
		var PL:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("/tmp/w/x"+OS.get_environment("HID")+"/放哪里.json"))
		for k in PL:
			if H.get_node("Outside").has_node(k) or k=="window_rooms":continue
			var g:Node3D=load("res://maiqiu_houses/house_%s/%s.glb"%[OS.get_environment("HID"),k]).instantiate();g.name=k;H.get_node("Outside").add_child(g);g.position=Vector3(PL[k][1][0],PL[k][1][1],PL[k][1][2])
			for m in g.find_children("*","MeshInstance3D",true,false):H._dress(m)
	H.set_light(1.,false);H.get_node("far").visible=false;H.get_node("roof_shadow").visible=false
	for m in H.find_children("*","GeometryInstance3D",true,false):m.visibility_range_end=0;m.visibility_range_begin=0
	var L:Array=JSON.parse_string(FileAccess.get_file_as_string("/tmp/w/ortho"+OS.get_environment("HID")+".json"))
	var vp:=SubViewport.new();vp.own_world_3d=false;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;vp.msaa_3d=Viewport.MSAA_4X;vp.transparent_bg=true;add_child(vp)
	var c:=Camera3D.new();c.projection=Camera3D.PROJECTION_ORTHOGONAL;vp.add_child(c);c.current=true
	var e:=Environment.new();e.background_mode=Environment.BG_CLEAR_COLOR;e.tonemap_mode=Environment.TONE_MAPPER_LINEAR;c.environment=e
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;add_child(sun);sun.directional_shadow_max_distance=60.;sun.shadow_blur=.6
	var parts:Array=H.get_node("Outside").get_children()+[H.get_node("window_rooms")]
	for q in L:
		for p in parts:p.visible=(p.name in q.show) if q.has("show") else not (p.name in q.get("hide",[]))
		H.get_node("roof_shadow").visible=H.get_node("Outside/house_roof").visible;H.get_node("wall_shadow").visible=H.get_node("Outside/house_body").visible and H.get_node("Outside/house_roof").visible
		vp.size=Vector2i(int(q.w*q.ppm),int(q.h*q.ppm));c.size=q.h;c.near=.01
		var p:=Vector3(q.at[0],q.at[1],q.at[2]);var D={"S":Vector3(0,0,1),"N":Vector3(0,0,-1),"W":Vector3(-1,0,0),"E":Vector3(1,0,0),"T":Vector3(0,1,0)}
		var d:Vector3=D[q.dir];var dist:float=q.get("dist",20.);c.far=dist+q.get("deep",25.)
		c.look_at_from_position(p+d*dist,p,Vector3(0,0,-1) if q.dir=="T" else Vector3.UP)
		var s:Vector3=(d+Vector3(-.45 if q.dir!="E" and q.dir!="W" else 0.,.75,0)+(Vector3(0,0,-.45) if q.dir=="W" else Vector3(0,0,.45) if q.dir=="E" else Vector3.ZERO)+(Vector3(0,0,.6) if q.dir=="T" else Vector3.ZERO)).normalized();sun.look_at_from_position(s*20.,Vector3.ZERO,Vector3(0,0,1) if abs(s.y)>.95 else Vector3.UP)
		for i in 4:await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_png("/tmp/w/ort"+OS.get_environment("HID")+"/"+q.name+".png");print("拍 ",q.name)
	get_tree().quit()

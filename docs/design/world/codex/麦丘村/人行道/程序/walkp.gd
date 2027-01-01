extends Node3D
var left:=0
func walk(nm:String,pts:Array):
	var c:=CharacterBody3D.new();var s:=CollisionShape3D.new();var cap:=CapsuleShape3D.new();cap.radius=.28;cap.height=1.9;s.shape=cap;s.position.y=.95;c.add_child(s);c.floor_max_angle=deg_to_rad(40);c.floor_snap_length=.2;c.collision_mask=1;c.collision_layer=2;add_child(c);c.position=Vector3(pts[0][0],pts[0][1]+.1,pts[0][2])
	var steep:=0.;var dz:=0.;var y:=-99.;var ok:=true
	for i in range(1,pts.size()):
		var T:=Vector3(pts[i][0],0,pts[i][2]);var n:=0
		while Vector2(c.position.x-T.x,c.position.z-T.z).length()>.12 and n<400:
			var d:=T-c.position;d.y=0;c.velocity=d.normalized()*1.6+(Vector3(0,c.velocity.y-.16,0) if not c.is_on_floor() else Vector3(0,-.5,0));c.move_and_slide();n+=1
			if c.is_on_floor():
				steep=maxf(steep,rad_to_deg(c.get_floor_angle()))
				if y>-90 and n>20:dz=maxf(dz,absf(c.position.y-y))
				y=c.position.y
			await get_tree().physics_frame
		if n>=400:print("WALK ",nm," 卡住 第",i,"点 ",c.position," ",c.get_slide_collision(0).get_normal() if c.get_slide_collision_count()>0 else "", " ",c.get_slide_collision(0).get_collider().get_parent().name if c.get_slide_collision_count()>0 else "");ok=false;break
	if ok:print("WALK ",nm," 通 最陡 ",snappedf(steep,.1)," 度 一步最大跳 ",snappedf(dz,.001))
	c.queue_free();left-=1
func _ready():
	Engine.physics_ticks_per_second=60;Engine.time_scale=8.;Engine.max_physics_steps_per_frame=60
	add_child(load("res://maiqiu_houses/street/pavement.tscn").instantiate())
	var X=load("res://ctx_road.glb").instantiate();X.position=Vector3(7390,0,8560);add_child(X)
	for m in X.find_children("*","MeshInstance3D",true,false):m.create_trimesh_collision()
	await get_tree().create_timer(.5).timeout
	var W=JSON.parse_string(FileAccess.get_file_as_string("/tmp/pv/walk.json"))
	for k in W:left+=1;walk(k,W[k])
	while left>0:await get_tree().create_timer(.2).timeout
	get_tree().quit()

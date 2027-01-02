extends Node3D
func ray(a:Vector3,b:Vector3):
	var q:=PhysicsRayQueryParameters3D.create(a,b);return get_world_3d().direct_space_state.intersect_ray(q)
func walk(name_:String,pts:Array,r:=.28,h:=1.5):
	# 用玩家大小的胶囊沿路走，走得到终点才算通
	var c:=CharacterBody3D.new();var s:=CollisionShape3D.new();var cap:=CapsuleShape3D.new();cap.radius=r;cap.height=h;s.shape=cap;s.position.y=h/2;c.add_child(s);c.floor_max_angle=deg_to_rad(50);c.floor_snap_length=.25;add_child(c);c.position=pts[0]
	var ok:=true
	for i in range(1,pts.size()):
		var n:=0
		while Vector2(c.position.x-pts[i].x,c.position.z-pts[i].z).length()>.12 and n<400:
			var d:Vector3=pts[i]-c.position;d.y=0;c.velocity=d.normalized()*1.6+Vector3(0,c.velocity.y-9.8/60.,0) if not c.is_on_floor() else d.normalized()*1.6+Vector3(0,-.5,0);c.move_and_slide();n+=1;await get_tree().physics_frame
		if n>=400:ok=false;print("WALK ",name_," 卡住 第",i," 点 ",c.position);break
	if ok:print("WALK ",name_," 走得通 终点高 ",snappedf(c.position.y,.01))
	c.queue_free();return ok
func _ready():
	Engine.physics_ticks_per_second=60
	var H=load("res://house_11082/house_11082.tscn").instantiate();add_child(H)
	var g:=StaticBody3D.new();var s:=CollisionShape3D.new();var b:=BoxShape3D.new();b.size=Vector3(60,1,20);s.shape=b;g.add_child(s);add_child(g);g.position=Vector3(0,-.85-.5,5.52+10.)
	await get_tree().create_timer(.3).timeout
	var n:=0;var cs:=0
	for m in H.find_children("*","CollisionShape3D",true,false):cs+=1
	for m in H.find_children("*","MeshInstance3D",true,false):n+=1
	print("网格 ",n," 碰撞 ",cs)
	var yard=[Vector3(5.0,0,-12),Vector3(5,0,-12)]
	for id in H.LEAVES:
		var a=H._leaf[id].rotation.y;H.set_open(id,not H.is_open(id),.2);await get_tree().create_timer(.35).timeout;print("门 ",id," 转了 ",snappedf(rad_to_deg(H._leaf[id].rotation.y-a),.1)," 度")
		H.set_open(id,not H.is_open(id),.05);await get_tree().create_timer(.1).timeout
	await walk("院门关着右扇_只开左扇",[Vector3(-.45,-.8,7.0),Vector3(-.45,-.8,5.0),Vector3(-.2,-.1,2.6),Vector3(.08,0,.9)])
	await walk("前门关着",[Vector3(.08,-.1,1.6),Vector3(.08,0,-1.)])
	for id in H.LEAVES:H.set_open(id,true,.05)
	await get_tree().create_timer(.2).timeout
	await walk("院门到前门进屋",[Vector3(.08,-.8,7.0),Vector3(.08,-.8,5.0),Vector3(.08,-.1,2.6),Vector3(.08,0,.9),Vector3(.08,0,-1.5)])
	await walk("车门到旁边的院子",[Vector3(6.5,-.7,7.),Vector3(6.5,-.6,0),Vector3(6.55,-.1,-3.2),Vector3(7.5,0,-3.6)])
	await walk("前院绕到后门进屋",[Vector3(.08,-.1,1.4),Vector3(-5.0,0,1.2),Vector3(-6.3,0,-1),Vector3(-6.3,0,-6),Vector3(-5.2,0,-9.8),Vector3(2.15,0,-10.2),Vector3(2.15,0,-7.5)])
	await walk("沿墙斜坡到前门",[Vector3(6.6,-.6,1.),Vector3(4.6,-.5,.75),Vector3(1.2,-.1,.75),Vector3(.08,0,.9)])
	get_tree().quit()

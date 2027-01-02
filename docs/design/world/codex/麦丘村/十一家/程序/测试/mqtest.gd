extends "res://test.gd"
func _ready():
	Engine.physics_ticks_per_second=60
	var a=OS.get_cmdline_user_args();var H=load("res://maiqiu_houses/house_%s/house_%s.tscn"%[a[0],a[0]]).instantiate();add_child(H)
	var D:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("/tmp/w/x%s/尺寸.json"%a[0]));var gy:float=D["院子海拔"]-D["位置"]["一楼地板海拔"]
	var g:=StaticBody3D.new();var s:=CollisionShape3D.new();var b:=BoxShape3D.new();b.size=Vector3(60,1,60);s.shape=b;g.add_child(s);add_child(g);g.position=Vector3(0,gy-.5,0)
	var fs=D["台阶"].get("front_steps") if D.has("台阶") else null
	if fs: # 门前是比院子低的街面
		g.position.z=-30.;var g2:=StaticBody3D.new();var s2:=CollisionShape3D.new();var b2:=BoxShape3D.new();b2.size=Vector3(60,1,60);s2.shape=b2;g2.add_child(s2);add_child(g2);g2.position=Vector3(0,float(fs["脚高"])-.5,30.)
	if D.get("后面地面")!=null: # 后院和前面不一样高
		var g3:=StaticBody3D.new();var s3:=CollisionShape3D.new();var b3:=BoxShape3D.new();b3.size=Vector3(60,1,60);s3.shape=b3;g3.add_child(s3);add_child(g3);g3.position=Vector3(0,float(D["后面地面"])-.5,-30.-float(a[1]))
		g.position.z=-30. if false else 30.
		if fs:g.position.y=-50.
	await get_tree().create_timer(.3).timeout
	print("网格 ",H.find_children("*","MeshInstance3D",true,false).size()," 碰撞 ",H.find_children("*","CollisionShape3D",true,false).size())
	for id in H.leaves:
		H.set_open(id,false,.02);await get_tree().create_timer(.1).timeout
		var r=H._leaf[id].rotation.y;H.set_open(id,true,.2);await get_tree().create_timer(.35).timeout;print("门 ",id," 转了 ",snappedf(rad_to_deg(H._leaf[id].rotation.y-r),.1)," 度")
	for st in [false,true]:
		for id in H.leaves:H.set_open(id,st,.05)
		await get_tree().create_timer(.2).timeout
		for d in D["门"]:
			var c:float=d["中"];var z:float=0. if d["面"]=="S" else -float(a[1]);var o:=1. if d["面"]=="S" else -1.
			if fs and fs.has("正面") and d["面"]=="S":
				var fz:float=-float(fs["脚在"])+.8;var hh:float=float(fs["脚高"]);await walk(("开着 " if st else "关着（应该卡住） ")+"从正面走台阶到 "+d["号"],[Vector3(c,hh+.05,fz),Vector3(c,0,1.),Vector3(c,0,z-1.3)])
			elif fs and d["面"]=="S":
				var m:float=-float(fs["伸出"])*.5;var q:float=float(fs["脚在"]);var fy:float=float(fs["脚高"]);var pc:float=(fs["平台"][0]+fs["平台"][1])*.5
				await walk(("开着 " if st else "关着（应该卡住） ")+"从街上走台阶到 "+d["号"],[Vector3(q-.5,fy+.05,2.6),Vector3(q-.5,fy,-m),Vector3(pc,0,-m),Vector3(c,0,-m),Vector3(c,0,z-1.3)])
				if st:await walk("从平台往外走（栏杆应该挡住）",[Vector3(c,.05,-m),Vector3(c,0,3.)])
			elif d["面"]=="S" or d["面"]=="N":await walk(("开着 " if st else "关着（应该卡住） ")+d["号"],[Vector3(c,(gy if o>0. or D.get("后面地面")==null else float(D["后面地面"]))+.05,z+o*3.),Vector3(c,0,z+o*1.),Vector3(c,0,z-o*1.3)])
	get_tree().quit()

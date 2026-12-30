extends SceneTree
## Station block one. Each test starts in a real landing or hallway and crosses
## the retained room's door. Street and staircase tests are deliberately separate.
var out := OS.get_environment("CAFE_OUT")
var poses := {}
var game
var rooms
var walk
var fp:FileAccess
var portal:FileAccess
var bad:=0

func _initialize():
	run.call_deferred()

func check(row):
	var key:String=row[0]
	var label:=key+"-"+str(int(row[1]))
	var pose:Transform3D=poses[key]
	var xp:float=row[4]
	var yp:float=row[3]
	var zp:float=row[5]
	var into:float=row[6]
	var door:Vector3=pose * Vector3(xp,yp,-zp)
	var forward:Vector3=pose.basis.z * -into
	var eye:=door+forward*.37+Vector3.UP*1.51
	var aim:Vector3=pose * Vector3(row[7],yp+1.08,-row[8])
	if key=="17652" and int(row[1])==1:
		eye=pose*Vector3(.94,1.46,-6.21)
		aim=pose*Vector3(-1.,.84,-5.96)
	if int(row[1])==1 and key!="17652":
		if key=="17452":aim=pose*Vector3(-.48,1.,-8.27)
		elif key=="17451":aim=pose*Vector3(-1.9,1.,-10.77)
		elif key=="17651":aim=pose*Vector3(1.85,1.12,-7.94)
		elif key=="17656":aim=pose*Vector3(1.72,1.13,-7.78)
	game.cam.look_at_from_position(eye,aim)
	game.update_lod(true)
	var ready:=false
	for i in 1150:
		game.atmosphere(3.)
		game.update_lod()
		await process_frame
		if i%10==9 and rooms.active.has("leaf") and rooms.active["leaf"].occupants.has(key):
			game.get_node("places").focus(eye)
			if i>=29 and game.get_node("places").active.size()>=game.get_node("places").wanted.size():
				ready=true
				break
	var passed:=0
	var gap:=0.
	var good:=true
	for g in row[9]:
		var center:Vector3=pose*Vector3(g[1],yp,-g[2])
		var direction:Vector3=pose.basis.z*-float(g[3])
		var start:=center-direction*.43
		walk.foot=start
		walk.refresh()
		await physics_frame
		await physics_frame
		walk.foot.y=walk.ground(start)
		var entry:bool=ready and absf(walk.foot.y-start.y)<.08 and not walk.barrier(walk.foot)
		var steps:=0
		for i in 32:
			if not entry:break
			entry=walk.advance(direction*(.05 if i<16 else -.05)) and absf(walk.foot.y-start.y)<.08
			if entry:steps+=1
		var diff:float=walk.foot.distance_to(start)
		var values:=[key,int(row[1]),g[0],center.x,center.y,center.z,steps,diff,entry]
		portal.store_csv_line(PackedStringArray(values.map(func(v):return str(v))))
		portal.flush()
		gap=maxf(gap,diff)
		good=good and entry
		passed+=steps
	var height:float=rooms.active["leaf"].occupants[key].global_position.y if ready else -1.
	for j in 6:await RenderingServer.frame_post_draw
	var err:=root.get_texture().get_image().save_jpg(out.path_join(label+".jpg"),.965)
	var ok:bool=ready and good and gap<.02 and absf(height-pose.origin.y)<.001 and err==OK
	if not ok:bad+=1
	var result:=[key,int(row[1]),row[2],ready,height,pose.origin.y,passed,gap,ok,eye.x,eye.y,eye.z,aim.x,aim.y,aim.z]
	fp.store_csv_line(PackedStringArray(result.map(func(v):return str(v))))
	fp.flush()
	print("STATION_BACK ",result)
	walk.leave()
	await process_frame

func run():
	var shots=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("back.json")))
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for h in data["房子"]:
		var axis:Basis=preload("res://town/station/street.gd").frame(h["往右"],h["往屋里"])
		var origin=h["门面正中"]
		poses[str(int(h["编号"]))]=Transform3D(axis,Vector3(origin[0],h["地板海拔"],origin[1]))
	game=load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.manual=true
	game.set_process(false)
	game.sky.hour=14.
	game.sky.rate=0.
	game.cam.fov=72.
	game.cam.near=.047
	rooms=game.get_node("rooms")
	walk=game.walk
	fp=FileAccess.open(out.path_join("room.csv"),FileAccess.WRITE)
	portal=FileAccess.open(out.path_join("doors.csv"),FileAccess.WRITE)
	portal.store_line("id,level,room,x,y,z,steps,return_gap,pass")
	fp.store_line("id,level,room,ready,house_h,target_h,steps,gap,pass,x,y,z,aim_x,aim_y,aim_z")
	for row in shots:
		if OS.get_cmdline_user_args().size()>0 and not OS.get_cmdline_user_args().has(row[0]): continue
		await check(row)
	fp.close()
	portal.close()
	print("Failed ",bad)
	game.queue_free()
	for n in 5:await process_frame
	quit(0 if bad==0 else 1)

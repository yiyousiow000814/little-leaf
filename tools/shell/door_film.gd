extends SceneTree

# Replay the walking interaction with the camera detached for hardware checks.
var island
var folder=OS.get_environment("CAFE_OUT")
var frame_index=0

func _initialize():
	island=load("res://shell/island.tscn").instantiate()
	start.call_deferred()

func vec(a):
	return Vector3(a[0],a[1],a[2])

func operate(d):
	var cam=island.cam
	var saved=cam.transform
	var normal=Vector3(-sin(d.yaw),0,cos(d.yaw))
	if d.paired and normal.dot(saved.origin-d.focus)<0.:normal=-normal
	island.body.position=d.focus+normal*1.26-Vector3.UP
	cam.position=island.body.position+Vector3.UP*1.6
	cam.look_at(d.focus)
	var success=island.use_room_door()
	cam.transform=saved
	if not success:
		push_error("Interaction failed")
		quit(1)

func start():
	root.add_child(island)
	island.set_process(false)
	island.set_physics_process(false)
	await physics_frame
	await physics_frame
	island.atelier_view(false,0)
	island.cam.near=.034
	var shots=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SHELL_VIEWS")))
	var doors={}
	for d in island.room_doors:
		doors[str(d.item.name)]=d
		d.goal=0.
		island.pose_door(d,0.,false)
	var test=OS.get_cmdline_user_args().has("--sample")
	var takes=[[21,"Home12102_door0",1],[0,"Home12102_door0",2],[6,"Home12157_door1",1],[18,"Home12109_door0",2],[12,"Home12109_door1",1],[15,"Home12109_door1",2]]
	var exterior=OS.get_cmdline_user_args().has("--entrances")
	if OS.get_cmdline_user_args().has("--rooms"):
		takes=[[0,"Home12102_door0",1],[66,"Home12102_door0",2],
			[9,"Home12157_door0",1],[18,"Home12157_door1",1],[27,"Home12157_door2",1],
			[36,"Home12109_door0",1],[45,"Home12109_door1",1],[51,"Home12109_door1",2]]
	if exterior:
		takes=[]
		for i in 4:
			var key=["Home12102_doorFrontL","Home12157_doorFrontL","Home12109_doorFrontL","Home12109_doorYardL"][i]
			takes.append([9*i,key,1])
			if i==0:takes.append([9*i+6,key,2])
			takes.append([9*i+3,key,1])
	var seams=OS.get_cmdline_user_args().has("--seams")
	if seams:
		# Append two safe detail views to either of the existing shot lists.
		if exterior:
			takes[1]=[shots.size()-2,"Home12102_doorFrontL",2]
			takes.insert(2,[shots.size()-1,"Home12102_doorFrontL",1])
		else:
			takes.resize(6)
			takes[1]=[shots.size()-2,"Home12102_door0",2]
			takes.insert(2,[shots.size()-1,"Home12102_door0",2])
	for take in takes:
		var shot=shots[take[0]]
		var d=doors[take[1]]
		island.cam.position=vec(shot[1])
		island.cam.look_at(vec(shot[2]))
		island.cam.fov=shot[5]
		for j in range(4):await RenderingServer.frame_post_draw
		var slow=take[2]
		var swing=(33 if exterior else 22)*slow
		var count=25+2*swing
		var close=17+swing
		for i in count:
			if i==8 or i==close:operate(d)
			for step in range(2):island.step_room_doors(1./(60.*slow))
			if (i==close-1 and d.amount!=1.) or (i==count-1 and d.amount!=0.):
				push_error("Incomplete sweep")
				quit(1)
				return
			# Cut the detail take before the door swings across this sight line.
			if not seams and exterior and slow==2 and i>40:continue
			if test and i not in [0,8+int(.45*swing),close-2]:continue
			await RenderingServer.frame_post_draw
			if root.get_texture().get_image().save_jpg(folder+"/s%05d.jpg"%frame_index,.948)!=OK:
				quit(1)
				return
			frame_index+=1
		print(d.item.name," frames ",frame_index)
	quit()

extends SceneTree
## B19. Use the streamed game's physical floor, not the six metre DEM.
func _initialize():
	run.call_deferred()

func traverse(walk, space, path):
	var start=path[0]
	var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(start+Vector3.UP*1.2,start-Vector3.UP*1.2,1 | 8))
	if not hit or absf(hit.normal.y)<.48:return false
	walk.foot=hit.position
	if walk.barrier(walk.foot):return false
	for i in range(1,path.size()):
		var delta=path[i]-path[i-1]
		var count=ceili(delta.length()/.1)
		for j in count:
			if not walk.advance(delta/count):return false
		if Vector2(path[i].x-walk.foot.x,path[i].z-walk.foot.z).length()>.045:return false
	return true

func crossing(walk,space,uid,foot,inward,along):
	# The inside of these bends leads into a wall or hedge if extended straight.
	for offset in [.95, .72, 1.2, 1.45]:
		var mid=foot+inward*offset
		var path=[mid-along*1.4,mid+along*1.4]
		if uid in [494,2378,1713]:
			var side=-1 if uid==1713 else 1
			path=[foot+inward*2.0,mid+along*(.15*side),mid+along*(1.65*side)]
		if not traverse(walk,space,path):continue
		path.reverse()
		if not traverse(walk,space,path):continue
		print("walk ",uid," offset ",offset)
		return 1
	return 0

func run():
	var folder=OS.get_environment("CAFE_OUT")
	var args=OS.get_cmdline_user_args()
	var data=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join(args[0]+".json")))
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.
	var walk=world.walk
	var stream=world.get_node("places")
	var report=FileAccess.open(folder.path_join(args[0]+".csv"),FileAccess.WRITE)
	report.store_line("id,y,old_floor,new_floor,normal,side_a,side_b,walk,source")
	var last=Vector3.INF
	var space=world.get_world_3d().direct_space_state
	var n=0
	var failures=0
	for row in data:
		var old=Vector3(row[1],row[2],row[3])
		var foot=Vector3(row[4],row[2],row[5])
		var inward=Vector3(-cos(row[6]),0.,-sin(row[6]))
		var along=inward.cross(Vector3.UP)
		walk.foot=foot
		world.cam.position=foot+Vector3.UP*1.6
		if foot.distance_to(last)>50:
			world.update_lod(true)
			last=foot
			for j in 4:await process_frame
		# A house can be ready before the pavement page. A missing ray
		# is never a height; leave an explicit sentinel after the timeout.
		var probe=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*1.8,foot-Vector3.UP*2.5,1 | 8)
		if args.has("walk"):
			# Include walls and furniture before testing a walk.
			var settle=Time.get_ticks_msec()+800
			while Time.get_ticks_msec()<settle:await process_frame
		var deadline=Time.get_ticks_msec()+1800
		while true:
			walk.refresh()
			await physics_frame
			await physics_frame
			if not space.intersect_ray(probe).is_empty() and not stream.waiting_at(foot):break
			if Time.get_ticks_msec()>deadline:break
			for j in 3:await process_frame
		var sample=[]
		var label="none"
		var normal=0.
		for point in [old,foot,foot+along*.19,foot-along*.19]:
			var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(point+Vector3.UP*1.8,point-Vector3.UP*2.5,1 | 8))
			sample.append(hit.position.y if hit else -999.)
			if sample.size()==2 and hit:
				label=hit.collider.get_parent().name
				normal=hit.normal.y
		var ok=-1
		if args.has("walk") and sample[1]>-900:
			foot.y=sample[1]
			ok=crossing(walk,space,int(row[0]),foot,inward,along)
		if args.has("walk") and ok!=1:failures+=1
		report.store_line("%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d,%s"%[row[0],row[2],sample[0],sample[1],normal,sample[2],sample[3],ok,label])
		n+=1
		if n%10==0:report.flush()
	report.close()
	print("B19 measured ",n," failures ",failures)
	world.queue_free()
	for j in 4:await process_frame
	quit(1 if failures else 0)

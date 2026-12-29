extends SceneTree
## One connected world per run. The route planner may suggest a detour,
## but only a continuous series of real footpath.advance calls can pass.
var game
var walker
var places
var rooms
var trace := PackedVector3Array()
var visits := []
var stage := ""
var failure := ""
var detail := ""
var peak := 0.
var distance := 0.
var reloaded := 0
var focus_at := Vector3.INF
var subject
var rural
var entered := false

func _initialize():
	call_deferred("run")

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()<1 or DisplayServer.get_name()!="headless":
		push_error("Use headless with route folder")
		quit(2)
		return
	var tests=JSON.parse_string(FileAccess.get_file_as_string(args[0].path_join("routes.json")))
	game=preload("res://terrain/world.tscn").instantiate()
	game.manual=true
	root.add_child(game)
	game.set_process(false)
	assert(game.connected)
	places=game.get_node("places")
	rooms=game.get_node("rooms")
	walker=game.walk
	var out:=FileAccess.open(args[0].path_join("walk.csv"),FileAccess.WRITE)
	var log_file:=FileAccess.open(args[0].path_join("paths.jsonl"),FileAccess.WRITE)
	out.store_line("area,id,storeys,reached,result,stage,reason,steps,metres,max_rise,start_x,start_z,end_x,end_z,end_h,elapsed_ms")
	var passed:=0
	for test in tests:
		subject=test
		rural=game.get_node(subject.slug) if subject.slug in ["cape","outland"] else null
		if args.size()>1 and not args.has(subject.slug+"/"+subject.id):continue
		var stamp:=Time.get_ticks_msec()
		failure=""
		detail=""
		trace.clear()
		visits=[]
		distance=0.
		peak=0.
		entered=false
		reloaded=0
		var ok=await visit()
		if ok:passed+=1
		var start:=Vector3.ZERO if trace.is_empty() else trace[0]
		var finish:=Vector3.ZERO if trace.is_empty() else trace[-1]
		var row:="%s,%s,%d,%d,%s,%s,%s,%d,%.3f,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%d"%[
			test.slug,test.id,test.storeys,visits.size(),"pass" if ok else "review",stage,failure,
			maxi(trace.size()-1,0),distance,peak,start.x,start.z,finish.x,finish.z,finish.y,Time.get_ticks_msec()-stamp]
		print(row," ",detail)
		out.store_line(row)
		out.flush()
		var steps:=[]
		for p in trace:steps.append([p.x,p.y,p.z])
		log_file.store_line(JSON.stringify([test.slug,test.id,visits,detail,steps]))
		log_file.flush()
		walker.leave()
		await process_frame
	out.close()
	log_file.close()
	print("Round trips ",passed)
	game.queue_free()
	for n in 5:await process_frame
	quit()

func horizontal(p:Vector3)->Vector3:
	return Vector3(p.x,0.,p.z)

func occupants()->Dictionary:
	if rural:
		return rural.rooms.rooms.occupants
	if rooms.active.has(subject.slug):
		return rooms.active[subject.slug].occupants
	return {}

func active():
	return occupants().has(subject.id)

func load_near():
	game.cam.position=walker.foot+Vector3.UP*walker.EYE
	game.update_lod()
	walker.refresh()
	await physics_frame
	focus_at=walker.foot
	reloaded+=1
	if entered and not active():
		return reject("stream_lost",str(walker.foot))
	if walker.barrier(walker.foot):
		return reject("overlap",obstacle(walker.foot))
	return true

func reject(issue,why=""):
	failure=issue
	detail=why
	return false

func obstacle(p:Vector3)->String:
	var who:=[]
	if walker.barrier(p):
		for hit in game.get_world_3d().direct_space_state.intersect_shape(walker.probe,4):
			var node=hit.collider
			who.append(str(node.get_path()))
	return str(p," ",who)

# Evaluate candidate links with the same ray, step and capsule as the game.
# This function never moves the walker or sets its altitude.
func segment(a:Vector3,b:Vector3):
	var delta:=horizontal(b-a)
	var n:=maxi(1,ceili(delta.length()/.051))
	var from:=a
	for j in range(1,n+1):
		var p:=a+delta*(float(j)/n)
		p.y=from.y
		p.y=walker.ground(p)
		if absf(p.y-from.y)>walker.STEP+.002 or walker.barrier(p):return null
		from=p
	return from

func plan(goal:Vector3,tolerance:float):
	var start:Vector3=walker.foot
	var direct=segment(start,goal)
	if direct!=null and absf(direct.y-goal.y)<=tolerance:return [goal]
	# A small local grid is sufficient for doors and landings. Permit
	# separate states above and below the same point on a staircase.
	var step:=.24
	var open:=[Vector3i.ZERO]
	var cost:={Vector3i.ZERO:0.}
	var pos:={Vector3i.ZERO:start}
	var via:={}
	var done:={}
	var score:={Vector3i.ZERO:0.}
	for i in 900:
		if open.is_empty():break
		var best:=0
		for j in range(1,open.size()):
			if score[open[j]]<score[open[best]]:best=j
		var at:Vector3i=open.pop_at(best)
		done[at]=true
		var here:Vector3=pos[at]
		if (i%8==0 or here.distance_to(goal)<1.) and here.distance_to(goal)<5.:
			var end=segment(here,goal)
			if end!=null and absf(end.y-goal.y)<=tolerance:
				var result:=[goal]
				while via.has(at):
					result.push_front(pos[at])
					at=via[at]
				return result
		for dx in [-1,0,1]:
			for dz in [-1,0,1]:
				if dx==0 and dz==0:continue
				var to:=at+Vector3i(dx,0,dz)
				if done.has(to) and absf(pos[to].y-here.y)<.05:continue
				var dst:=start+Vector3(to.x*step,0.,to.z*step)
				var reached=segment(here,dst)
				if reached==null:continue
				to.y=roundi((reached.y-start.y)/.25)
				if done.has(to):continue
				var weight:float=cost[at]+here.distance_to(reached)
				if weight>=cost.get(to,INF):continue
				if not cost.has(to):open.append(to)
				via[to]=at
				pos[to]=reached
				cost[to]=weight
				score[to]=weight+1.6*reached.distance_to(goal)
	return []

func stride(destination:Vector3):
	var diff:=horizontal(destination-walker.foot)
	var n:=maxi(1,ceili(diff.length()/.051))
	for j in n:
		if focus_at.distance_to(walker.foot)>1.12:
			if not await load_near():return false
		var delta:=horizontal(destination-walker.foot)/(n-j)
		var prev:Vector3=walker.foot
		if not walker.advance(delta):
			var p:=prev+delta
			p.y=walker.ground(p)
			return reject("grade" if absf(p.y-prev.y)>walker.STEP+.002 else "blocked",str(prev," -> ",obstacle(p)))
		trace.append(walker.foot)
		distance+=prev.distance_to(walker.foot)
		peak=maxf(peak,absf(walker.foot.y-prev.y))
		game.cam.position=walker.foot+Vector3.UP*walker.EYE
		if rural:rural.doors.advance(game.cam.position,.025)
		else:places.entries.tick(game.cam.position,.025)
	return true

func go(goal:Vector3,tolerance:float):
	# Replan after each load so furniture streamed in near the door is real.
	var blocked_at:=Vector3.INF
	for n in 120:
		var options=plan(goal,tolerance)
		if not options:return reject("path",str(walker.foot," -> ",obstacle(goal)))
		var marker:=reloaded
		for point in options:
			var d:=horizontal(point-walker.foot)
			if d.length()>1.:
				point=walker.foot+d.normalized()
			if not await stride(point):
				# A furnishing can enter the near collision set during the
				# stride. Replan from the last good foot, never restore a pose.
				if failure!="blocked" or blocked_at.distance_to(walker.foot)<.04:return false
				blocked_at=walker.foot
				failure=""
				detail=""
				break
			if horizontal(walker.foot-goal).length()<.008:
				if absf(walker.foot.y-goal.y)>tolerance:return reject("level",str(walker.foot," -> ",goal))
				return true
			if d.length()>1. or marker!=reloaded:break
	return reject("budget",str(goal))

func visit():
	stage="street"
	if subject.gates.is_empty():return reject("unresolved_start")
	var gate=subject.gates[0][0]
	var road=subject.gates[0][1][0]
	var door:=Vector3(gate[0],gate[1],gate[2])
	var inward:=Vector3(gate[4],0.,-gate[3]).normalized()
	var street:=Vector3(road[0],door.y,road[1])
	game.cam.look_at_from_position(street+Vector3.UP*walker.EYE,door)
	walker.enter(game.cam.position)
	for i in 6000:
		await process_frame
		if i<5:continue
		if i%100==0:OS.delay_msec(4)
		# A far silhouette can be deliberately superseded by the opening
		# facade. Wait for all collision-bearing pages in the walk area.
		var ready:bool=not rural or rural.active.has(subject.id)
		for key in places.wanted:
			if key>=0 and places.cells[key][1]!=3 and not places.active.has(key):
				if places.cells[key][0].grow(street.distance_to(door)+20.).has_point(street):
					ready=false
					break
		if ready:break
		if i==5999:return reject("stream_wait")
	walker.refresh()
	for i in 3:await physics_frame
	walker.settle_spawn(.05)
	walker.foot.y=walker.ground(walker.foot)
	if not await load_near():return false
	trace.append(walker.foot)
	# Feet are still outdoors here. Follow the actual rise of the apron;
	# the interior floor elevation is checked separately after crossing.
	var apron:=.15 if subject.slug=="leaf" and subject.id=="17651" else .28
	if subject.slug=="leaf" and subject.id in ["17655","17654"]:
		# Stop on the public walk before approaching these two doorsteps.
		if not await go(door-inward*.52,.53):return false
	elif not await go(door-inward*apron,.32):return false
	stage="entry"
	for i in 80:
		await process_frame
		if active():break
	if not active():return reject("no_room")
	entered=true
	if not await load_near():return false
	if not await stride(door+inward*.73):return false
	if not await load_near():return false
	var house=occupants()[subject.id]
	var origin:Transform3D=house.global_transform
	var threshold:=trace.size()-1
	# Door sills in the island villages are sometimes three steps below
	# the room. Count a floor only once its actual finished level is reached.
	var floor_y:=origin.origin.y
	if absf(door.y-floor_y)>.08:
		var raised:=door+inward*maxf(.93,.36+ceilf(absf(floor_y-door.y)/.17)*.33)
		raised.y=floor_y
		if not await go(raised,.07):return false
	if absf(floor_y-walker.foot.y)>.19:return reject("entry_level")
	if subject.storeys==1:
		stage="inside"
		var usable:=false
		# A stall counter can occupy the first straight line. Find real
		# free aisle space on either side, at least 2.35 m into the shop.
		for depth in [2.35,2.85,3.35]:
			for side in [0.,.65,-.65,1.35,-1.35,1.95,-1.95]:
				var target:Vector3=door+inward*depth+inward.cross(Vector3.UP)*side
				target.y=floor_y
				if walker.barrier(target) or plan(target,.125).is_empty():continue
				if await go(target,.125):
					usable=true
					break
				if failure!="path":return false
				failure=""
				detail=""
			if usable:break
		if not usable:return reject("inside_path",str(walker.foot))
	visits.append(trace.size()-1)
	for floor_index in range(1,int(subject.storeys)):
		stage="floor"+str(floor_index+1)
		var pick=[]
		var winding:=false
		var best:=INF
		for flight in subject.flights:
			var t=flight[1][0]
			var first:Vector3=origin*Vector3(t[0],t[1],t[2])
			if first.y-walker.foot.y<.025 or first.y-walker.foot.y>walker.STEP+.002:continue
			var length:float=first.distance_to(walker.foot)
			if length<best:
				best=length
				pick=flight[1]
				winding=flight[0]=="arc"
		if pick.is_empty():return reject("no_flight",str(walker.foot))
		var points:=[]
		for p in pick:points.append(origin*Vector3(p[0],p[1],p[2]))
		var exit:=horizontal(points[-1]-points[-2]).normalized()
		if winding:
			exit=origin.basis.z*1.61
		# The first tread may be reached from the side in a narrow vestibule.
		if not await go(points[0],.07):return false
		for k in points.size():
			if not await stride(points[k]):return false
			if absf(walker.foot.y-points[k].y)>.07:return reject("tread",str(walker.foot," -> ",points[k]))
		if not await stride(points[-1]+exit*.46):return false
		if absf(walker.foot.y-points[-1].y)>.105:return reject("landing",str(walker.foot))
		visits.append(trace.size()-1)
	stage="return"
	var count:=trace.size()
	for k in range(count-2,-1,-1):
		if k<threshold:entered=false
		var dest:=trace[k]
		if not await stride(dest):return false
		if absf(walker.foot.y-dest.y)>.095:return reject("return_level",str(walker.foot," -> ",dest))
	if walker.foot.distance_to(trace[0])>.01:return reject("street_return")
	if visits.size()!=int(subject.storeys):return reject("floor_count")
	return true

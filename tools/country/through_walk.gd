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
		# Some downhill shortcuts cannot be retraced from the lower side.
		# For two-way approaches, prefer a lower step in planning only.
		if stage=="street" and subject.get("shallow",false) and absf(p.y-from.y)>.236:return null
		if absf(p.y-from.y)>walker.STEP+.002 or walker.barrier(p):return null
		from=p
	return from

func plan(goal:Vector3,tolerance:float):
	var start:Vector3=walker.foot
	if stage=="street" and (rural or subject.get("detour",false)) and horizontal(start-goal).length()>22.:
		var next=segment(start,start+horizontal(goal-start).normalized()*5.)
		if next!=null:return [next]
	var direct=segment(start,goal)
	if direct!=null and absf(direct.y-goal.y)<=tolerance:return [goal]
	return grid_route(start,goal,tolerance,.24,900)

func grid_route(start:Vector3,goal:Vector3,tolerance:float,step:float,budget:int):
	# A small local grid is sufficient for doors and landings. Permit
	# separate states above and below the same point on a staircase.
	var open:=[Vector3i.ZERO]
	var cost:={Vector3i.ZERO:0.}
	var pos:={Vector3i.ZERO:start}
	var via:={}
	var done:={}
	var score:={Vector3i.ZERO:0.}
	for i in budget:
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
				if step!=.24:
					to.y=at.y
					if pos.has(to) and absf(pos[to].y-here.y)<.04 and cost[to]<=cost[at]+horizontal(dst-here).length():continue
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
		else:
			places.entries.tick(game.cam.position,.025)
			var block=game.get_node_or_null("station/FirstBlock")
			if block:block._process(.025)
	return true

func go(goal:Vector3,tolerance:float):
	# Replan after each load so furniture streamed in near the door is real.
	var blocked_at:=Vector3.INF
	var detours:=0
	var hops:=120
	if stage=="street":hops+=ceili(horizontal(goal-walker.foot).length())
	for n in hops:
		var options=plan(goal,tolerance)
		# A long fence may require walking *away* from the entrance first.
		# In a room, a clear aisle can instead fall between two grid lines.
		# Keep the original street, gate, first tread and landing height.
		var extended:bool=options.is_empty()
		if extended and detours<4:
			detours+=1
			if stage=="street":
				options=grid_route(walker.foot,goal,tolerance,.55,2500)
				if options.is_empty() and subject.get("detour",false):
					# Narrow turn onto the stoop. Follow a denser lattice with the
					# same swept path, floor tolerance and collision capsule.
					options=grid_route(walker.foot,goal,tolerance,.155,6200)
			else:
				options=grid_route(walker.foot,goal,tolerance,.145,3800)
		if not options:return reject("path",str(walker.foot," -> ",obstacle(goal)))
		var marker:=reloaded
		for point in options:
			var d:=horizontal(point-walker.foot)
			if extended:
				# Recheck every edge against the live streamed collision.
				# A street detour must not reset to the direct line on reload.
				if focus_at.distance_to(walker.foot)>1.12:
					if not await load_near():return false
				if segment(walker.foot,point)==null:break
			elif d.length()>1.:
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
			if not extended and (d.length()>1. or marker!=reloaded):break
	return reject("budget",str(goal))

# Some streets are wider than the collision stream near radius.
# If the doorway has no path from here, first walk onto the public
# pavement and let the actual steps load. Keep the original start, goal,
# height checks, and every successful step for the reverse journey.
func approach_pavement(door:Vector3,inward:Vector3,goal:Vector3):
	if failure!="path" or horizontal(door-walker.foot).length()<=5.:
		return false
	var along:=inward.cross(Vector3.UP)
	for offset in [0.,-1.2,1.2]:
		var near:Vector3=door-inward*4.6+along*offset
		near.y=walker.foot.y
		near.y=walker.ground(near)
		if walker.barrier(near):continue
		failure=""
		detail=""
		if not await go(near,.32):
			if failure!="path":return false
			continue
		if not await load_near():return false
		return await go(goal,.32)
	return false

func visit():
	stage="street"
	if subject.gates.is_empty():return reject("unresolved_start")
	var gate=subject.gates[0][0]
	var road=subject.gates[0][1][0]
	var door:=Vector3(gate[0],gate[1],gate[2])
	var inward:=Vector3(gate[4],0.,-gate[3]).normalized()
	# Pass the floor basket on the bakery's right, still inside the clear opening.
	if subject.slug=="leaf" and subject.id=="17654":
		door+=Vector3(gate[3],0.,gate[4])*.15
	# Snow Lane 27: the washroom partition meets the doorway at +.10 m.
	# Follow the centre of the remaining .62 m on the shop side.
	if subject.slug=="snow" and subject.id=="4644":
		door-=Vector3(gate[3],0.,gate[4])*.21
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
		if rural and rural.streams.has(subject.id) and not rural.wanted.has(subject.id) and horizontal(street-door).length()>48.:
			# The destination is not streamed yet. Insist on the local
			# collision pages instead. The door must load before entry.
			ready=true
			for key in rural.wanted:
				if rural.wanted[key]<48. and not rural.active.has(key):
					ready=false
					break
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
	# Station 1936 is entered via ticket gate 16639, then its glass door.
	if subject.id=="1936" and subject.slug=="outland":
		var pivot:=Vector3(11747.772554923255,94.4,6597.666932769249)
		var pivot_right:=Vector3(-.9141329230900983,0.,-.4054146012698018)
		var assembly:=pivot+pivot_right*.78
		var face:=Vector3(pivot_right.z,0.,-pivot_right.x)
		if not await go(assembly-face*.28,.32):
			if not await approach_pavement(assembly,face,assembly-face*.28):return false
	if subject.id=="13290" and rural:
		var course:=horizontal(door-street)
		for via in range(1,1+floori((course.length()-10.)/30.)):
			var marker:Vector3=street+course.normalized()*30.*via
			marker.y=game.height_at(marker.x,marker.z)
			if not await go(marker,.32):return false
	# Station platforms are only reachable through the ticket hall.
	for pt in subject.get("waypoints",[]):
		if not await go(Vector3(pt[0],pt[1],pt[2]),.12):return false
	var apron:=.15 if subject.slug=="leaf" and subject.id=="17651" else .28
	if subject.slug=="leaf" and subject.id in ["17655","17654"]:
		# Stop on the public walk before approaching these two doorsteps.
		if not await go(door-inward*.52,.53):return false
	elif not await go(door-inward*apron,.32):
		if not await approach_pavement(door,inward,door-inward*apron):
			# An outside grid target may fall in the bevel or at the step
			# below the lintel. Reach the surveyed threshold itself.
			if failure!="path" or not subject.get("detour",false):return false
			detail=""
			failure=""
			if not await go(door,.19):return false
	if rural and not rural.active.has(subject.id):return reject("stream_wait",str(door))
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
	var mill_upper:bool=subject.slug=="wheat" and subject.id=="1999" and absf(door.y-floor_y-3.2)<.01
	if mill_upper:
		if absf(walker.foot.y-door.y)>.08:return reject("upper_entry")
		visits.append(trace.size()-1)
		var run=subject.flights[0][1]
		var t=run[-1]
		var top:Vector3=origin*Vector3(t[0],t[1],t[2]+.42)
		if not await go(top,.09):return false
		for i in range(run.size()-1,-1,-1):
			var p=run[i]
			var target:Vector3=origin*Vector3(p[0],p[1],p[2])
			if not await stride(target):return false
			if absf(walker.foot.y-target.y)>.07:return reject("descending",str(walker.foot," -> ",target))
		t=run[0]
		if not await stride(origin*Vector3(t[0],0.,t[2]+.46)):return false
		if absf(walker.foot.y-floor_y)>.075:return reject("ground_floor",str(walker.foot))
	elif absf(door.y-floor_y)>.08:
		var raised:=door+inward*maxf(.93,.36+ceilf(absf(floor_y-door.y)/.17)*.33)
		raised.y=floor_y
		if not await go(raised,.07):return false
	if absf(floor_y-walker.foot.y)>.19:return reject("entry_level")
	if subject.storeys==1:
		stage="inside"
		var usable:=false
		# A stall counter can occupy the first straight line. Find real
		# free aisle space on either side, at least 2.35 m into the shop.
		var aisles:=[0.,.65,-.65,1.35,-1.35,1.95,-1.95]
		# The side aisle runs behind the two dining tables.
		if subject.slug=="fogport" and subject.id=="19470":aisles.append(-2.62)
		if subject.slug=="oyster" and subject.id=="2143":aisles.push_front(2.60)
		if subject.slug=="viaduct" and subject.id=="16628":aisles.push_front(-.50)
		if subject.slug=="dongcha" and subject.id=="2484":
			# A 2.4 m-deep packing shed connects to its rear room only
			# through the surveyed internal door at u=-17.85, v=2.20.
			for uv in [Vector2(-17.85,1.24),Vector2(-17.85,2.88)]:
				if not await go(origin*Vector3(uv.x,0.,-uv.y),.10):return false
		for depth in [2.35,2.85,3.35]:
			for side in aisles:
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
	# Follow the clear side of the cutting tables up to the stair.
	if subject.slug=="star" and subject.id in ["19859","19988"]:
		var approach=[Vector2(-1.10,1.21),Vector2(-1.10,2.76)] if subject.id=="19859" else [Vector2(-1.39,1.41)]
		for wp in approach:
			if not await go(origin*Vector3(wp.x,0.,-wp.y),.10):return false
	for floor_index in range(visits.size(),int(subject.storeys)):
		stage="floor"+str(floor_index+1)
		# Follow the tested aisle between the two aquarium wings and the upper landing.
		if subject.slug=="star" and subject.id=="183" and floor_index==1:
			for q in [Vector3(-3.5,0.,-4.5),Vector3(-6.5,0.,-9.),Vector3(-8.8,0.,-21.),Vector3(.0,0.,-24.),Vector3(.0,0.,-26.2),Vector3(-6.,0.,-26.2)]:
				if not await go(origin*q,.10):return false
		if subject.slug=="star" and subject.id=="2412" and floor_index==2:
			for q in [Vector3(-5.55,3.2,-9.20),Vector3(-5.55,3.2,-7.65),Vector3(-3.775,3.2,-7.65)]:
				if not await go(origin*q,.10):return false
		if subject.slug=="oldcity" and subject.id=="2400" and floor_index==2:
			# The watchtower has its own ground-floor spiral. Backtrack the
			# first flight, then approach the tower on the ground floor.
			var prev_index=trace.size()
			for k in range(prev_index-2,threshold-1,-1):
				var dest:=trace[k]
				if not await stride(dest):return false
				if absf(walker.foot.y-dest.y)>.095:return reject("tower_return")
		var pick=[]
		var winding:=false
		var best:=INF
		for flight in subject.flights:
			if subject.slug=="oldcity" and subject.id=="2400" and (flight[0]=="arc")!=(floor_index==2):continue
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
		for p in pick:
			var tread:=Vector3(p[0],p[1],p[2])
			# Walk the outer part of the customs tower's last helix.
			if subject.slug=="fogport" and subject.id=="199" and floor_index==7 and winding:
				var hub:=Vector3(3.15,p[1],-12.95)
				tread=hub+(tread-hub)*(.72/.58)
			if winding and subject.slug=="oldcity" and subject.id in ["3343","5502"]:
				var turn:=Vector3(.46,p[1],-7.86 if subject.id=="5502" else -8.16)
				tread=turn+(tread-turn).normalized()*.545
			points.append(origin*tread)
		var exit:=horizontal(points[-1]-points[-2]).normalized()
		if winding:
			exit=origin.basis.z*1.61
		# The first tread may be reached from the side in a narrow vestibule.
		if not await go(points[0],.07):return false
		for k in points.size():
			if not await stride(points[k]):return false
			if absf(walker.foot.y-points[k].y)>.07:return reject("tread",str(walker.foot," -> ",points[k]))
		# Some wells discharge on the opposite side of the house. If the
		# usual return is another tread down, keep going along the helix.
		# Test the same run-out distance and never jump to the next deck.
		if winding:
			var ahead:=horizontal(points[-1]-points[-2]).normalized()
			for axis in [exit.normalized(),ahead,ahead.rotated(Vector3.UP,.52),ahead.rotated(Vector3.UP,-.52)]:
				var landing=segment(walker.foot,points[-1]+axis*(1.61*.46))
				if landing!=null and absf(landing.y-points[-1].y)<=.105:
					exit=axis*1.61
					break
		if subject.slug=="star" and subject.id=="2412" and floor_index==1:
			exit=origin.basis.x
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

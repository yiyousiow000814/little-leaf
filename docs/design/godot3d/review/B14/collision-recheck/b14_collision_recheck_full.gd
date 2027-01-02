extends SceneTree
# Full-game QA only. No production changes and no blocking proxies. Run once on base
# and once on the exact B14 candidate; the normal streamed props cell and the
# real Footpath.move registration are mandatory before interpreting any direct advance.
const IDS := [5431,5432,5433]
const CENTERS := [Vector3(25536.,12.3449,10495.),Vector3(25540.5,12.3686,10495.),Vector3(25545.,12.3776,10495.)]
const CANDIDATE_BANK := "res://terrain/places/b14_star_tables.bin"
const EXPECTED_BANK_SHA := "81b6c1dd223fe629677601354ab0afefc9d144bbee1fd80fd48e94422eec03e0"
const WALK_MASK := 1|8
const WALL_MASK := 1|8|16
var w
var places
var walk
var props_key := -1
var floor_key := -1
var marking_key := -1
var candidate := false
var failure_count := 0
var lifecycle_ticks := 0

func _initialize():
	run.call_deferred()

func die(reason: String):
	printerr("B14_FULL_FAIL ",reason)
	quit(2)

func has_cell(key:int) -> bool:
	return key>=0 and places.active.has(key) and is_instance_valid(places.active[key]) and not places.active[key].is_queued_for_deletion()

func cell_of(body: Node) -> int:
	for key in [props_key,floor_key,marking_key]:
		if has_cell(key):
			var parent: Node=places.active[key]
			if parent==body or parent.is_ancestor_of(body):
				return key
	return -1

func props_registered() -> bool:
	if not has_cell(props_key):
		return false
	for body in walk.attached.values():
		if is_instance_valid(body) and not body.is_queued_for_deletion() and cell_of(body)==props_key and (body.collision_layer&8)!=0:
			return true
	return false

func ray(point:Vector3,above:float,below:float,mask:int=0xffffffff) -> Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(point+Vector3.UP*above,point-Vector3.UP*below,mask)
	q.hit_back_faces=true
	return w.get_world_3d().direct_space_state.intersect_ray(q)

func physical_floor(at:Vector3) -> Dictionary:
	# The same ray interval, mask and upward-facing surface requirement as
	# Footpath.ground. At these Star sites no special fallback applies.
	var hit:=ray(at,.295,.62,WALK_MASK)
	if hit.is_empty() or absf(hit.normal.y)<=.48:
		return {}
	return hit

func blocker(at:Vector3) -> Dictionary:
	var q:=PhysicsShapeQueryParameters3D.new()
	q.shape=walk.probe.shape
	q.collision_mask=WALL_MASK
	q.transform=Transform3D(Basis.IDENTITY,at+Vector3.UP*.966)
	var hits:Array[Dictionary]=w.get_world_3d().direct_space_state.intersect_shape(q,64)
	for hit in hits:
		if cell_of(hit.collider)==props_key and (hit.collider.collision_layer&8)!=0:
			return {"cell":props_key,"layer":hit.collider.collision_layer,"path":str(hit.collider.get_path())}
	return {}

func native_registration(start:Vector3) -> bool:
	walk.foot=start
	walk.motion=Vector3.ZERO
	walk.remainder=Vector3.ZERO
	# This deterministic QA relocation starts on the known plaza, not in a
	# trapped-spawn recovery. Do NOT reset check_time or call refresh manually.
	walk.spawn_retry=0.
	w.cam.position=start+Vector3.UP*1.51
	for _i in range(9):
		# Exact production method, including its normal 0.3 s refresh timer.
		walk.move(.05,Vector3.ZERO)
		lifecycle_ticks+=1
		await physics_frame
		await physics_frame
		if props_registered() and not physical_floor(walk.foot).is_empty():
			var floor:=physical_floor(walk.foot)
			walk.foot.y=floor.position.y
			return true
	return false

func run_route(center:Vector3,axis:Vector3,sign:int,offset:float,side:int,expected_stop:bool) -> bool:
	var start:=center-axis*sign*1.65+axis.cross(Vector3.UP)*offset*side
	if not await native_registration(start):
		print("B14_ROUTE_NOT_REGISTERED ",start," props_active=",has_cell(props_key)," attached=",walk.attached.size())
		return false
	for k in range(66):
		var aim:=start+axis*sign*(k+1)*.05
		aim.y=walk.foot.y
		var support:=physical_floor(aim)
		if support.is_empty():
			print("B14_UNSUPPORTED_ROUTE ",center," ",axis," ",sign," ",k," ",aim)
			return false  # no DEM fallback can become a successful check
		if not walk.advance(aim-walk.foot):
			aim.y=support.position.y
			var hit:=blocker(aim)
			var ok:=expected_stop and not hit.is_empty()
			print("B14_ROUTE_STOP ",center," ",axis," ",sign," step=",k+1," valid_props_collision=",ok," blocker=",hit)
			return ok
	if expected_stop:
		print("B14_ROUTE_INVALID_THROUGH ",center," ",axis," ",sign)
		return false
	return true

func run():
	var args:=OS.get_cmdline_user_args()
	if args.is_empty() or args[0] not in ["original","candidate"]:
		die("usage: -- original|candidate [candidate-resource-pack.zip]")
		return
	candidate=args[0]=="candidate"
	if args.size()>1:
		if not FileAccess.file_exists(args[1]) or not ProjectSettings.load_resource_pack(args[1],true):
			die("missing or invalid resource pack")
			return
	if candidate:
		if not FileAccess.file_exists(CANDIDATE_BANK) or FileAccess.get_sha256(CANDIDATE_BANK)!=EXPECTED_BANK_SHA:
			die("candidate sparse bank missing or wrong SHA; do not test partially applied candidate")
			return
	elif FileAccess.file_exists(CANDIDATE_BANK):
		die("original control contains the candidate bank; use a clean base")
		return
	w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	# Preserve deterministic manual QA; unlike the previous test, native
	# Footpath.move is explicitly ticked so collider registration actually runs.
	w.set_process(false)
	w.sky.rate=0.
	w.sky.hour=15.
	root.get_node("Quality").use_preset("high",false)
	w.cam.fov=62.
	w.cam.near=.047
	walk=w.walk
	places=w.get_node_or_null("places")
	if not places or not places.districts.has("star"):
		die("normal world places stream unavailable")
		return
	var district_start:=int(places.districts["star"][1])
	props_key=district_start+671
	floor_key=district_start+380
	marking_key=district_start+381
	if props_key>=places.cells.size() or int(places.cells[props_key][1])!=2:
		die("Star fixture cell no longer matches pinned atlas")
		return
	for center in CENTERS:
		if not places.cells[props_key][0].has_point(center+Vector3.UP*.4):
			die("candidate location not contained in the actual existing Star fixture cell")
			return
	var safe_start:Vector3=CENTERS[1]+Vector3.RIGHT*1.65
	walk.enter(safe_start+Vector3.UP*1.7)
	walk.spawn_retry=0.
	# Real worker publication, not a fixed render-frame guess. The places
	# child keeps processing while only the world input callback is disabled.
	w.update_lod(true)
	var deadline:=Time.get_ticks_msec()+60000
	while not (has_cell(props_key) and has_cell(floor_key) and has_cell(marking_key)):
		if Time.get_ticks_msec()>deadline:
			die("normal requested positive Star cells did not finish streaming")
			return
		await process_frame
	print("B14_FULL_CELLS props=",props_key," floor=",floor_key," markings=",marking_key," kind=",places.cells[props_key][1]," props_active=",has_cell(props_key)," attached_before_native_move=",walk.attached.size())
	if not await native_registration(safe_start):
		die("actual normal Footpath.move failed to attach the streamed Props mesh and physical floor")
		return
	print("B14_FULL_NATIVE_REGISTRATION ticks=",lifecycle_ticks," attached=",walk.attached.size()," props_registered=",props_registered())
	var center_ok:=0
	var clear_ok:=0
	var rays_ok:=0
	for i in range(3):
		var center:Vector3=CENTERS[i]
		if not await native_registration(center+Vector3.RIGHT*1.65):
			die("could not register physical support at center approach")
			return
		var hit:=ray(center,2.,2.)
		var expected_y:=center.y+.806
		var hit_cell:=cell_of(hit.collider) if not hit.is_empty() else -1
		var ok_ray:bool=not hit.is_empty() and ((candidate and hit_cell==props_key and (hit.collider.collision_layer&8)!=0 and absf(hit.position.y-expected_y)<.03) or (not candidate and hit_cell in [floor_key,marking_key] and hit.position.y-center.y<.25))
		if ok_ray:rays_ok+=1
		print("B14_FULL_RAY ",IDS[i]," ",hit.position if not hit.is_empty()else "-"," cell=",hit_cell," layer=",hit.collider.collision_layer if not hit.is_empty()else 0," correct=",ok_ray)
		for axis in [Vector3.RIGHT,Vector3.BACK]:
			for sign in [-1,1]:
				if await run_route(center,axis,sign,0.,1,candidate):center_ok+=1
			for side in [-1,1]:
				for sign in [-1,1]:
					if await run_route(center,axis,sign,1.65,side,false):clear_ok+=1
	print("B14_FULL_RESULT mode=",args[0]," center_correct=",center_ok,"/12 clearance_correct=",clear_ok,"/24 rays_correct=",rays_ok,"/3 native_move_ticks=",lifecycle_ticks)
	if center_ok!=12 or clear_ok!=24 or rays_ok!=3:failure_count+=1
	walk.leave()
	w.queue_free()
	await process_frame
	quit(failure_count)

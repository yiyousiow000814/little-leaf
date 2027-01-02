extends RefCounted
## Free first-person inspection in world.tscn. All probes operate in the same
## world as the camera and the active stream, including across door thresholds.
const EYE := 1.51
const STEP := .295
const WALLS := 1 | 8 | 16
# A low-detail upload can split the far end of an approach stair into its
# own mesh. Keep the same lookahead for scenery cells and their meshes.
const APPROACH := 7.
var world
# Carry horizontal rounding error separately. Near the eastern towns one
# float step is almost 2 mm. A slow diagonal pan used to jump back and forth.
var remainder := Vector3.ZERO
var foot := Vector3.ZERO
var motion := Vector3.ZERO
var attached := {}
var check_time := 0.
var probe := PhysicsShapeQueryParameters3D.new()
var cast := PhysicsRayQueryParameters3D.new()
var enabled := false
var spawn_origin := Vector3.ZERO
var spawn_retry := 0.

func _init(scene):
	world = scene
	var body := CapsuleShape3D.new()
	body.radius = .185
	body.height = 1.27
	probe.shape = body
	probe.collision_mask = WALLS
	cast.collision_mask = 1 | 8
	cast.hit_back_faces = true

func enter(where: Vector3):
	enabled = true
	remainder=Vector3.ZERO
	foot = where - EYE * Vector3.UP
	motion = Vector3.ZERO
	world.manual = true
	world.cam.position = where
	world.cam.fov = 72.
	world.cam.near = .047
	world.update_lod(true)
	# Loading the page replaces the coarse DEM. Re-sample now so entering
	# walk mode above a raised garden doesn't strand the camera underground.
	var tree=world.get_node_or_null("elder")
	var deck=null
	if tree and tree.village:
		deck=tree.village.floor_near(foot)
	if deck==null and world.has_node("boats"):deck=world.get_node("boats").floor_near(foot)
	if deck==null:deck=preload("res://terrain/power/dam/main.gd").floor_near(foot)
	if deck==null and world.has_node("trainbridges"):deck=world.get_node("trainbridges").rescue.floor_near(foot)
	if deck==null and world.has_node("utilities/waste"):
		deck=world.get_node("utilities/waste").floor_near(foot)
	if deck!=null:
		foot.y=deck
	else:
		foot.y = world.height_at(foot.x,foot.z)
		foot.y = preload("res://terrain/places/lookout.gd").floor_at(world,foot,foot.y)
	spawn_origin = foot
	spawn_retry = 2.
	world.cam.position.y = foot.y+EYE
	check_time = 0.

var sitting=null
var seat_motion:=1.
var seat_start:=Transform3D.IDENTITY
var seat_goal:=Transform3D.IDENTITY

var seat_hint:Label

var passenger_height:=EYE/.93
var holding:WeakRef
var grip_local:=Vector3.ZERO
var stance_local:=Vector3.ZERO

func release_grip():
	holding=null
	grip_local=Vector3.ZERO
	stance_local=Vector3.ZERO

func toggle_grip():
	if holding:
		release_grip()
		return
	if sitting or seat_motion<1.:return
	for bus in world.get_tree().get_nodes_in_group("walkable_shuttles"):
		if not world.is_ancestor_of(bus) or bus.is_queued_for_deletion():continue
		var point=bus.grip_at(foot,passenger_height)
		if point==null:continue
		holding=weakref(bus)
		grip_local=point
		stance_local=bus.to_local(foot)
		motion=Vector3.ZERO
		remainder=Vector3.ZERO
		return

func update_seat_hint(available:bool,can_grip:=false):
	var drive_hint: String = world.driver.prompt() if enabled and world.get("driver") else ""
	if (not available and not can_grip and drive_hint.is_empty()) or seat_motion<1.:
		if is_instance_valid(seat_hint):seat_hint.hide()
		return
	if not is_instance_valid(seat_hint):
		var layer=CanvasLayer.new()
		layer.name="PassengerPrompt"
		world.add_child(layer)
		seat_hint=Label.new()
		seat_hint.mouse_filter=Control.MOUSE_FILTER_IGNORE
		seat_hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		seat_hint.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		seat_hint.add_theme_font_size_override("font_size",17)
		seat_hint.add_theme_color_override("font_color",Color("fff5d9"))
		var box=StyleBoxFlat.new()
		box.bg_color=Color("142f38e8")
		box.set_corner_radius_all(19)
		box.set_border_width_all(1)
		box.border_color=Color("cdb78cbd")
		seat_hint.add_theme_stylebox_override("normal",box)
		layer.add_child(seat_hint)
		seat_hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
		seat_hint.offset_left=-152.
		seat_hint.offset_right=152.
		seat_hint.offset_top=-82.
		seat_hint.offset_bottom=-44.
	var zh=TranslationServer.get_locale().begins_with("zh")
	var action=("起身" if zh else "Stand up") if sitting else ("坐下" if zh else "Sit down")
	var hints=PackedStringArray()
	if available:hints.append("F  ·  "+action)
	if can_grip:
		var grip_action="扶稳" if zh else "Hold on"
		if holding:
			var loop=grip_local.y>1.9
			if zh:grip_action="松开拉环" if loop else "松开扶杆"
			else:grip_action="Release strap" if loop else "Release pole"
		hints.append("H  ·  "+grip_action)
	if not drive_hint.is_empty(): hints.append(drive_hint)
	seat_hint.text="      ".join(hints)
	var width := maxf(152.,seat_hint.get_minimum_size().x*.5+16.)
	seat_hint.offset_left=-width
	seat_hint.offset_right=width
	seat_hint.show()

func seat_transition(goal:Transform3D):
	update_seat_hint(false)
	seat_start=world.cam.global_transform
	seat_goal=goal
	seat_motion=0.

func move_view(dt:float):
	if seat_motion>=1.:return false
	seat_motion=minf(1.,seat_motion+dt/.46)
	var t=smoothstep(0.,1.,seat_motion)
	var pose=seat_start.interpolate_with(seat_goal,t)
	# Keep the eye above the armrest until the passenger is over the cushion.
	pose.origin.y=lerpf(seat_start.origin.y,seat_goal.origin.y,
		smoothstep(.29,1.,seat_motion) if sitting else smoothstep(0.,.71,seat_motion))
	world.cam.global_transform=pose
	return true

# Keep the last safe point in the aisle for standing up. The seated camera
# never becomes a spawn point or a target for ground snapping.
func toggle_seat():
	if seat_motion<1.:return
	if sitting!=null:
		sitting=null
		seat_transition(Transform3D(world.cam.global_basis,foot+Vector3.UP*EYE))
		return
	for bus in world.get_tree().get_nodes_in_group("walkable_shuttles"):
		if not world.is_ancestor_of(bus) or bus.is_queued_for_deletion():continue
		var seat=bus.closest(foot)
		if seat==null:continue
		var eye=Vector3(seat[0],seat[1]+.774,seat[2]+.08*seat[3])
		var direction=Vector3(seat[4] if seat.size()>4 else 0.,-.1,seat[3])
		eye.x+=direction.x*.08
		release_grip()
		sitting=weakref(bus)
		motion=Vector3.ZERO
		remainder=Vector3.ZERO
		seat_transition(Transform3D(Basis.IDENTITY,bus.to_global(eye)).looking_at(bus.to_global(eye+direction)))
		return

func leave():
	release_grip()
	update_seat_hint(false)
	sitting=null
	seat_motion=1.
	if world.has_node("elder"):world.get_node("elder").clear_roots()
	enabled = false
	remainder=Vector3.ZERO
	for body in attached.values():
		if is_instance_valid(body):
			body.queue_free()
	attached.clear()

func _nearby(node, keep, furniture=false):
	if not node is MeshInstance3D or not node.mesh or node.is_in_group("world_entry_leaf") or node.is_in_group("loose_leaves"):
		return
	var box: AABB = node.global_transform * node.get_aabb()
	if not box.grow(6. if furniture else APPROACH).has_point(foot):
		return
	var key = node.get_instance_id()
	keep[key] = true
	if attached.has(key):
		return
	var shape = CollisionShape3D.new()
	if furniture and not node.get_meta("use_geometry",false):
		# A local oriented footprint also follows a moved piece of furniture.
		var bounds: AABB = node.mesh.get_meta("table_footprint",node.get_aabb())
		if box.size.y < .08:
			shape.free()
			return
		var volume := BoxShape3D.new()
		volume.size = bounds.size.max(Vector3.ONE*.012)
		shape.shape = volume
		shape.position = bounds.get_center()
	elif not node.has_meta("passenger_seats"):
		shape.shape = node.mesh.create_trimesh_shape()
		if not shape.shape:
			shape.free()
			return
		shape.shape.backface_collision = true
	var body:StaticBody3D
	if node.has_meta("passenger_seats"):
		body=preload("res://terrain/fleet/shuttle.gd").new()
	else:
		body=StaticBody3D.new()
	body.collision_layer = 16 if furniture else 8
	body.collision_mask = 0
	body.add_child(shape)
	node.add_child(body)
	attached[key] = body

func refresh():
	if world.has_node("elder"):world.get_node("elder").walk(foot)
	var keep := {}
	var places = world.get_node_or_null("places")
	if places:
		for k in places.active:
			if k<0 or not places.cells[k][0].grow(APPROACH).has_point(foot):
				continue
			if places.cells[k][1] == 3:
				continue
			for m in places.active[k].get_children():
				_nearby(m,keep)
	for shuttle in world.get_tree().get_nodes_in_group("snowgate_shuttles"):
		if world.is_ancestor_of(shuttle):_nearby(shuttle,keep)
	var survey=world.get_node_or_null("StationSurvey")
	if survey and survey.site:
		for part in survey.site.get_children():
			if part.name.begins_with("远看") or part.name.begins_with("碎石") or part.name.ends_with("瓦") or part.name.begins_with("花"):continue
			for m in part.find_children("*","MeshInstance3D",true,false):
				_nearby(m,keep)
	for district in ["cape", "outland", "outland_ground", "depots"]:
		var stream = world.get_node_or_null(district)
		if stream:
			for m in stream.active.values():
				_nearby(m,keep)
	for room in world.get_tree().get_nodes_in_group("world_interiors"):
		if not world.is_ancestor_of(room):
			continue
		for m in room.get_children():
			_nearby(m,keep,true)
	for key in attached.keys():
		if not keep.has(key):
			if is_instance_valid(attached[key]):
				attached[key].queue_free()
			attached.erase(key)

func ground(at: Vector3) -> float:
	cast.from = at + Vector3.UP * STEP
	cast.to = at - Vector3.UP * .62
	var result = world.get_world_3d().direct_space_state.intersect_ray(cast)
	if not result.is_empty() and abs(result.normal.y)>.48:
		return result.position.y
	# A07's ramp stops 23 cm before the rear landing. At its seam a centre
	# ray can hit the steep soil skirt. Check both sides of the capsule
	# footprint against the supplied walkable surfaces before using the DEM.
	var dir:=Vector3.ZERO
	if not result.is_empty() and result.collider.has_meta("mai_step_axis"):
		dir=result.collider.get_meta("mai_step_axis")
	elif result.is_empty() and absf(at.z-7101.86)<.15 and absf(at.y-70.1)<.07 and (absf(at.x-9313.5)<.55 or absf(at.x-9333.319)<.55):
		# B36 through lifts have a gap between the upper sill and the car.
		# Check under the capsule on either side, never override the doors.
		dir=Vector3.BACK
	elif result.is_empty() and absf(at.x-7278.59)<.55 and absf(at.z-8509.62)<.55:
		# A15: a narrow open seam separates the last tread and parking slab.
		var lot=world.get_node_or_null("entries/wheat/Stone11090")
		if lot:dir=lot.home.global_basis.x
	if not dir.is_zero_approx():
		var best:=-INF
		for offset in [-.155,.155]:
			cast.from=at+dir*offset+Vector3.UP*STEP
			cast.to=at+dir*offset-Vector3.UP*.62
			var support=world.get_world_3d().direct_space_state.intersect_ray(cast)
			if not support.is_empty() and support.normal.y>.48:best=maxf(best,support.position.y)
		if best> -INF:return best
	if at.x>7315. and at.x<7319. and at.z>8643. and at.z<8659.:
		var hill=world.get_node_or_null("entries/wheat/SlopeHomes")
		if hill:
			var sill:float=hill.sill_height(at)
			if absf(at.y-sill)<=STEP:return sill
	return world.height_at(at.x,at.z)

func barrier(at: Vector3) -> bool:
	probe.transform = Transform3D(Basis.IDENTITY,at+Vector3.UP*.966)
	return not world.get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty()

func advance(step:Vector3) -> bool:
	var dest := foot + step
	var y := ground(dest)
	if absf(y-foot.y) > STEP + .002:
		return false
	dest.y = y
	if barrier(dest):
		return false
	foot = dest
	return true

# The public landing at the cloud stair and the sloping village pavement
# are higher than the underlying DEM. At spawn only, identify the deck by
# door ID and verify an upward-facing physical surface at its surveyed height.
const Quay = preload("res://terrain/places/old_quay.gd")
const CRANE_WALKS := [Vector3(25688.4,19.8,12020.5), Vector3(25496.6,16.7,11611.5)]
const RAISED_APPROACH := {
	"cloud": ["16", 2.38, -.048],
	"dongcha": ["11285", 2.60, .12],
}

func raised_spawn() -> bool:
	var places = world.get_node_or_null("places")
	if not places:return false
	if preload("res://terrain/places/oldcity_ped.gd").raised(self,places):return true
	if preload("res://terrain/places/leaf_threshold.gd").on_boardwalk(self,places):return true
	# Both crane gatehouses are reached from the wall walk. A map spawn
	# starts on terrain underneath. Use only an actual streamed deck inside
	# the approach, never raise a walker beneath the arch during travel.
	for deck in CRANE_WALKS:
		var d:=Vector2(foot.x-deck.x,foot.z-deck.z)
		if d.x< -4. or d.x> -.45 or absf(d.y)>.9:continue
		if foot.y>=deck.y-.17 or foot.y<deck.y-4.:continue
		cast.from=Vector3(foot.x,deck.y+.11,foot.z)
		cast.to=cast.from-Vector3.UP*.22
		var hit=world.get_world_3d().direct_space_state.intersect_ray(cast)
		if hit.is_empty() or hit.normal.y<.94 or not places.is_ancestor_of(hit.collider):continue
		if barrier(hit.position):continue
		foot=hit.position
		world.cam.position=foot+EYE*Vector3.UP
		spawn_retry=0.
		return true
	# Port stonework is a separate walkable deck over the bathymetry.
	# Recover only from below, at spawn, on the streamed upward face.
	if Quay.contains(foot):
		cast.from=Vector3(foot.x,Quay.DECK+.045,foot.z)
		cast.to=cast.from-Vector3.UP*.09
		var top:=world.get_world_3d().direct_space_state.intersect_ray(cast) as Dictionary
		if not top.is_empty() and top.normal.y>.94 and places.is_ancestor_of(top.collider) and not barrier(top.position):
			foot=top.position
			world.cam.position=foot+EYE*Vector3.UP
			spawn_retry=0.
			return true
	for slug in RAISED_APPROACH:
		if not places.stoops.active.has(slug):continue
		var spec = RAISED_APPROACH[slug]
		for row in places.stoops.by_place[slug]:
			if row[0] != spec[0]:continue
			var d := Vector2(foot.x-row[1],foot.z-row[2]).rotated(-float(row[3]))
			if absf(d.x)>.42 or d.y < .18 or d.y>spec[1]:continue
			var expected := float(row[8])+float(spec[2])
			if expected-foot.y<.17:continue
			cast.from = Vector3(foot.x,expected+.14,foot.z)
			cast.to = cast.from-Vector3.UP*.26
			var h = world.get_world_3d().direct_space_state.intersect_ray(cast)
			if h.is_empty() or h.normal.y<.8:continue
			if not places.is_ancestor_of(h.collider) or barrier(h.position):continue
			foot=h.position
			world.cam.position=foot+EYE*Vector3.UP
			spawn_retry=0.
			return true
	return _mai_a16_raised_spawn()

# Maiqiu authored pavement may be well above the original DEM at map entry.
# Limit this spawn-only recovery to the actual mounted A16 surface and the
# measured 1.92 m local rise. Leave all normal step, ground and collision
# rules unchanged. Never skip an intervening body to find a higher deck.
const MAI_A16_SPAWN_RISE:=1.92

func _mai_a16_raised_spawn()->bool:
	if spawn_retry<=0.0 or motion.length_squared()>=.000001:return false
	if foot.x!=spawn_origin.x or foot.z!=spawn_origin.z:return false
	var batch=world.get_node_or_null("MaiBatch2")
	if not is_instance_valid(batch) or not batch.is_ready() or batch.runtime_fault:return false
	var pavement:Node3D=batch.pavement_scene
	if not is_instance_valid(pavement) or not pavement.is_inside_tree():return false
	var space:PhysicsDirectSpaceState3D=world.get_world_3d().direct_space_state
	var ray:=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*(MAI_A16_SPAWN_RISE+.005),foot+Vector3.UP*STEP,1|8)
	ray.hit_back_faces=true
	var hit:=space.intersect_ray(ray)
	if not _mai_a16_pavement_hit(hit,pavement):return false
	var candidate:Vector3=hit.position
	var rise:=candidate.y-foot.y
	if rise<=STEP or rise>MAI_A16_SPAWN_RISE:return false
	if barrier(candidate):return false
	# Verify all eight sides of the actual capsule's foot radius. A ray
	# landing near a deck edge cannot place the walker over a void.
	var capsule:=probe.shape as CapsuleShape3D
	if capsule==null:return false
	for n in 8:
		var angle:=TAU*float(n)/8.
		var at:=candidate+Vector3(cos(angle),0.,sin(angle))*capsule.radius
		ray.from=at+Vector3.UP*STEP
		ray.to=at-Vector3.UP*STEP
		var support:=space.intersect_ray(ray)
		if not _mai_a16_pavement_hit(support,pavement):return false
		if absf(support.position.y-candidate.y)>STEP:return false
	foot=candidate
	world.cam.position=foot+EYE*Vector3.UP
	spawn_retry=0.0
	return true

func _mai_a16_pavement_hit(hit:Dictionary,pavement:Node3D)->bool:
	if hit.is_empty() or hit.normal.y<.74:return false
	var body:=hit.collider as StaticBody3D
	return is_instance_valid(body) and pavement.is_ancestor_of(body) and (body.collision_layer&(1|8))!=0

# Entering from the map starts on the DEM before porches are streamed.
# Recover only a trapped spawn, never climb through a door during movement.
func settle_spawn(dt: float):
	if spawn_retry <= 0.:return
	spawn_retry -= dt
	if foot.distance_squared_to(spawn_origin) > .04:
		spawn_retry = 0.
		return
	if motion.length_squared()<.000001 and raised_spawn():return
	if not barrier(foot):return
	# Look for the first load-bearing top above the obstructed ground.
	# Exclude furniture, roofs and wall faces. Require full head clearance.
	for k in range(1,9):
		cast.from = foot + Vector3.UP*(.23*k)
		cast.to = foot + Vector3.UP*(.23*k-.24)
		var hit = world.get_world_3d().direct_space_state.intersect_ray(cast)
		if hit.is_empty() or hit.normal.y < .74:continue
		var candidate:Vector3 = hit.position
		if candidate.y <= foot.y or barrier(candidate):continue
		foot = candidate
		world.cam.position = foot + EYE*Vector3.UP
		spawn_retry = 0.
		return

func move_step(stride:Vector3):
	var sum_step:=stride+remainder
	var from:=foot
	if advance(sum_step):
		remainder=sum_step-horizontal_change(from)
		return
	# Each axis still needs to pass the original collision test. Do not
	# accumulate unconsumed travel against a railing or a closed door.
	remainder=Vector3.ZERO
	if advance(Vector3(sum_step.x,0.,0.)):
		remainder.x=sum_step.x-(foot.x-from.x)
	if advance(Vector3(0.,0.,sum_step.z)):
		remainder.z=sum_step.z-(foot.z-from.z)

func horizontal_change(from:Vector3)->Vector3:
	return Vector3(foot.x-from.x,0.,foot.z-from.z)

func move(delta:float, input:Vector3):
	check_time -= delta
	if check_time<=0.:
		check_time = .3
		refresh()
	var dt := minf(delta,.08)
	var available=false
	var can_grip=false
	if holding:
		var bus=holding.get_ref()
		if not bus or bus.is_queued_for_deletion() or not input.is_zero_approx():
			release_grip()
		else:
			foot=bus.to_global(stance_local)
			world.cam.position=foot+Vector3.UP*EYE
	for bus in world.get_tree().get_nodes_in_group("walkable_shuttles"):
		if world.is_ancestor_of(bus) and not bus.is_queued_for_deletion():
			bus.approach(world.cam.global_position if sitting!=null else foot,dt)
			if sitting==null:
				if bus.closest(foot)!=null:available=true
				if holding or bus.grip_at(foot,passenger_height)!=null:can_grip=true
	update_seat_hint(available or (sitting!=null and sitting.get_ref()!=null),can_grip)
	if holding:
		world.update_lod()
		return
	if move_view(dt):
		world.update_lod()
		return
	if sitting!=null:
		if sitting.get_ref():
			world.update_lod()
			return
		sitting=null
		world.cam.position=foot+Vector3.UP*EYE
	settle_spawn(dt)
	motion = motion.move_toward(input,dt*6.3)
	for cab in world.get_tree().get_nodes_in_group("station_cars"):
		if cab.ride(self,dt):
			remainder=Vector3.ZERO
			motion=Vector3.ZERO
			world.cam.position=foot+Vector3.UP*EYE
			world.update_lod()
			return
	var stride := motion*dt
	var tree=world.get_node_or_null("elder")
	if tree and tree.gates:stride*=tree.gates.speed_scale
	var parts := maxi(1,ceili(stride.length()/.053))
	stride /= float(parts)
	if motion.length_squared()>.000001:
		for j in parts:
			move_step(stride)
	else:
		var floor_y := ground(foot)
		if absf(floor_y-foot.y)<STEP:foot.y=floor_y
	var stairs = world.get_node_or_null("outland_ground")
	var eye_floor: float = stairs.stride_height(foot) if stairs else foot.y
	var y := lerpf(world.cam.position.y,eye_floor+EYE,1.-exp(-13.*dt))
	world.cam.position=Vector3(foot.x,y,foot.z)
	world.update_lod()

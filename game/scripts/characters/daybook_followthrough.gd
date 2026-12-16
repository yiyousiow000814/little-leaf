extends RefCounted
## The same shared body slot continues on the real route. Cosmetic ownership
## never creates an action, changes a heading, or delays the next customer.
const Walk = preload("res://assets/characters/actions/walk.res")
const Fox = preload("res://assets/characters/skins/fox_guest/walk.res")
var roles := {}
var pool := {}
var _body: AnimationLibrary
var _brush: AnimationLibrary

func joined(checkout: AnimationLibrary, tail: bool) -> AnimationLibrary:
	var lib = _brush if tail else _body
	if lib != null:return lib
	lib=AnimationLibrary.new()
	for source in [checkout,Fox if tail else Walk]:
		for name in source.get_animation_list():
			if lib.add_animation(name,source.get_animation(name))!=OK:return null
	if tail:_brush=lib
	else:_body=lib
	return lib

func clear(player):
	for role in roles.values():
		player._retire(role)
		if not is_same(player.cache.get(role.fit),role):role.anchor.queue_free()
	for fits in pool.values():
		for role in fits:role.anchor.queue_free()
	roles.clear()
	pool.clear()

func _release(player,tag):
	var role=roles[tag]
	roles.erase(tag)
	player._retire(role)
	if not is_same(player.cache.get(role.fit),role):
		var spare=pool.get_or_add(role.fit,[])
		# Do not accumulate costumes from departed guests.
		if spare.is_empty():spare.append(role)
		else:role.anchor.queue_free()

# Blend the articulated body, root sway and garment/tail channels together.
# Only a few entry/exit ticks sample two actions. No extra frame cache is kept.
func _pose(role):
	var bones=[]
	var skin=[]
	for i in role.sk.get_bone_count():bones.append(role.sk.get_bone_pose(i))
	for part in role.sk.get_children():
		if not part is MeshInstance3D:continue
		for i in part.get_blend_shape_count():skin.append([part,i,part.get_blend_shape_value(i)])
	return {"bones":bones,"root":role.sk.get_parent().transform,"skin":skin}

func _blend(role,previous,weight:float):
	var sk=role.sk
	var rig=sk.get_parent()
	rig.transform=previous.root.interpolate_with(rig.transform,weight)
	for i in sk.get_bone_count():
		sk.set_bone_pose(i,previous.bones[i].interpolate_with(sk.get_bone_pose(i),weight))
	for channel in previous.skin:
		var mesh=channel[0]
		var i=channel[1]
		mesh.set_blend_shape_value(i,lerpf(channel[2],mesh.get_blend_shape_value(i),weight))

func _remember(role,at:float,transition:bool):
	role.flow={"start":at,"last":at,"pose":_pose(role) if transition else {},
		"rise":role.elevation,"gait":false,"yaw":role.anchor.basis.get_euler().y}
	roles[role.tag]=role

func hand_over(player,role):
	if role.idx<0 or roles.has(role.tag):return
	_remember(role,player.g.animation_time,true)

func checkout(player,fit,tag):
	if roles.has(tag):
		var x=roles[tag]
		if x.fit!=fit:
			_release(player,tag)
			return null
		roles.erase(tag)
		x.anchor.basis=player.pose(x.info.registration).basis
		x.elevation=x.info.registration[1][3]
		x.erase("flow")
		return x
	var x=player.cache.get(fit)
	if x==null:return null
	if x.idx>=0:
		var reserve=pool.get_or_add(fit,[])
		x=reserve.pop_back() if not reserve.is_empty() else player.make_entry(fit)
		if x==null or not player._register(x):return null
	if not player._reserve(x,tag):
		if not is_same(player.cache[fit],x):x.anchor.queue_free()
		return null
	return x

func _move(player,actor,role,id,staff:bool):
	# The loaded model may hold a JSON float ID. Match the artist motion key exactly.
	var key=role.tag if staff else "guest_%s"%actor.id
	var now:float=player.g.animation_time
	var motion=player.v.motion.sample(key)
	var state=role.flow
	var seconds=maxf(0.,now-state.last)
	var t=maxf(0.,now-state.start)
	var weight=1. if state.pose.is_empty() else smoothstep(0.,.13,t)
	var moving=not staff and motion.speed>.015 and actor.phase in ["checkout_walk","leaving"]
	var sample_at=fposmod(motion.phase,1.) if moving else 0.
	if not role.actor.sample(&"walk" if moving else &"turn_rest",sample_at,false):return false
	var aim=motion.heading if moving else actor.get("heading",Vector2.ZERO)
	if staff:aim=player.origin-actor.pos
	if aim.length_squared()>.001:
		var desired=atan2(aim.x,aim.y)
		state.yaw=lerp_angle(state.yaw,desired,1.-exp(-seconds*21.)) if state.last>state.start or not state.pose.is_empty() else desired
	# Anticipate the counter only on the last step toward its actual service
	# cell. The cashier and the queue continue to run on the gameplay clock.
	var approach=0.
	if moving and actor.phase=="checkout_walk":
		var m=player.g.model
		var at=m.workface_cell(m.get_item(player.number))
		if actor.checkout_cell==at:
			var distance=player.g.Checkout.point(actor).distance_to(m.cell_center(at))
			approach=1.-smoothstep(0.,.32,distance)
			if approach>0.:
				if not state.has("entry"):state.entry=state.yaw
				var contact=player.pose(role.info.registration).basis
				state.yaw=lerp_angle(state.entry,contact.get_euler().y,approach)
				var stride=_pose(role)
				if not role.actor.sample(role.key,0.,false):return false
				_blend(role,stride,approach)
			else:state.erase("entry")
	role.anchor.basis=Basis(Vector3.UP,state.yaw)
	var sk=role.sk
	if not moving:
		# Torso and head breathe around the authored rest. Both feet retain their support.
		var u=now*2.28+id*.67
		var chest=sk.get_bone_pose(1)
		chest.origin.y+=.17*sin(u)
		sk.set_bone_pose(1,chest)
		sk.set_bone_pose_rotation(2,sk.get_bone_pose_rotation(2)*Quaternion(Vector3.RIGHT,.012*sin(u-.3)))
	if weight<1.:_blend(role,state.pose,weight)
	else:state.pose.clear()
	sk.force_update_all_bone_transforms()
	state.last=now
	state.gait=moving
	role.elevation=lerpf(state.rise,role.info.registration[1][3]*approach,weight)
	var pos=actor.pos if staff else player.g.Checkout.point(actor)
	var d=player.v._render_position(key,pos)-player.origin
	var unit=39.*sqrt(2.)
	role.offset=Vector3(d.x*unit,role.elevation,d.y*unit)
	role.delta=d
	role.anchor.visible=true
	return true

func _live(player,id:int,staff:bool,actor):
	var label=("staff_" if staff else "guest_")+str(id)
	if not roles.has(label):
		# Never reacquire a partial pair after the host refused this ticket.
		if not player.rejected.is_empty():return false
		if not staff and actor.phase=="leaving":return false
		var fit=player.outfit(actor,id,staff)
		if not player.cache.has(fit):return false
		var x=checkout(player,fit,label)
		if x==null:return false
		if not staff and not x.garment.wear(id%4):
			player._retire(x)
			return false
		_remember(x,player.g.animation_time,false)
	var role=roles[label]
	if role.fit!=player.outfit(actor,id,staff) or not _move(player,actor,role,id,staff):
		_release(player,label)
		return false
	return true

func update(player):
	var g=player.g
	var left={}
	var till=g.model.get_item(player.number)
	if not g.editing and not g.save_recovery_blocked and not g.compact_ui.hud._reduced_motion_requested() and till.get("kind")=="register" and int(till.rot)==player.turn:
		player.origin=Vector2(till.x+.5,till.z+.5)
		var c=g.staff_states[player.slot]
		if not player.active.has("clerk") and c.role=="cashier" and c.on_duty and c.job_kind=="" and c.art_action=="standby" and c.idle_home_id==player.number and not g.model.layout_held("staff",player.slot):
			if _live(player,player.slot,true,c):left["staff_%s"%player.slot]=true
		for h in g.model.visual_customers():
			if h.phase not in ["checkout_wait","checkout_walk","leaving"] or int(h.checkout_register_id)!=player.number or h.settlement_mode!="register":continue
			if h.phase=="leaving" and (not h.paid or h.departure_blocked):continue
			if g.model.layout_held("guests",int(h.id)) or (player.active.has("guest") and player.active.guest.id==int(h.id)):continue
			if _live(player,int(h.id),false,h):left["guest_%s"%int(h.id)]=true
	for label in roles.keys():
		if not left.has(label):_release(player,label)
	if not roles.is_empty():player.refresh.call()

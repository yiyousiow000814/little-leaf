extends RefCounted
const CastMotion=preload("res://scripts/rendering/cast_motion.gd")
const DiningPose=preload("res://scripts/rendering/dining_pose.gd")
const Timing=preload("res://scripts/rendering/drink_timing.gd")
const Rig=preload("res://scripts/rendering/cast_rig.gd")
const CYCLE_CELLS=24.0*1.82013*Rig.CHARACTER_SCALE/(39.0*sqrt(2.0))
# The native right foot is planted as the left swings forward out of the stance.
const LEAD_FRAME := 10.55
const LOWER_JOINTS := ["Lower","Thigh.L","Calf.L","Foot.L","Thigh.R","Calf.R","Foot.R"]
var gait={}
# Each seated customer used to scan the whole street and crew for reactions.
var reacting:Array=[]
var reaction_frame:=-1
var neutral:Dictionary={}

var rigs={}
var stove_hands={}
# At most two normal-size views per guest species and one per staff role.
# The cafe owns every viewport, including the inactive ones.
var idle_rigs={}
var models:Array[Rig.Model]=[]
var clips={}
var steps={}
var tail=[]
const CREW := "res://assets/furniture/kitchen/crew/"

func _init(prepare_models:=true):
	if prepare_models:models=Rig.build_models()
	var data=JSON.parse_string(FileAccess.get_file_as_string(CREW+"service.json"))
	data.merge(JSON.parse_string(FileAccess.get_file_as_string(CREW+"chair.json")))
	var walk=JSON.parse_string(FileAccess.get_file_as_string(CREW+"fox-walk.json"))
	data.walk=[]
	for f in walk.clips[0].frames:
		var joints={}
		for i in walk.names.size():joints[walk.names[i]]=f.bones[i]
		data.walk.append([0,joints])
		tail.append(f.morphs["Skeleton3D/Brush"])
	data.react=[]
	for i in 14:data.react.append(data["react%d"%i][0])
	for name in data:
		clips[name]=[]
		for row in data[name]:
			if row.size()==3:
				if not steps.has(name):steps[name]=[]
				steps[name].append(Vector2(row[2][0],row[2][1]))
			var joints={}
			for key in row[1]:
				var v=row[1][key]
				joints[key]=Transform3D(Basis(Quaternion(v[3],v[4],v[5],v[6]).normalized()),Vector3(v[0],v[1],v[2]))
			clips[name].append([row[0],joints])

	# Use the original interpolation even at zero to preserve its exact basis.
	for key in ["idle0"]:
		neutral[key]=_sample(key,0.0)

func acquire(parent,id:int,role:String):
	var kind=Rig.species(id,role)
	var bin=idle_rigs.get(role+":"+Rig.SPECIES[kind])
	if bin!=null and not bin.is_empty():
		bin.back().reuse(id,role,models[kind])
		return bin.pop_back()
	var rig=Rig.new()
	if not rig.setup(parent,id,role,models):return null
	return rig

func pool_release(rig):
	var key=rig.pool_key
	var limit=2 if key.begins_with("guest:") else 1
	var bin=idle_rigs.get(key,[])
	if key=="" or bin.size()>=limit or rig.view.size.x>Rig.BASE_SIZE or (rig.overlay and rig.overlay.size.x>Rig.BASE_SIZE):
		rig.view.queue_free()
		return
	rig.view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	if rig.overlay:rig.overlay.render_target_update_mode=SubViewport.UPDATE_DISABLED
	bin.append(rig)
	idle_rigs[key]=bin

func seat_position(rising:bool,weight:float)->Vector2:
	var path=steps["riseL" if rising else "sitL"]
	var t=weight*(path.size()-1)
	var i=floori(t)
	return path[i].lerp(path[mini(i+1,path.size()-1)],t-i)

func retire_departed():
	stove_hands.clear()
	var frame=Engine.get_process_frames()
	for key in gait.keys():
		if frame-gait[key].frame>120:gait.erase(key)
	for key in rigs.keys():
		if Engine.get_frames_drawn()-rigs[key].last_seen>120:
			pool_release(rigs[key])
			rigs.erase(key)

func travel(key,at:Vector2,backward:=false):
	var state=gait.get(key,{"last":at,"cycle":0.0})
	var frame=Engine.get_process_frames()
	if state.get("frame",-1)==frame:return state
	state.frame=frame
	var distance=at.distance_to(state.last)
	state.moving=distance>.00001 and distance<1
	state.cycle=fposmod(state.cycle+(-distance if backward else distance)/CYCLE_CELLS,1.0) if distance<1 else 0.0
	state.last=at
	gait[key]=state
	return state

func walker(a,row,position,heading):
	var state=travel(row.motion_key,position)
	draw(a,row,"walking" if state.moving else "idle",0,heading,false,{},"none")

func update(key,staff,at:Vector2,_heading:Vector2,delta:float):
	reaction_frame=-1
	var retreat=staff.art_action=="serving" and staff.get("art_service_kind")=="meal" and staff.art_phase>.72
	var state=travel(key,at,retreat)
	if staff.art_action=="collecting_drink":
		state.cycle=LEAD_FRAME/24.0
	if staff.art_action=="serving" and staff.art_service_kind=="drink":
		state.guest=staff.job_guest_id
		state.token=staff.job_token
		state.reaction=maxf(0,staff.art_phase*Timing.SERVE-Timing.CAST)
	elif state.has("reaction"):
		state.reaction+=delta
		if state.reaction>1.65:state.erase("reaction")
	gait[key]=state

func _sample(name:String,t:float,loop=false):
	var clip=clips[name]
	var lo=floori(t)
	var hi=(lo+1)%clip.size() if loop else mini(lo+1,clip.size()-1)
	var mix=t-lo
	var bones={}
	for key in clip[lo][1]:
		bones[key]=clip[lo][1][key].interpolate_with(clip[hi][1][key],mix)
	return [lerp_angle(clip[lo][0],clip[hi][0],mix),bones]

# The original turn contains three travelling steps. Reuse its rest and
# tray poses, but keep the gaze in station space as the torso catches up.
func _pickup_turn(sample, t:float, shapes:Array):
	var wait_pose=clips.take0[13]
	var ready=clips.take0[34]
	var joints=sample[1]
	if t>=13.0 and t<34.0:
		var turn=smoothstep(17.0,30.0,t)
		sample[0]=lerp_angle(wait_pose[0],ready[0],turn)
		var chest:Transform3D=wait_pose[1].Root*wait_pose[1].Body
		var target:Transform3D=ready[1].Root*ready[1].Body
		chest=chest.interpolate_with(target,smoothstep(17.5,31.0,t))
		# One small weight transfer, without the gait's alternating knee dips.
		var shift=sin(PI*turn)
		chest.origin+=Vector3(.46,-.19,.16)*shift
		chest.basis=Basis(Vector3.FORWARD,.024*shift)*chest.basis
		joints.Body=joints.Root.affine_inverse()*chest
		for side in ["L","R"]:
			var reach=smoothstep(21.0,33.0,t) if side=="L" else smoothstep(18.0,32.0,t)
			for part in ["Upper.","Fore.","Paw."]:
				var key=part+side
				joints[key]=wait_pose[1][key].interpolate_with(ready[1][key],reach)
	if t>=13.0 and t<40.0:
		var start_look:Basis=Basis(Vector3.UP,wait_pose[0])*(wait_pose[1].Root*wait_pose[1].Body*wait_pose[1].Head).basis
		var glance=Basis(Vector3.UP,deg_to_rad(-3.0))*start_look*Basis(Vector3.RIGHT,deg_to_rad(5.0))
		var follow=Basis(Vector3.UP,deg_to_rad(55.0))*glance
		var finish=clips.take0[40]
		var cup_look:Basis=Basis(Vector3.UP,finish[0])*(finish[1].Root*finish[1].Body*finish[1].Head).basis
		var gaze=start_look.slerp(glance,smoothstep(16.25,17.0,t))
		gaze=gaze.slerp(follow,smoothstep(18.0,33.0,t))
		gaze=gaze.slerp(cup_look,smoothstep(33.0,40.0,t))
		var trunk:Basis=Basis(Vector3.UP,sample[0])*(joints.Root*joints.Body).basis
		var head:Transform3D=joints.Head
		head.basis=trunk.inverse()*gaze
		joints.Head=head
	# Let the brush trail the turn once, then meet the native first stride.
	var trail=smoothstep(18.0,25.0,t)-smoothstep(25.0,35.0,t)
	for i in 14:
		var first=lerpf(tail[10][i],tail[11][i],LEAD_FRAME-10.0)
		shapes.append(lerpf(tail[4][i]*.42*trail,first,smoothstep(44.0,49.0,t)))

# Preserve the new torso pose while anchoring the legs in station space.
func _plant(sample, t:float, relative_yaw:float):
	var stance=clips.take0[28]
	var joints=sample[1]
	var chest:Transform3D=joints.Root*joints.Body
	var start=_sample("carry0",LEAD_FRAME,true)[1]
	var lead=smoothstep(44.0,49.0,t)
	var fixed_root:Transform3D=Transform3D(Basis(Vector3.UP,stance[0]-relative_yaw),Vector3.ZERO)*stance[1].Root
	joints.Root=fixed_root.interpolate_with(start.Root,lead)
	joints.Body=joints.Root.affine_inverse()*chest
	for bone in LOWER_JOINTS:
		joints[bone]=stance[1][bone].interpolate_with(start[bone],lead)

static func rest_paws(joints:Dictionary,blend:float,lean:=0.0,scoop:=0.0,withdraw:=0.0,alternating:=Vector2.ZERO):
	# Retarget the Blender resting wrists to the 27px workplane after docking.
	var body:Transform3D=joints.Body
	body.basis=body.basis.slerp(Basis(Vector3.RIGHT,.094+lean),blend)
	joints.Body=body
	var chest:Transform3D=joints.Root*body
	var mouth:Transform3D=chest*joints.Head
	for side in ["L","R"]:
		var sign_x=1 if side=="L" else -1
		var key="Upper."+side
		var upper:Transform3D=joints[key]
		var reach=alternating.x if side=="L" else alternating.y
		upper.origin.z+=1.78*blend+4.5*reach
		joints[key]=upper
		var target=Vector3(sign_x*10.35, .635*39*sqrt(2.0)/Rig.CHARACTER_SCALE, (.394+.007*sign_x)*39*sqrt(2.0)/Rig.CHARACTER_SCALE)
		# Follow the near corner of the mouth as the head turns. The IK solver
		# clamps the wrist when the target passes beyond the authored arm span.
		var mouth_point=mouth*Vector3(sign_x*4.2,9.0,16.5)
		target=target.lerp(mouth_point,clampf(scoop+reach,0.0,1.0))
		target.z-=4.0*withdraw
		CastMotion.arm(joints,side,chest.affine_inverse()*target,blend)

static func eat(joints:Dictionary,actor,rest:float,reduced:bool):
	# Alternate continuously. One paw advances while the other withdraws.
	var clock=DiningPose.meal_clock(actor.elapsed/maxf(.01,actor.duration))
	var focus=smoothstep(0,.3,clock)-smoothstep(DiningPose.MOUTHFULS-.3,DiningPose.MOUTHFULS,clock)
	var depth=.35 if reduced else .96
	# The paw cadence is quicker than the food depletion clock.
	# Vary the pace smoothly without resetting the alternating hands.
	var offset=float(actor.get("id",0))*2.4
	var hand_clock=clock*3.30+.19*sin(clock*2.13+offset)+.062*sin(clock*5.17+offset)
	var wave=sin(TAU*hand_clock)
	var left=depth*maxf(0.0,wave)*focus
	var right=depth*maxf(0.0,-wave)*focus
	var head_turn=.18*wave*focus
	var head:Transform3D=joints.Head
	head.basis=head.basis.slerp(Basis(Vector3.UP,head_turn)*Basis(Vector3.RIGHT,.30),focus*rest)
	joints.Head=head
	rest_paws(joints,rest,.025*focus,0.0,0.0,Vector2(left,right))

static func release_paws(progress:float)->float:
	return 1.0-smoothstep(.035,.19,progress)

# Shoe targets in chair space. The outer leg clears the seat first.
# Keep the supporting ankle fixed through the turn into the walking clip.
func _exit_step(j,pose,p:float,facing:float):
	var sign_x=1.0 if pose.chair_side=="L" else -1.0
	var turn=Basis(Vector3.UP,pose.exit_base-facing)
	var scale=39*sqrt(2.0)/Rig.CHARACTER_SCALE
	var stance=clips.riseR[-1][1]
	for side in ["L","R"]:
		var lead=side==pose.chair_side
		var step=smoothstep(.20,.305,p) if lead else smoothstep(.32,.47,p)
		var blend=smoothstep(.47,.68,p) if lead else smoothstep(.65,.71,p)
		# As the chair moves back, draw the heels in one at a time.
		var brace=smoothstep(.09,.20,p) if lead else smoothstep(0,.09,p)
		var start=Vector3(.139 if side=="L" else -.139,0,.341+.15*(1.0-brace))
		var end=Vector3(sign_x*.441,0,.041) if lead else Vector3(sign_x*.478,0,.268)
		var ankle=turn*((start.lerp(end,step)-pose.exit_offset)*scale)
		ankle.y=5.07+1.25*sin(PI*brace)+2.85*sin(PI*step)
		var hip:Transform3D=j.Root*j["Thigh."+side]
		var foot:Transform3D=hip*j["Calf."+side]*j["Foot."+side]
		var flat:Basis=(stance.Root*stance["Thigh."+side]*stance["Calf."+side]*stance["Foot."+side]).basis
		var toe=turn*Basis(Vector3.UP,sign_x*step*(.88 if lead else 1.55))
		var target=ankle.lerp(foot.origin,blend)
		var sole=(toe*flat).slerp(foot.basis,blend)
		Rig._solve_foot(j,side,j.Root.basis.inverse()*(target-hip.origin),j.Root.basis.inverse()*sole,Vector3.BACK)

static func broom_contact(delta:Vector2,facing:float,progress:float)->Vector3:
	var floor_point=Vector3(delta.x,0,delta.y)*(39.0*sqrt(2.0))
	var stroke=19.0*(1.0-smoothstep(.28,.96,progress))
	return floor_point-Basis(Vector3.UP,facing).x*stroke

func draw(a,e,action,progress,heading,seated,pose,payload):
	var actor=e.entry
	var guest=e.type!="staff"
	var key=e.motion_key
	var id=int(e.get("index",actor.get("id",0)))
	var role="guest" if guest else actor.role
	var state=gait.get(key,{"cycle":0.0,"moving":false})
	var yaw=atan2(heading.x,heading.y)
	var name="idle0"
	var t=0.0
	var filled=false
	var twist=0.0
	var size=0.0
	var table_time=-1.0
	var shapes=[]
	var rising=seated and actor.get("dismounting",false)
	if rising and pose.seat_mix<=.01:
		name="walk" if state.moving else "idle0"
		seated=false
	elif seated:
		name=("rise" if rising else "sit")+pose.get("chair_side","L")
		if pose.seat_mix>=.999:name="tuck"
		t=(pose.get("chair_slide",0.0) if name=="tuck" else pose.seat_mix)*(clips[name].size()-1)
		if reaction_frame!=Engine.get_process_frames():
			reacting.clear()
			for candidate in gait.values():
				if candidate.has("reaction"):reacting.append(candidate)
			reaction_frame=Engine.get_process_frames()
		for worker in reacting:
			if worker.has("reaction") and worker.guest==actor.id and worker.token==a.game.service_guests.get(actor.id,{}).get("token"):
				name="react"
				t=minf(worker.reaction*9,13)
	elif guest:
		if state.moving:name="walk"
	else:
		if action=="walking" or action.begins_with("carrying_"):name="walk"
		var approach=action in ["collecting","dropping_dishes"] or (action in ["collecting_plate","serving"] and actor.get("art_service_kind")=="meal")
		if approach and state.moving and progress<.48:
			name="walk"
		if action=="serving" and progress>=.99999 and rigs.has(key) and rigs[key].last_clip=="serve0":
			name="serve0"
			t=19.0
			yaw=rigs[e.motion_key].angle
			yaw-=_sample(name,t)[0]
			table_time=Timing.SERVE
		elif actor.get("art_service_kind")=="drink" and action in ["preparing_drink","collecting_drink","carrying_drink","serving"] and a.game.service_guests.has(actor.job_guest_id):
			var order=a.game.service_guests.get(actor.job_guest_id,{})
			filled=order.drink_owner=="staff" and order.drink_staff_index==e.index
			if action in ["preparing_drink","collecting_drink"]:
				name="take0"
				yaw=-a._presentation_item(actor.art_target_id).rot*PI/2
				if action=="preparing_drink":
					var sec=progress*Timing.PREP
					if sec<Timing.PRESS:t=6*sec/Timing.PRESS
					elif sec<.48:t=6+(sec-Timing.PRESS)/.08
					elif sec<.93:t=7+6*(sec-.48)/.45
					elif sec<2.74:t=13+4*(sec-.93)/1.81
					else:t=17+17*(sec-2.74)/(Timing.PREP-2.74)
				elif filled:t=42+7*clampf((progress-.65)/.35,0,1)
				else:t=34+7*minf(progress/.65,1)
				size=smoothstep(28,34,t)
			elif action=="carrying_drink" and filled:
				name="carry0"
				size=1.0
			elif action=="serving" and (filled or order.drink_owner=="table"):
				name="serve0"
				yaw+=PI/2
				table_time=progress*Timing.SERVE
				if table_time<Timing.STOP:t=2*smoothstep(0.0,Timing.STOP,table_time)
				elif table_time<Timing.CAST:t=2+5*smoothstep(Timing.STOP,Timing.CAST,table_time)
				elif filled:t=7+3*smoothstep(Timing.CAST,Timing.LAND,table_time)
				elif table_time<Timing.RETURN_HAND:t=10+3*smoothstep(Timing.LAND,Timing.RETURN_HAND,table_time)
				else:t=13+6*smoothstep(Timing.RETURN_HAND,Timing.RECALL,table_time)
				size=1.0 if filled else 1.0-smoothstep(Timing.RECALL,Timing.NOD,table_time)
	var book=a.daybook
	var checkout=book!=null and (key==book.clerk_key or key==book.guest_key)
	if checkout:
		name="idle0"
		yaw=-book.desk.rot*PI/2+(PI if guest else 0.0)
	if name in ["walk","carry0"]:
		if rising and actor.dismount_progress<.71:
			var lead_frame=21.0 if pose.chair_side=="R" else 9.0
			state.cycle=fposmod(lead_frame/24.0+(actor.dismount_progress-.50)/CYCLE_CELLS,1.0)
		t=state.cycle*24
		for i in 14:shapes.append(lerpf(tail[int(t)][i],tail[(int(t)+1)%24][i],t-int(t)))
	# A staff slot can be reassigned while the previous rig is cached.
	if rigs.has(key) and rigs[key].cast_role!=role:
		rigs[key].view.queue_free()
		rigs.erase(key)
	if not rigs.has(key):
		var rig=acquire(a,id,role)
		if rig==null:
			push_error("Missing character rig for "+key)
			return
		rigs[key]=rig
	var instance=rigs[key]
	if guest and instance.brush and pose.get("curl",0.0)>0:
		instance.rest_brush(shapes,float(pose.curl),a.game.animation_time,a.cooking_reduce_motion)
	instance.last_seen=Engine.get_frames_drawn()

	if heading.length_squared()<.001 and instance.last_time>=0:yaw=instance.angle
	# Each actor gets private writable joints. Only the rest sample is shared.
	var cached_pose=neutral.get(name)
	var sample=[cached_pose[0],cached_pose[1].duplicate()] if cached_pose!=null else _sample(name,t,name in ["walk","carry0"])
	# Brake the last stride at the worktop and ease back into a full
	# stride when departing. A full swing here puts a shoe into the stove.
	var at_worktop=action in ["collecting","carrying_dishes","dropping_dishes"] or (action in ["collecting_plate","carrying_plate","serving"] and actor.get("art_service_kind")=="meal")
	if name=="walk" and at_worktop and state.has("last"):
		var gap=state.last.distance_to(actor.art_target)
		if action in ["carrying_plate","carrying_dishes"] and instance.pickup_surface>=0:
			var stove=a._presentation_item(instance.pickup_surface)
			if not stove.is_empty():gap=minf(gap,state.last.distance_to(Vector2(stove.x+.5,stove.z+.5)))
		var stride=smoothstep(.65,1.02,gap)
		if stride<1.0:
			var rest_pose=neutral.idle0[1]
			for bone in LOWER_JOINTS:
				sample[1][bone]=rest_pose[bone].interpolate_with(sample[1][bone],stride)
			sample[1].Root=rest_pose.Root.interpolate_with(sample[1].Root,stride)
	var prop={}
	if action=="collecting" and progress<a.DiningPlacement.PLATE_LIFT:
		pose=pose.duplicate()
		var order=a.game.service_guests.get(actor.job_guest_id,{})
		var front=a._table_guest_direction(actor.art_target_id)
		if order.get("token")==actor.job_token:
			if order.get("drink_owner")=="table" and not order.get("dishes_collected",false):
				pose.cup_side=signf(Vector2(heading.y,-heading.x).dot(a.DiningPlacement.cup_offset(front)))
			if progress>=a.DiningPlacement.PLATE_REACH and (order.get("plate_owner")=="table" or payload=="dishes"):
				var table=actor.art_target-a._render_position(key,actor.pos)
				pose.plate_at=a.DiningPlacement.pickup_position(table,front,heading,progress)
	if checkout:
		book.animate(a,e,sample[1],guest,instance.next_angle(yaw,a.game.animation_time))
	elif name in ["walk","idle0"] or (seated and name!="react" and (name!="tuck" or action=="drinking")):
		prop=CastMotion.animate(sample[1],action,payload,progress,a.game.animation_time,id,seated,pose,actor)
	if action=="serving" and actor.get("art_service_kind")=="meal" and state.moving and progress>.72:
		# Step back with the feet while the upper body releases the rim.
		var step=_sample("walk",state.cycle*24,true)[1]
		for bone in LOWER_JOINTS:
			sample[1][bone]=sample[1][bone].interpolate_with(step[bone],smoothstep(.72,.85,progress))
	if name=="react":
		var base=clips.sitL[-1][1]
		for bone in LOWER_JOINTS:sample[1][bone]=base[bone]
		sample[1].Root=base.Root
	if name=="take0":
		_pickup_turn(sample,t,shapes)
		var facing=instance.next_angle(yaw+sample[0],a.game.animation_time)
		_plant(sample,t,wrapf(facing-yaw,-PI,PI))
		# The baked switch stays fixed when the cast grows. Retarget the
		# original wrist arc in station space around the contact frames.
		var press=smoothstep(0,5,t)*(1.0-smoothstep(7,13,t))
		if press>0:
			var j=sample[1]
			var chest:Transform3D=j.Root*j.Body
			var wrist:Transform3D=chest*j["Upper.R"]*j["Fore.R"]*j["Paw.R"]
			var target=wrist.origin*(Rig.AUTHOR_SCALE/Rig.CHARACTER_SCALE)
			CastMotion.arm(j,"R",chest.affine_inverse()*target,press)
	if name in ["take0","serve0"]:yaw+=sample[0]
	if name=="carry0":
		# Blend the carry posture against the current body orientation.
		var turn_angle=instance.next_angle(yaw,a.game.animation_time)
		var weight=smoothstep(.1,1.0,cos(turn_angle-PI))
		var across=_sample("carry4",t,true)[1]
		for bone in ["Body","Head"]:
			sample[1][bone]=sample[1][bone].interpolate_with(across[bone],weight)
		twist=deg_to_rad(44)*weight
	if table_time>=0:
		# The right paw can return while the left still supports the tray.
		var close=smoothstep(Timing.RECALL+.16,Timing.NOD+.17,table_time)
		var left=_sample("serve0",13+6*close)[1]
		for joint in ["Upper.L","Fore.L","Paw.L"]:
			sample[1][joint]=left[joint]
		var nod=sin(PI*smoothstep(Timing.NOD,Timing.SERVE,table_time))
		var glance=smoothstep(Timing.LAND,Timing.RETURN_HAND,table_time)-smoothstep(Timing.RECALL,Timing.NOD,table_time)
		var head:Transform3D=sample[1].Head
		head.basis=Basis(Vector3.RIGHT,deg_to_rad(10*nod+6*glance))*head.basis
		sample[1].Head=head
	var rest=0.0
	var watch=0.0
	if name=="tuck" and rising:
		rest=release_paws(actor.dismount_progress)
		if rest>0:rest_paws(sample[1],rest,0,0,smoothstep(0,.115,actor.dismount_progress))
	elif name=="tuck" and action!="drinking":
		rest=smoothstep(.34,1.0,float(pose.get("chair_slide",0.0)))
		if rest>0:
			if action!="eating":rest_paws(sample[1],rest)
			for staff in a.game.staff_states:
				if staff.get("job_guest_id",-1)!=id:continue
				var toward:Vector2=staff.pos-Vector2(actor.x,actor.z)
				if toward.length_squared()<4.0:
					watch=wrapf(atan2(toward.x,toward.y)-yaw,-PI,PI)
					break
	if not guest and name=="idle0" and action in ["idle","standby"] and not checkout:
		rest=0.0 if role=="cleaner" else 1.0
		if role=="waiter" and action=="standby" and not state.moving and not a.cooking_reduce_motion and instance.glance_due(a.game.animation_time):
			var nearest=INF
			for customer in a.game.model.visual_customers():
				var offset=Vector2(customer.x,customer.z)-actor.pos
				var dist=offset.length_squared()
				var turn=wrapf(atan2(offset.x,offset.y)-yaw,-PI,PI)
				if dist<nearest and absf(turn)<1.65:
					watch=turn
					nearest=dist
	var resting=name=="idle0" and not checkout and action in ["idle","standby"] and not state.moving
	var walking=name=="walk" and payload=="none" and state.moving
	yaw=instance.orient(sample[1],yaw,a.game.animation_time,resting,walking)
	if rising and pose.has("exit_offset") and actor.dismount_progress<.71:
		_exit_step(sample[1],pose,actor.dismount_progress,instance.next_angle(yaw,a.game.animation_time))
	instance.expression(sample[1],a.game.animation_time,rest,watch,a.cooking_reduce_motion,resting)
	if name=="tuck" and action=="eating" and not rising:
		eat(sample[1],actor,rest,a.cooking_reduce_motion)
	var unit=a.ui_scale*a.zoom*(1.55 if a.game.wall_detail else 1.0)
	instance.fit_to_screen(unit)
	var settled=resting and instance._turn_start<0 and absf(instance.angle-yaw)<.001 and payload=="none"
	var brush=Vector3.ZERO
	if action=="sweeping":
		# Approach and facing use the nearest edge. The stroke continues
		# over the painted litter, measured from the actual drawn feet.
		var mess=a.game.floor_tasks.record(actor) if actor.job_kind=="floor" else a.game.service_guests.get(actor.job_guest_id,{})
		var target:Vector2=mess.get("debris_target",actor.art_target)
		var facing=instance.next_angle(yaw,a.game.animation_time)
		brush=broom_contact(target-a.screen_to_world(e.anchor),facing,progress)
		CastMotion.broom_grip(sample[1],brush.rotated(Vector3.UP,-facing)/Rig.CHARACTER_SCALE,prop.scale)
	instance.apply(name,sample[1],yaw,a.game.animation_time,size,filled,twist,shapes,settled)
	if checkout:book.align_prop(a,e,instance,guest)
	if e.get("hide_reach",false) and (action=="cooking" or (action=="collecting_plate" and payload=="none")):
		var stove=a._presentation_item(actor.art_target_id)
		if not stove.is_empty():
			stove_hands[stove.id]=[instance,(e.anchor-a.iso(stove.x+.5,stove.z+.5))/unit,action]
	if not prop.is_empty() or instance.item!="":instance.prop(prop.get("kind",""),prop.get("left",false),prop.get("tilt",0.0),prop.get("scale",1.0),prop.get("lift",1.0))
	if instance.item=="broom":instance.sweep_to(brush)
	if prop.has("table_at"):instance.held.position=prop.table_at
	if action in ["collecting_plate","collecting"]:instance.pickup_surface=actor.art_target_id
	elif action not in ["carrying_plate","carrying_dishes"]:instance.pickup_surface=-1
	if a.shared_stage!=null:
		a.shared_stage.place_actor(instance,a.screen_to_world(e.anchor),e)
		return
	a.art_transform(e.anchor,0,Vector2.ONE*unit)
	if name=="take0" and action=="collecting_drink":
		var item=a._presentation_item(actor.art_target_id)
		var origin=(a.iso(item.x+.5,item.z+.5)-e.anchor)/unit
		glint(a,origin+a.plain_water.pickup(item.rot),(progress-.48)/.36)
	if table_time>=0 and not a._cooking_reduced_motion():
		var cam=instance.view.get_camera_3d()
		var hand=cam.unproject_position(instance.tray.position)*(Rig.FRAME/instance.view.size.x)-Rig.PIVOT
		if filled and table_time>Timing.CAST:
			glint(a,hand,(table_time-Timing.CAST)/.34)
		if table_time>=Timing.RECALL and table_time<Timing.NOD:
			_recall(a,hand,(table_time-Timing.RECALL)/.4)
	if name!="react":
		var contact=.50 if seated else 1.0
		a.ellipse(Vector2(0,1),Vector2(15,5.75),Color(.36,.36,.23,.16*contact))
	a.art_draw_texture_rect_region(instance.view.get_texture(),Rig.REGION,Rect2(Vector2.ZERO,Vector2(instance.view.size)))

func glint(a, at:Vector2, phase:float):
	if phase<=0 or phase>=1 or a._cooking_reduced_motion():return
	for i in 4:
		var point := at+Vector2(8*cos(i*1.6),-6+6*sin(i*1.6)-phase*3)
		var extent := sin(PI*phase)*(1.2+.35*(i%2))
		var color := Color(1,.97,.77,.95)
		a.line(point-Vector2(extent,0),point+Vector2(extent,0),color,.58)
		a.line(point-Vector2(0,extent*1.55),point+Vector2(0,extent*1.55),color,.58)

func landing(a,guest,record,at:Vector2):
	for state in gait.values():
		if state.has("reaction") and state.guest==guest.id and state.token==record.get("token"):
			glint(a,at,(state.reaction-.14)/.36)

func _recall(a,hand:Vector2,phase:float):
	var u=smoothstep(0.0,1.0,phase)
	for i in 7:
		var theta=TAU*i/7+u*.95
		var p=hand+Vector2(cos(theta),sin(theta)*.55)*(11.0*(1-u))
		var r=sin(PI*phase)*(.72+.44*(i%3))
		var light=Color(1,.95,.73,.96)
		a.line(p-Vector2(r,0),p+Vector2(r,0),light,.63)
		a.line(p-Vector2(0,1.45*r),p+Vector2(0,1.45*r),light,.63)

# Draw the far worker's palms above the counter, under the pan or dish.
func grip(a,id:int,center:Vector2,action:String,handle:=Vector2.ZERO):
	var row=stove_hands.get(id)
	if row==null or row[2]!=action:return
	var rig=row[0]
	if rig.last_seen!=Engine.get_frames_drawn():return
	var texture
	var camera=rig.view.get_camera_3d()
	for side in (["R"] if action=="cooking" else ["R","L"]):
		var wrist=rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Paw."+side)).origin
		var point=camera.unproject_position(rig.actor.global_transform*wrist)*(Rig.FRAME/rig.view.size.x)-Rig.PIVOT
		# Only composite the palm where it can cover the moving handle.
		# Once released, the normal 3D view owns the entire wrist.
		var patch=Rect2(point-Vector2(6,6),Vector2(12,12))
		if action=="cooking":
			var contact=handle-row[1]
			patch=patch.intersection(Rect2(contact-Vector2(6,6),Vector2(12,12)))
			if not patch.has_area():return
		if texture==null:texture=rig.foreground(false)
		var factor=Vector2(rig.overlay.size)/Rig.REGION.size
		var source=Rect2((patch.position-Rig.REGION.position)*factor,patch.size*factor)
		a.art_draw_texture_rect_region(texture,Rect2(center+row[1]+patch.position,patch.size),source)

func foreground(a,e):
	var rig=rigs.get(e.motion_key)
	if rig==null or rig.last_seen!=Engine.get_frames_drawn():return
	var unit=a.ui_scale*a.zoom*(1.55 if a.game.wall_detail else 1.0)
	var clip=Rig.REGION
	var table_center=Vector2.INF
	if e.type=="guest" and e.entry.phase=="paying":
		# Only the offering arm crosses the counter. Keep the other paw
		# behind the bell throughout the approach, tap and release.
		var book=a.daybook
		if book==null or book.guest_key!=e.motion_key or book._tick<0:return
		var edge=(book._origin.x-e.anchor.x)/unit+book.bell_anchor().x
		if book.desk.rot==1:clip.end.x=edge-6.5
		else:
			var end_x=clip.end.x
			clip.position.x=edge+6.5
			clip.end.x=end_x
	elif e.type=="staff":
		var action=e.entry.art_action
		if action in ["preparing_food","cooking","plating"]:return
		elif action=="collecting_plate" or (action in ["carrying_plate","carrying_dishes"] and rig.pickup_surface>=0):
			if rig.item not in ["covered_plate","dishes"]:return
			var stove=a._presentation_item(rig.pickup_surface)
			if stove.is_empty():return
			var center=(a.iso(stove.x+.5,stove.z+.5)-e.anchor)/unit
			if action=="carrying_dishes":table_center=center
			clip=Rect2(center+Vector2(-40,-45),Vector2(80,46))
		elif action in ["collecting","carrying_dishes","dropping_dishes"]:
			var center=(a.iso(e.entry.art_target.x,e.entry.art_target.y)-e.anchor)/unit
			clip=Rect2(center+Vector2(-40,-48),Vector2(80,47))
			if action=="collecting":table_center=center
		elif action in ["serving","carrying_plate"] and e.entry.get("art_service_kind")=="meal":
			# Only the tabletop needs a second pass. Keep the 3D occlusion
			# of the far paw and dome against the muzzle during the turn.
			var center=(a.iso(e.entry.art_target.x,e.entry.art_target.y)-e.anchor)/unit
			clip=Rect2(center+Vector2(-39,-47),Vector2(78,40))
			if rig.item!="covered_plate":
				# After handoff the dome belongs to the table. Only the near
				# paw can still cross its near edge as the arms withdraw.
				clip=clip.intersection(Rect2(Vector2(-40 if center.x>0 else -8,-36),Vector2(48,40)))
	if not clip.has_area() or not clip.intersects(Rig.REGION):return
	a.art_transform(e.anchor,0,Vector2.ONE*unit)
	var paws_only=rig.last_clip=="tuck" and rig.item==""
	var texture=rig.foreground(paws_only)
	if table_center.is_finite():
		# Only restore what the table obscured. A rectangular pass cuts
		# across the far sleeve and redraws the elbow over the face.
		var points=PackedVector2Array()
		var uv=PackedVector2Array()
		for offset in [Vector2(-40,-27),Vector2(0,-47),Vector2(40,-27),Vector2(40,-1),Vector2(-40,-1)]:
			var point=table_center+offset
			points.append(point)
			uv.append((point-Rig.REGION.position)/Rig.REGION.size)
		a.art_draw_colored_polygon(points,Color.WHITE,uv,texture)
		a.art_transform(Vector2.ZERO)
		return
	var region=Rig.PAWS_REGION if paws_only else Rig.REGION
	var source=Rect2(Vector2.ZERO,Vector2(rig.overlay.size))
	if clip!=Rig.REGION:
		clip=clip.intersection(region)
		var factor=source.size/region.size
		source=Rect2((clip.position-region.position)*factor,clip.size*factor)
		region=clip
	var paying=e.type=="guest" and e.entry.phase=="paying"
	var table_work=e.type=="staff" and e.entry.art_action in ["wiping","taking_order","taking_payment"]
	if paying or table_work:
		# Only reinsert the strip crossing the counter. The full arm pass
		# would paint the far elbow through the cheek and the nearer sleeve.
		var cutoff=-32.0
		if paying:cutoff=clampf((a.daybook._origin.y-e.anchor.y)/unit-43.0,-34.0,-27.0)
		var skip=cutoff-region.position.y
		var pixels=skip*source.size.y/region.size.y
		region.position.y+=skip
		region.size.y-=skip
		source.position.y+=pixels
		source.size.y-=pixels
	a.art_draw_texture_rect_region(texture,region,source)
	a.art_transform(Vector2.ZERO)

extends SceneTree
## Run with --path game --script <absolute path to this file>. No cafe save.
const SceneSupport=preload("res://scripts/gameplay/dining_placement.gd")
const Cast = preload("res://scripts/rendering/live_cast.gd")

func _feet(rig):
	var feet=[]
	for side in ["L","R"]:
		var bone=rig.skeleton.find_bone("Foot."+side)
		feet.append(rig.actor.transform*rig.skeleton.get_bone_global_pose(bone).origin)
	return feet

func _turns(cast,rig):
	var time=0.0
	var previous=[]
	for target in [0.0,PI/4,0.0,-PI/2,0.0,PI/2,0.0]:
		var lifted=[false,false]
		var start=rig.angle
		for frame in 60:
			var joints=cast._sample("idle0",0)[1]
			var facing=rig.orient(joints,target,time,true,false)
			rig.apply("idle0",joints,facing,time,0,false,0,[])
			var feet=_feet(rig)
			if not previous.is_empty():
				var left=feet[0].distance_to(previous[0])
				var right=feet[1].distance_to(previous[1])
				assert(minf(left,right)<.002,"Support foot slid")
				if target==PI/4:
					assert(maxf(left,right)<.002 and rig.angle==start)
					if frame==40:assert(not rig.pose.Head.is_equal_approx(cast.clips.idle0[0][1].Head))
				for i in 2:
					if feet[i].y>previous[i].y+.03:lifted[i]=true
			previous=feet
			time+=1.0/60
		if absf(target-start)>1.0:
			assert(lifted[0] and lifted[1] and is_equal_approx(target,rig.angle))

func _initialize():
	run.call_deferred()

func _meal(cast):
	for id in [1,2,3]:
		var actor={"id":id,"duration":25.0,"elapsed":0.0}
		var previous_food=1.0
		var last_hand=""
		var switches=0
		var rest_height={}
		for frame in 751:
			actor.elapsed=frame/30.0
			var pose=cast._sample("tuck",16)[1]
			var root_pose=pose.Root
			Cast.eat(pose,actor,1.0,false)
			var chest=pose.Root*pose.Body
			for side in ["L","R"]:
				var palm=(chest*pose["Upper."+side]*pose["Fore."+side]*pose["Paw."+side]).origin
				if frame==0:rest_height[side]=palm.y
				assert(palm.is_finite())
				if palm.y>rest_height[side]+5.0 and last_hand!=side:
					switches+=1
					last_hand=side
			var food=Cast.DiningPose.food_left(actor.elapsed/actor.duration)
			assert(food>=0 and food<=previous_food and previous_food-food<.1)
			previous_food=food
			assert(pose.Root==root_pose)
		assert(previous_food==0 and switches>=70 and switches<=82)

class SeatScene:
	extends "res://scripts/rendering/illustrated_cafe.gd"
	var forward=Vector2.RIGHT
	func _presentation_item(id:int)->Dictionary:
		return {"x":0,"z":0} if id==1 else {"x":forward.x,"z":forward.y}
	func _drawing_furniture_variant(_entry:Dictionary)->String:return "oak_single"
	func _meal_chair_offset(_entry:Dictionary)->Vector2:return Vector2.ZERO

func _departure(cast):
	var scene=SeatScene.new()
	scene.cast_3d=cast
	var guest={"chair_id":1,"table_id":2,"dismounting":true}
	for facing in [Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT,Vector2.UP]:
		scene.forward=facing
		for side in [facing.orthogonal(),-facing.orthogonal()]:
			var last=0.0
			for frame in 101:
				var t=frame*.01
				guest.dismount_progress=t
				var location=Vector2(.5,.5)+side*t
				var offset=scene._guest_seated_offset(guest,location)
				var distance=t+offset.dot(side)
				assert(distance>=last-.0001 and distance-last<.03,"Chair exit reversed or jumped")
				last=distance
	scene.free()

func _side_step(cast):
	for side in ["R","L"]:
		var direction=1.0 if side=="L" else -1.0
		var previous=[]
		for frame in range(20,50):
			var p=frame*.01
			var w=SceneSupport.seat_support(p)
			var point=cast.seat_position(true,w)
			var origin=Vector3(direction*point.x,0,point.y)
			var facing=direction*PI*.5*smoothstep(.31,.58,p)
			var j=cast._sample("rise"+side,w*16)[1]
			cast._exit_step(j,{"chair_side":side,"exit_base":0.0,"exit_offset":origin},p,facing)
			var feet=[]
			for leg in ["L","R"]:
				var foot=j.Root*j["Thigh."+leg]*j["Calf."+leg]*j["Foot."+leg]
				feet.append(origin*39*sqrt(2.0)/Cast.Rig.CHARACTER_SCALE+Basis(Vector3.UP,facing)*foot.origin)
			if not previous.is_empty():
				var drift=minf(previous[0].distance_to(feet[0]),previous[1].distance_to(feet[1]))
				assert(drift<.25,"Both feet slid during chair exit at "+str(p))
			previous=feet

func run():
	var cast = Cast.new()
	_side_step(cast)
	_departure(cast)
	_meal(cast)
	var stage := Node2D.new()
	root.add_child(stage)
	check_reuse(cast,stage)
	var clock := 0.0
	for role in ["chef", "cashier", "waiter", "cleaner", "guest"]:
		var rig = Cast.Rig.new()
		var ok = rig.setup(stage, 1, role)
		assert(ok and rig.skeleton.get_bone_count() == 16)
		var foreground_parts=0
		for mesh in rig.actor.find_children("*","MeshInstance3D",true,false):
			if mesh.layers==2:foreground_parts+=1
		assert(foreground_parts==(2 if Cast.Rig.species(1,role)==0 else 1),"Missing paw overlay")
		assert(stage.get_child_count() == 0, "Rig viewport displaced a canvas painter")
		_turns(cast,rig)
		clock=rig.last_time+1.0/30
		for direction in 8:
			for frame in 24:
				var joints = cast._sample("walk", frame, true)[1]
				rig.apply("walk", joints, direction*TAU/8, clock, 0, false, 0, [])
				clock += 1.0/30
				for bone in rig.skeleton.get_bone_count():
					assert(rig.skeleton.get_bone_pose(bone).is_finite())
		for action in ["cooking","taking_order","taking_payment","washing","wiping","sweeping","mopping","serving","paying","eating","drinking"]:
			for frame in 31:
				var seated = action in ["eating","drinking"]
				var joints = cast._sample("seat4" if seated else "idle0", 0)[1]
				var t = frame/30.0
				Cast.CastMotion.animate(joints,action,"none",t,clock,1,seated,{"washing_seconds":t,"cooking_elapsed":t},{"elapsed":t})
				for joint in joints.values():
					assert(joint.is_finite() and absf(joint.basis.determinant()-1)<.01)
		assert(rig.face.get_blend_shape_count()==3)
		var rest=cast._sample("tuck",16.0)[1]
		var root_pose=rest.Root
		Cast.rest_paws(rest,1.0)
		var peaks=Vector3.ZERO
		var moved=false
		var tail_peak=0.0
		for i in 600:
			var t=i/30.0
			var sample=rest.duplicate()
			rig.expression(sample,t,1.0,.41 if i>=180 and i<219 else 0.0,false)
			for slot in 3:
				peaks[slot]=maxf(peaks[slot],rig.face.get_blend_shape_value(slot))
			moved=moved or not sample.Head.is_equal_approx(rest.Head)
			assert(sample.Root==root_pose and sample["Foot.R"]==rest["Foot.R"])
			if rig.brush:
				var values=[]
				rig.rest_brush(values,1.0,t,false)
				assert(values.size()==rig.brush.get_blend_shape_count())
				assert(values[14]==1.0)
				tail_peak=maxf(tail_peak,absf(values[19]))
		assert(moved and peaks.x>.90 and peaks.y>.28 and peaks.z>.28)
		assert(not rig.brush or tail_peak>.01)
		var quiet=rest.duplicate()
		rig.expression(quiet,20.0,1.0,.4,true)
		assert(quiet.Head==rest.Head and rig.face.get_blend_shape_value(1)==0)
		rig.view.free()
	await process_frame
	cast.travel("guest_1", Vector2.ZERO)
	await process_frame
	var state = cast.travel("guest_1", Vector2(.05,0))
	assert(state.moving)
	var phase = state.cycle
	var again = cast.travel("guest_1", Vector2(.05,0))
	assert(again.moving and again.cycle==phase)
	await process_frame
	assert(not cast.travel("guest_1",Vector2(.05,0)).moving)
	stage.free()
	print("PASS live cast, eight headings, action bones, painter isolation and stride")
	quit()

func check_reuse(cast,stage):
	assert(cast.models.size()==3)
	for id in [1,2,3]:
		var rig=cast.acquire(stage,id,"guest")
		var peer=cast.acquire(stage,id+12,"guest")
		assert(rig.skeleton!=peer.skeleton and rig.view!=peer.view)
		assert(rig.uniform.mesh==peer.uniform.mesh)
		assert(rig.uniform.material_override==peer.uniform.material_override)
		var tint=peer.uniform.material_override
		var joints=cast._sample("walk",5,true)[1]
		rig.apply("walk",joints,1.2,2,0,false,0,[])
		rig.prop("plate",false,.5,1.0)
		rig.foreground(false)
		var old_skeleton=rig.skeleton
		var original_view=rig.view
		cast.pool_release(rig)
		assert(rig.view.render_target_update_mode==SubViewport.UPDATE_DISABLED)
		assert(rig.overlay.render_target_update_mode==SubViewport.UPDATE_DISABLED)
		var next=cast.acquire(stage,id+3,"guest")
		assert(next==rig and next.last_time<0 and next.pose.is_empty() and next.previous.is_empty())
		assert(next.view==original_view and not is_instance_valid(old_skeleton))
		assert(next.actor.scale.is_equal_approx(peer.actor.scale))
		assert(next.item=="" and not next.props.plate.visible)
		assert(next.uniform.material_override!=tint and peer.uniform.material_override==tint)
		next.apply("idle0",cast.clips.idle0[0][1],0,3,0,false,0,[])
		peer.apply("idle0",cast.clips.idle0[0][1],0,3,0,false,0,[])
		for bone in next.skeleton.get_bone_count():
			assert(next.skeleton.get_bone_pose(bone).is_equal_approx(peer.skeleton.get_bone_pose(bone)))
		var third=cast.acquire(stage,id+6,"guest")
		cast.pool_release(next)
		cast.pool_release(peer)
		cast.pool_release(third)
		assert(third.view.is_queued_for_deletion())
		assert(cast.idle_rigs[next.pool_key].size()==2)
	var waiter=cast.acquire(stage,0,"waiter")
	waiter.fit_to_screen(4.0)
	cast.pool_release(waiter)
	assert(waiter.view.is_queued_for_deletion())

extends RefCounted
## Targets are in chest space. Solve in the shoulder plane, keeping the elbow
## outward and below the wrist rather than shearing a weighted bone.
static func arm(joints, side:String, target:Vector3, weight:float,flare:=0.0):
	if weight<=0:return
	var upper:Transform3D=joints["Upper."+side]
	var fore:Transform3D=joints["Fore."+side]
	var wrist:Transform3D=joints["Paw."+side]
	var a=fore.origin.length()
	var b=wrist.origin.length()
	var axis=(target-upper.origin).normalized()
	var span=clampf(target.distance_to(upper.origin),4.0,a+b-.35)
	var along=(a*a-b*b+span*span)/(2.0*span)
	var pole=Vector3(.68 if side=="L" else -.68,-1,-.24)
	pole.x*=1.0+flare
	var elbow=axis*along+pole.slide(axis).normalized()*sqrt(maxf(0,a*a-along*along))
	var first=Basis(Quaternion(upper.basis.y.normalized(),elbow.normalized()))*upper.basis
	var next=first*fore.basis
	var end=Basis(Quaternion(next.y.normalized(),(axis*span-elbow).normalized()))*next
	upper.basis=upper.basis.slerp(first,weight)
	fore.basis=fore.basis.slerp(first.inverse()*end,weight)
	joints["Upper."+side]=upper
	joints["Fore."+side]=fore

# The covered cooker has a front grip. Work in the cook's local coordinates
# so rotating the station preserves the hold. The steam beat uses the same
# elapsed time and release envelope as the baked lid in AssetStove.
const Dining=preload("res://scripts/gameplay/dining_placement.gd")
const Cooker = preload("res://scripts/rendering/cooking_tool_pose.gd")

static func tend_pot(j, action, p, pose, _breath):
	var cooking = action=="cooking"
	var leaving = action=="leaving_stove"
	var elapsed=float(pose.get("cooking_elapsed",0))
	var remaining=float(pose.get("cook_remaining",45-elapsed))
	var time=clampf(elapsed*45/maxf(.01,elapsed+remaining),0,45) if cooking else (p-1)*1.5
	var motion=Cooker.service_pose(45.0 if leaving else (time if pose.get("cook_strength",1)>0 else 0.0))
	var reach=smoothstep(0,.27,remaining) if cooking else smoothstep(0,.23,p)
	if leaving:reach=0.0
	var advance=Cooker.advance(action,p)
	if advance>0.0 and advance<1.0:
		# Each paw lands before the trailing shoe leaves its planted position.
		var stride=Cooker.LIVE_WORK_INSET*39.0*sqrt(2.0)/preload("res://scripts/rendering/cast_rig.gd").CHARACTER_SCALE
		var progress=1.0-advance if leaving else advance
		for side in ["L","R"]:
			var step=smoothstep(0,.5,progress) if side=="R" else smoothstep(.5,1,progress)
			var leg:Transform3D=j["Thigh."+side]
			var foot=leg*j["Calf."+side]*j["Foot."+side]
			var delta=Vector3(0,2.6*sin(PI*step),stride*(step-progress)*(-1 if leaving else 1))
			preload("res://scripts/rendering/cast_rig.gd")._solve_foot(j,side,foot.origin-leg.origin+j.Root.basis.inverse()*delta,foot.basis,Vector3.BACK)
	var body:Transform3D=j.Body
	var head:Transform3D=j.Head
	body.basis=Basis(Vector3.UP,motion[7]*reach)*Basis(Vector3.RIGHT,motion[6]*reach)*body.basis
	# The eyes follow the stove independently of the releasing hand.
	var gaze=motion[8] if cooking else motion[8]*reach
	if leaving:gaze=lerpf(motion[8],.095,smoothstep(.06,.94,p))
	head.basis=Basis(Vector3.UP,-.45*motion[7]*reach)*Basis(Vector3.RIGHT,gaze)*head.basis
	j.Body=body
	j.Head=head
	var inv=(j.Root*body).affine_inverse()
	var scale=preload("res://scripts/rendering/cast_rig.gd").CHARACTER_SCALE
	arm(j,"R",inv*(Vector3(motion[0],motion[1],motion[2])/scale),reach)
	arm(j,"L",inv*(Vector3(motion[3],motion[4],motion[5])/scale),reach)

static func broom_grip(j,contact:Vector3,weight:float):
	var chest:Transform3D=j.Root*j.Body
	var lower:Transform3D=chest*j["Upper.R"]*j["Fore.R"]*j["Paw.R"]
	var grip=lower.origin+(lower.origin-contact)*.235
	arm(j,"L",chest.affine_inverse()*grip,weight)

static func animate(j,action:String,payload:String,p:float,now:float,id:int,seated:bool,pose,actor)->Dictionary:
	var prop={}
	var angle=0.0
	var nod=0.0
	var sway=0.0
	var cycle=now*1.97+id*1.72
	var breath=sin(cycle)
	var dip=sin(PI*smoothstep(.02,.98,p))
	var engage=smoothstep(0,.23,p)*(1.0-smoothstep(.77,1,p))
	if seated:
		var beat=fposmod(float(actor.get("elapsed",0)),2.45)/2.45
		var bite=smoothstep(.14,.44,beat)*(1-smoothstep(.56,.88,beat))
		if action=="drinking":
			nod=.13*bite
			angle=-.12+.05*bite
			arm(j,"R",Vector3(-11+4*bite,6+12*bite,10-5*sin(PI*bite)),1.0)
		else:
			nod=.05*breath
			sway=.06*sin(cycle*.66)
	elif action=="taking_order":
		var pen=sin(p*TAU*3.0)
		arm(j,"L",Vector3(6,13,12),engage)
		arm(j,"R",Vector3(-3+pen,17,12),engage)
		nod=.23*engage+.085*sin(p*TAU*2)
		prop={"kind":"pad","left":true,"tilt":-.34,"scale":engage}
	elif action in ["cooking","preparing_food","plating","leaving_stove"]:
		tend_pot(j,action,p,pose,breath)
		return {}
	elif action in ["taking_payment","paying"]:
		var offer=smoothstep(.08,.47,p)*(1.0-smoothstep(.58,.94,p))
		arm(j,"R",Vector3(-6,12,14),offer)
		angle=.15*offer
		nod=.13*dip
		prop={"kind":"coin","scale":offer} if action=="paying" else {}
	elif action in ["sweeping","mopping"]:
		# Dry litter stays on the floor until the task completes. Finish one
		# inward stroke there, keeping both hands engaged through contact.
		var dry=action=="sweeping"
		var arc=lerpf(-1.0,.85,smoothstep(.32,.96,p)) if dry else cos(TAU*smoothstep(.09,.91,p))
		engage=smoothstep(0,.17,p)
		if not dry:engage*=1-smoothstep(.83,1,p)
		arm(j,"R",Vector3(-6+6*arc,7,15),engage)
		if not dry:arm(j,"L",Vector3(-2+5*arc,15,12),engage)
		sway=.17*arc*engage
		angle=.22*engage
		nod=.13*engage
		prop={"kind":"broom" if action=="sweeping" else "mop","tilt":-.49,"scale":engage}
	elif action=="washing":
		const Rig=preload("res://scripts/rendering/cast_rig.gd")
		const Wash=preload("res://scripts/rendering/cafe_sink_wash_art.gd")
		var seconds=float(pose.get("washing_seconds",p*20.0))
		var pressure=smoothstep(0,.8,seconds)*(1.0-smoothstep(19.35,20,seconds))
		var stroke=Wash.wrist_stroke(seconds)
		var lean=.19*pressure
		var chest:Transform3D=j.Body
		chest.basis=Basis(Vector3.RIGHT,lean)*chest.basis
		j.Body=chest
		var inv=(j.Root*chest).affine_inverse()
		# Brace the near edge and keep the wiping palm above the china.
		arm(j,"L",inv*(Vector3(14.8,31.65,15.8)/Rig.CHARACTER_SCALE),pressure)
		arm(j,"R",inv*(Vector3(-5.6+stroke.x,36.25+.21*stroke.y,17.7+stroke.y)/Rig.CHARACTER_SCALE),pressure)
		nod=-.065*pressure
		prop={"kind":"cloth","scale":pressure}
	elif action=="wiping":
		var phase=p*TAU*1.65
		var edge=.23
		var wipe=sin(phase)
		var pressure=smoothstep(0,edge,p)*(1-smoothstep(1-edge,1,p))
		arm(j,"R",Vector3(-5+5*wipe,8+cos(phase)*.6,16+2*cos(phase)),pressure)
		arm(j,"L",Vector3(9,8,15),pressure*.68)
		angle=.24*pressure
		sway=.09*wipe*pressure
		nod=.10*pressure
		prop={"kind":"cloth","scale":pressure}
	elif action in ["collecting_plate","collecting","dropping_dishes"] or payload in ["covered_plate","dishes"] or (action=="serving" and actor.get("art_service_kind")=="meal"):
		# Turn with the plate level, then lower it before letting go. The hands
		# move around the rim on the same arc in reverse at pickup.
		const Model=preload("res://scripts/core/cafe_model.gd")
		const Rig=preload("res://scripts/rendering/cast_rig.gd")
		var lift=1.0
		var reach=1.0
		var dirty=payload=="dishes" or action in ["collecting","dropping_dishes"]
		if action=="collecting":
			reach=smoothstep(Dining.PLATE_REACH,Dining.PLATE_PULL,p)
			lift=smoothstep(Dining.PLATE_LIFT,1.0,p)
		elif action=="dropping_dishes":
			lift=1.0-smoothstep(.17,.65,p)
			reach=1.0-smoothstep(.65,1.0,p)
		elif action=="collecting_plate":
			reach=smoothstep(.04,.56,p)
			lift=smoothstep(Model.MEAL_PICKUP_PHASE,1.0,p)
		elif action=="serving":
			lift=1.0-smoothstep(.24,Model.MEAL_SERVE_PHASE,p)
			reach=1.0-smoothstep(Model.MEAL_SERVE_PHASE,1.0,p)
		# A small weight shift keeps both targets within the shorter arm's
		# reach through the entire walk cycle, including shoulder swing.
		breath*=1.0-reach
		var pull=0.0
		if action=="collecting":
			pull=reach*(1.0-smoothstep(Dining.PLATE_PULL,Dining.PLATE_LIFT,p))
		var lean=lerpf(.17,.085,lift)*reach+.18*pull
		var chest:Transform3D=j.Body
		chest.basis=Basis(Vector3.RIGHT,lean)*chest.basis
		j.Body=chest
		var torso:Transform3D=j.Root*chest
		var lateral=lerpf(11.0,9.7,lift) if dirty else lerpf(12.0,11.4,lift)
		var height=lerpf(29.45 if action=="collecting_plate" else 30.15,34.0,lift)
		var depth=lerpf(11.6,14.6 if dirty else 14.88,lift)
		var inv=torso.affine_inverse()
		var cast_side=pose.get("cup_side",0.0) if action=="collecting" else 0.0
		var cue=smoothstep(.0,Dining.RECALL_START,p)*(1.0-smoothstep(.37,Dining.PLATE_PULL,p)) if cast_side!=0 else 0.0
		for side in ["L","R"]:
			var hand=1.0 if side=="L" else -1.0
			var wrist=Vector3(hand*lateral,height,depth)
			if pull>0:
				wrist=wrist.lerp(Vector3(hand*8.5,31.5,21.0),pull)
			var weight=reach
			if hand==cast_side and cue>0:
				# Lift, flick towards the glass, then lead the same paw
				# down to the rim without returning to the idle pose.
				var flick=smoothstep(.10,.24,p)
				var point=Vector3(hand*lerpf(18.0,11.0,flick),lerpf(40.0,36.0,flick),lerpf(10.0,15.0,flick))
				var draw_back=smoothstep(.26,Dining.RECALL_END,p)
				point=point.lerp(Vector3(hand*14.0,36.0,9.0),draw_back)
				wrist=point.lerp(wrist,reach)
				weight=smoothstep(.0,Dining.RECALL_START,p)
			arm(j,side,inv*(wrist/Rig.CHARACTER_SCALE),weight,1.2*(1.0-lift) if action=="collecting" else 0.0)
		nod=.09*reach*(1.0-lift)-lean-.10*pull
		if cue>0:
			var look:Transform3D=j.Head
			look.basis=Basis(Vector3.UP,cast_side*.24*cue)*look.basis
			j.Head=look
			nod+=.17*cue
		if action=="collecting" and p<Dining.PLATE_LIFT and pose.has("plate_at"):
			prop={"kind":"dishes","table_at":pose.plate_at,"lift":0.0}
		elif payload in ["covered_plate","dishes"]:prop={"kind":payload,"lift":lift}
	elif action=="carrying_plate" or (action=="serving" and actor.get("art_service_kind")!="drink"):
		var reach=1.0-smoothstep(.66,1,p) if action=="serving" else 1.0
		var bend=smoothstep(0,.55,p)*(1-smoothstep(.64,1,p)) if action=="serving" else 0.0
		angle=.26*bend
		nod=.14*bend
		for side in ["L","R"]:
			var sign_x=1 if side=="L" else -1
			arm(j,side,Vector3(sign_x*10.8,13-4*bend,15+3*bend),reach)
		if payload!="none":prop={"kind":payload}
	elif action in ["placing_plate","disposing_trash","picking_litter"] or payload!="none":
		var low=action in ["picking_litter","disposing_trash"]
		var amount=smoothstep(0,.52,p)*(1-smoothstep(.66,1,p))
		var holding=payload!="none"
		var reach=1.0 if holding else amount
		angle=(.59 if low else .21)*amount
		nod=.13*amount
		for side in ["R","L"]:
			arm(j,side,Vector3((-8 if side=="R" else 8),8 if low else 14,12+3*amount),reach)
		if holding:prop={"kind":payload,"left":true}
	elif action in ["blocked","ordering"]:
		sway=.17*sin(cycle*1.7)
		nod=.07*breath
	var body:Transform3D=j.Body
	var head:Transform3D=j.Head
	body.basis=Basis(Vector3.UP,sway)*Basis(Vector3.RIGHT,angle+.009*breath)*body.basis
	head.basis=Basis(Vector3.UP,.025*sin(cycle*.72))*Basis(Vector3.RIGHT,nod-.007*breath)*head.basis
	j.Body=body
	j.Head=head
	return prop

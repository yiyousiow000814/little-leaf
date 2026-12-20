extends RefCounted
## Targets are in chest space. Solve in the shoulder plane, keeping the elbow
## outward and below the wrist rather than shearing a weighted bone.
static func arm(joints, side:String, target:Vector3, weight:float):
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
const Cooker = preload("res://scripts/rendering/cooking_tool_pose.gd")

static func tend_pot(j, action, p, pose, breath):
	var cooking = action=="cooking"
	var time = float(pose.get("cooking_elapsed",0))
	var strength = float(pose.get("cook_strength",1))
	var remaining = float(pose.get("cook_remaining",45-time))
	var vessel = Cooker.vessel(time,remaining,strength)
	var phase = fposmod(time,Cooker.FRY_SECONDS*3)
	var beat = phase/Cooker.FRY_SECONDS*TAU
	var pressure = float(vessel.steam_release_age)
	var recoil = smoothstep(-.18,.29,pressure)*(1-smoothstep(.45,1.46,pressure))*strength
	var check = smoothstep(1.3,2.55,phase)*(1-smoothstep(3.3,4.5,phase))*strength
	var reach = smoothstep(0,.58,time)*smoothstep(0,.72,remaining) if cooking else sin(PI*smoothstep(0,1,p))
	# Transfer the control hand to the grip without dropping both arms at ignition.
	if action=="preparing_food":reach=smoothstep(0,.42,p)
	if cooking:reach=smoothstep(0,.95,remaining)
	var adjust = smoothstep(3.48,4.15,phase)*(1-smoothstep(4.88,5.52,phase)) if cooking else 1.0
	if cooking:
		adjust=maxf(adjust,1-smoothstep(0,.6,time))
		adjust=maxf(adjust,1-smoothstep(.85,1.65,remaining))
	else:
		adjust=.5+.5*cos(TAU*p)
	adjust *= strength
	var pump = sin(beat)*strength
	var lean = (.19+.105*check-.16*recoil+.045*adjust+.025*pump)*reach
	var body:Transform3D = j.Body
	var head:Transform3D = j.Head
	body.basis = Basis(Vector3.UP,reach*(-.16+.10*pump+.13*recoil))*Basis(Vector3.RIGHT,lean+.01*breath)*body.basis
	head.basis = Basis(Vector3.UP,reach*(.09*breath+.23*adjust))*Basis(Vector3.RIGHT,reach*(.08+.09*adjust-.19*recoil))*head.basis
	j.Body = body
	j.Head = head
	var chest:Transform3D = j.Root*body
	# Blender grip at (-16.80,-21.60) in T0, z=22.34 from the cooker centre.
	var hand = Vector3(1.4-.17*55.154,33.49,55.154*(1.0-Cooker.WORK_INSET)-22.34)
	hand += Vector3(-.7*pump,.5*pump*pump,0)
	var control = Vector3(-12.0,20.5,10.5)
	var target = hand.lerp(control,adjust)
	target.x -= sin(PI*adjust)*4.2
	target.y += sin(PI*adjust)*2.6
	arm(j,"R",chest.affine_inverse()*(target/preload("res://scripts/rendering/cast_rig.gd").CHARACTER_SCALE),reach)
	arm(j,"L",Vector3(9.5,13+4*check-3*recoil,12+2*pump),reach*(.62+.32*adjust))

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
	elif action in ["cooking","preparing_food","plating"]:
		tend_pot(j,action,p,pose,breath)
		return {}
	elif action in ["taking_payment","paying"]:
		var offer=smoothstep(.08,.47,p)*(1.0-smoothstep(.58,.94,p))
		arm(j,"R",Vector3(-6,12,14),offer)
		angle=.15*offer
		nod=.13*dip
		prop={"kind":"coin","scale":offer} if action=="paying" else {}
	elif action in ["sweeping","mopping"]:
		var arc=cos(TAU*smoothstep(.09,.91,p))
		engage=smoothstep(0,.17,p)*(1-smoothstep(.83,1,p))
		arm(j,"R",Vector3(-6+6*arc,7,15),engage)
		arm(j,"L",Vector3(-2+5*arc,15,12),engage)
		sway=.17*arc*engage
		angle=.22*engage
		nod=.13*engage
		prop={"kind":"broom" if action=="sweeping" else "mop","tilt":-.49,"scale":engage}
	elif action in ["washing","wiping"]:
		var washing=action=="washing"
		var phase=float(pose.get("washing_seconds",p*1.2))*6.1 if washing else p*TAU*1.65
		var edge=.65/20.0 if washing else .23
		var wipe=sin(phase)
		var pressure=smoothstep(0,edge,p)*(1-smoothstep(1-edge,1,p))
		arm(j,"R",Vector3(-5+5*wipe,8+cos(phase)*.6,16+2*cos(phase)),pressure)
		arm(j,"L",Vector3(9,8,15),pressure*(1.0 if washing else .68))
		angle=.24*pressure
		sway=.09*wipe*pressure
		nod=.10*pressure
		prop={"kind":"cloth","scale":pressure}
	elif action in ["collecting","collecting_plate","dropping_dishes","carrying_dishes","carrying_plate"] or (action=="serving" and actor.get("art_service_kind")!="drink"):
		var pickup=action in ["collecting","collecting_plate"]
		var release=action in ["dropping_dishes","serving"]
		var start=.24 if action=="collecting" else 0.0
		var reach=smoothstep(start,.56,p) if pickup else (1-smoothstep(.66,1,p) if release else 1.0)
		var bend=smoothstep(start,.55,p)*(1-smoothstep(.64,1,p)) if pickup or release else 0.0
		angle=.26*bend
		nod=.14*bend
		for side in ["L","R"]:
			var sign_x=1 if side=="L" else -1
			arm(j,side,Vector3(sign_x*10.8,13-4*bend,15+3*bend),reach)
		if payload!="none" and action!="dropping_dishes":prop={"kind":payload}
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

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
		if action=="eating":
			angle=.09*(1-bite)
			nod=.10+.15*bite
			arm(j,"R",Vector3(-6,12+10*bite,13.0-3.0*bite),.96)
			prop={"kind":"spoon","tilt":lerpf(.32,-.45,bite)}
		elif action=="drinking":
			nod=.13*bite
			angle=.11*bite
			arm(j,"R",Vector3(-6,14,13),.7*bite)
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
		var seconds=float(pose.get("cooking_elapsed",0)) if action=="cooking" else p*1.5
		var phase=seconds*3.6+.4*sin(seconds*1.3)
		var stroke=sin(phase)
		var grip=smoothstep(0,.05 if action=="cooking" else .18,p)*(1-smoothstep(.94 if action=="cooking" else .84,1,p))
		arm(j,"R",Vector3(-7+4*stroke,15+1.9*cos(phase),14+cos(phase)),grip)
		arm(j,"L",Vector3(10,14,13),grip*.83)
		angle=.14*grip
		sway=.062*stroke*grip
		nod=.105*grip
		prop={"kind":"spatula","tilt":.32+.13*stroke,"scale":grip}
	elif action in ["taking_payment","paying"]:
		var offer=smoothstep(.08,.47,p)*(1.0-smoothstep(.58,.94,p))
		arm(j,"R",Vector3(-6,12,14),offer)
		angle=.15*offer
		nod=.13*dip
		prop={"kind":"coin","scale":offer} if action=="paying" else {}
	elif action in ["sweeping","mopping"]:
		var arc=sin(p*TAU*1.25)
		arm(j,"R",Vector3(-8+5*arc,9,11),engage)
		arm(j,"L",Vector3(1+4*arc,14,11),engage)
		sway=.17*arc*engage
		angle=.22*engage
		nod=.13*engage
		prop={"kind":"broom" if action=="sweeping" else "mop","tilt":-.32,"scale":engage}
	elif action in ["washing","wiping"]:
		var phase=float(pose.get("washing_seconds",p*1.2))*6.1
		var wipe=sin(phase)
		var pressure=smoothstep(0,.08,p)*(1-smoothstep(.92,1,p))
		arm(j,"R",Vector3(-7+5*wipe,10,13+cos(phase)),pressure)
		arm(j,"L",Vector3(8,12,14),pressure*.89)
		angle=.24*pressure
		sway=.09*wipe*pressure
		nod=.10*pressure
		prop={"kind":"cloth","scale":pressure}
	elif action in ["collecting_plate","placing_plate","serving","collecting","dropping_dishes","disposing_trash","picking_litter"] or payload!="none":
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

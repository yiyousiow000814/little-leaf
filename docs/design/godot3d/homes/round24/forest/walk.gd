extends "res://../docs/design/godot3d/homes/round19/forest/walk.gd"

var turn:=0

func plan(goal:Vector3,tolerance:float):
	if stage=="street":turn=0
	if subject.id=="145" and stage=="floor2":
		# The surveyed gap between the diagonally partitioned store and
		# the first turn is only ~40 cm. Walk down it parallel to the wall.
		var axis:=Vector3(subject.axis[0],0.,subject.axis[1]).normalized()
		var forward:=Vector3(axis.z,.0,-axis.x)
		var pivot:=Vector3(subject.origin[0],subject.level,subject.origin[1])
		var a:=Vector2(-4.5,6.57)
		var dir:=(Vector2(-2.89,4.66)-a).normalized()
		var side:=Vector2(-dir.y,dir.x)
		var targets:=[]
		# From the right of the hearth around its back, then to the storeroom.
		for point in [Vector2(1.15,2.65),Vector2(.97,3.48),Vector2(.97,4.33),
				Vector2(.12,4.33),Vector2(-.8,4.33),Vector2(-1.54,4.30),
				Vector2(-2.23,4.31),Vector2(-2.49,4.49)]:
			targets.append(pivot+axis*point.x+forward*point.y)
		for k in [Vector2(2.63,.27),Vector2(1.70,.27),Vector2(1.61,.275),Vector2(1.50,.31),Vector2(1.10,.39)]:
			var local:Vector2=a+dir*k.x+side*k.y
			targets.append(pivot+axis*local.x+forward*local.y)
		targets.append(pivot-axis*3.48+forward*6.12)
		targets.append(pivot-axis*3.39+forward*6.35)
		targets.append(goal)
		while turn<targets.size() and horizontal(walker.foot-targets[turn]).length()<.01:
			turn+=1
		return targets.slice(turn,turn+1)
	return super.plan(goal,tolerance)

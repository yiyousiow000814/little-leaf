extends "res://../tools/country/through_walk.gd"

func go(goal:Vector3,tolerance:float):
	if stage=="street" and subject.has("pier"):
		for xy in subject.pier:
			var spot:=Vector3(xy[0],xy[2] if xy.size()==3 else 1.6,xy[1])
			if not await super.go(spot,.25):return false
	return await super.go(goal,tolerance)

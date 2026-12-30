extends "res://../tools/country/through_walk.gd"

var toured := false

func go(goal: Vector3, tolerance: float):
	if stage == "street" and subject.get("side",false):
		# Leave the same south street via the east side of the colonnade.
		for mark in [[21464.6,12321.4],[21464.,12319.],[21464.,12305.6]]:
			var p := Vector3(mark[0],59.,mark[1])
			p.y=walker.ground(p)
			if not await super.go(p,.32):return false
	if not await super.go(goal,tolerance):
		return false
	if stage == "inside" and not toured:
		toured=true
		if not subject.get("side",false):
			for point in [[-7.,5.2],[-9.,5.2],[-11.,8.],[-11.,10.75],[-11.,8.],[-9.,5.2],[-7.,5.2],[-6.2,13.],[-6.2,16.],[6.2,16.],[6.2,13.],[7.,5.2],[9.,5.2],[11.,8.],[11.,11.]]:
				if not await super.go(Vector3(21448.+point[0],59.,12320.-point[1]),.12):
					print("indoor stop ",point," ",failure,detail)
					return false
	return true

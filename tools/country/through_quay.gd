extends "through_walk.gd"

## A straight route over the harbour would cross the water. Seed the same
## planner with intermediate targets on the surveyed breakwater instead.
var guided := false

func visit():
	guided = false
	return await super.visit()

func go(goal:Vector3, tolerance:float):
	if stage == "street" and not guided:
		guided = true
		for point in subject.quay:
			var next := Vector3(point[0],1.55,point[1])
			if not await super.go(next,.32):
				return reject("quay_"+failure,str(next," | ",detail))
	return await super.go(goal,tolerance)

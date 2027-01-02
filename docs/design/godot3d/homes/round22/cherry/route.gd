extends "res://../tools/country/through_walk.gd"

func go(goal: Vector3, tolerance: float):
	if stage == "street" and subject.id == "13375":
		for mark in [[24313.26,39.,6124.8], [24313.26,40.45,6121.5], [24313.26,40.45,6118.99], [24311.5,40.45,6118.68], [24309.8,40.45,6118.], [24310.,40.45,6117.4]]:
			if not await super.go(Vector3(mark[0],mark[1],mark[2]),.24):
				print("turn stopped at ",walker.foot," to ",mark)
				return false
	if stage == "street" and subject.id == "159":
		for point in [[24298., 6922.], [24298., 6935.], [24344., 6935.], [24344., 6950.]]:
			var stop := Vector3(point[0], walker.foot.y, point[1])
			stop.y = walker.ground(stop)
			if not await super.go(stop,.32): return false
	return await super.go(goal,tolerance)

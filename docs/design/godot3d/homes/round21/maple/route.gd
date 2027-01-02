extends "res://../tools/country/through_walk.gd"

func go(goal:Vector3,tolerance:float):
	if stage=="street" and subject.id in ["16553","16555","16556","153"]:
		var points=[[24474.8,6490.],[24474.8,6474.]]
		if subject.id=="153":
			points=[[24501.,6247.4],[24501.,6272.],[24447.,6272.],[24447.,6295.4]]
		else:
			points.append_array([[24371.,6474.],[24371.,6442.],[24371.,6400.]])
			if subject.id!="16556":points.append([24371.,6300.])
			if subject.id=="16553":points.append([24371.,6236.])
		for mark in points:
			if not await super.go(Vector3(mark[0],29.7,mark[1]),.9):return false
	if stage=="floor2" and subject.id=="153":
		var tr:Transform3D=occupants()[subject.id].global_transform
		for p in [[2.6,1.4],[-3.625,1.4],[-3.625,6.6]]:
			if not await super.go(tr*Vector3(p[0],0.,-p[1]),.08):return false
	return await super.go(goal,tolerance)

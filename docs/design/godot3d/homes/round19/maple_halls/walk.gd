extends "res://../tools/country/through_walk.gd"

func visit():
	if subject.id=="158":
		# The west flight terminates at the copy room. Take the east
		# flight that continues all the way to the upper floor.
		subject.flights=subject.flights.slice(1)
	return await super.visit()

func go(goal:Vector3,tolerance:float):
	if stage=="street":
		var yards:={
			"2345":[[24242.,6770.,33.5],[24242.,6721.,32.4],[24232.,6721.,32.4],[24232.,6760.,32.4],[24216.,6760.,32.4]],
			"16554":[[24361.,6490.,30.],[24474.8,6490.,29.7],[24474.8,6474.,29.7],[24371.,6474.,29.7],[24371.,6442.,29.7]]}
		for mark in yards.get(subject.id,[]):
			if not await super.go(Vector3(mark[0],mark[2],mark[1]),.9):return false
	if stage=="floor2":
		var tr:Transform3D=occupants()[subject.id].global_transform
		var marks:={"2346":[[-19.9,12.3],[-19.9,4.3],[-19.9,1.8],[-17.6,1.8],[-17.6,4.2]],
			"2347":[[14.,-1.2],[14.,1.5],[14.,9.],[17.,9.],[17.,6.6]],
			"158":[[0.,10.8],[10.8,11.],[14.2,11.]],
			"155":[[3.4,1.7],[6.2,1.7]],
			"156":[[3.3,1.],[4.3,1.]]}
		for pair in marks.get(subject.id,[]):
			if not await super.go(tr*Vector3(pair[0],0.,-pair[1]),.055):return false
	return await super.go(goal,tolerance)

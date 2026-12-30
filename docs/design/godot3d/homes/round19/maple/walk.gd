extends "res://../tools/country/through_walk.gd"

# Two elongated shops have a single opening behind the counter. Walk to
# the centre of the hallway through that surveyed door before the stair.
func go(goal:Vector3,tolerance:float):
	if stage=="floor2" and subject.id in ["10210","10215"]:
		var tr:Transform3D=occupants()[subject.id].global_transform
		var mid:=Vector2(-1.01,2.94) if subject.id=="10210" else Vector2(1.01,2.84)
		if not await super.go(tr*Vector3(mid.x,0,-mid.y-.65),.05):return false
	return await super.go(goal,tolerance)

# The dye workshop's four high timber posts continue down through its
# roof. Traverse the existing landing around the post, with two waypoints
# at the same rise. Keep the street, all stair treads and the final exit.
func visit():
	if subject.id=="5881":
		var steps=subject.flights[0][1].duplicate(true)
		assert(steps[7]==[2.55,1.52,-9.92])
		steps[7]=[1.815,1.52,-10.17]
		steps.insert(8,[3.14,1.52,-10.17])
		subject.flights[0][1]=steps
	return await super.visit()

extends "through_walk.gd"
## #740: some side wings and the canteen are reached through the main hall.
## Add intermediate goals only. Keep the original door, street, advance,
## collision and return checks in through_walk.gd.
var queued := false
var hall := false

func visit():
	queued = false
	hall = false
	return await super.visit()

func go(goal:Vector3,tolerance:float):
	if subject.slug!="leaf":
		return await super.go(goal,tolerance)
	if stage=="street" and not queued:
		queued=true
		if subject.id=="41401":
			var front:=Vector3(9140.473,86.5,6724.848)
			var into:=Vector3(-.581,0.,.8139)
			if not await super.go(front-into*.28,.32):return false
			if not await super.go(front+into*.73,.125):return false
		elif subject.id in ["220601","220602"]:
			if subject.id=="220602":
				if not await super.go(Vector3(8587.4,65.99,7029.),.32):return false
			var front:=Vector3(8615.25,65.8,7007.33)
			var into:=Vector3(.7174,0.,-.6967)
			if not await super.go(front-into*.28,.32):return false
			if not await super.go(front+into*.73,.125):return false
			if subject.id=="220602":
				if not await super.go(Vector3(8617.7983,65.8,7027.1749)-Vector3(.6967,0.,.7174)*.28,.32):return false
				if not await super.go(Vector3(8617.7983,65.8,7027.1749)+Vector3(.6967,0.,.7174)*1.5,.125):return false
	if subject.id=="41401" and stage=="floor2" and not hall:
		hall=true
		var lobby:=Vector3(9139.7164,86.5,6735.3588)
		if not await super.go(lobby+Vector3(.8139,0.,.581)*9.8,.135):return false
	return await super.go(goal,tolerance)

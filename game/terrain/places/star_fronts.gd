extends RefCounted

# #740 4e1b9fef. One anchor for room floors and both moving entry leaves.
const LEVELS:={"7122":5.60,"7129":10.80,"16695":5.40,"17300":2.40}

static func fit(index:Array):
	for plan in index:
		if LEVELS.has(str(plan[0])):
			plan[2]=LEVELS[str(plan[0])]

static func door(gate:Array) -> Array:
	var key:=str(gate[0]).trim_suffix(":right")
	if not LEVELS.has(key):return gate
	var result:=gate.duplicate()
	result[2]=LEVELS[key]
	return result

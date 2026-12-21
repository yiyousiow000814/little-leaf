extends RefCounted
## Shared pressure clock. Work in service seconds, independent of draw rate,
## pause fades and visibility. Blender's vent take is sampled at 20 Hz.
const LAND_TIME := .42
const STEP_START := LAND_TIME + .06
const STEP_TIME := .77

const STROKE := 2.6
const PERIOD := STROKE * 3.0
const VENT_START := PERIOD * .72
const VENT_HZ := 20.0
const FIRST_LIFT := 1.0 / VENT_HZ
const SEATED := 17.0 / VENT_HZ

static func vent_age(elapsed:float)->float:
	return fposmod(maxf(elapsed,0.0),PERIOD)-VENT_START

static func ready_at(seconds:float)->float:
	# Test the recipe endpoint once, never start another pressure cycle.
	var age := vent_age(seconds)
	if age+.000001<FIRST_LIFT or age+.000001>=SEATED:return seconds
	return seconds-age+SEATED

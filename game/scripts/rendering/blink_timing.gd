extends RefCounted
## Seconds on the service clock. No separate animation timers.
const PRESS := .40
const RISE := PRESS + .35
const SETTLE := RISE + .70
const POUR := SETTLE + .15
const PREP := POUR + 2.0
const STOP := .50
const CAST := STOP + .35
const LAND := CAST + .25
const RETURN_HAND := LAND + .45
const RECALL := RETURN_HAND + .30
const NOD := RECALL + .40
const SERVE := NOD + .35

static func lift_step(seconds:float)->int:
	if seconds+.000001 < RISE:return 0
	if seconds+.000001 >= SETTLE:return 17
	return 1+roundi(15*smoothstep(RISE,SETTLE,seconds))

static func fill(seconds:float)->float:
	return clampf((seconds-POUR)/(PREP-POUR),0.0,1.0)

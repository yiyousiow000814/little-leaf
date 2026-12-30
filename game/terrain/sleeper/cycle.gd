extends RefCounted
## Station dwell is real time. Closing is committed only after a clear threshold.
enum {STOP, UNLOCK, PLUG, OPEN, EXTEND, WAIT, RING, RETRACT, CLOSE, DRAW, LOCK, LATCHED, RUN}
const TIMES=[.38,.3,.6,1.3,.7,0.,3.,.7,1.3,.6,.3,1.]
const CUES=["brake","release","motor","roll","step","hold","bell","step","roll","motor","seal","","horn"]
signal cue(name:String)
var phase=STOP
var elapsed=0.
var outward=0.
var slide=0.
var step=0.
var first=false
var ordinary=false
var travel_wait=180.
var travel_first=300.
var ordinary_wait=40.
var ordinary_first=120.
var retry=false
var distance=0.
var speed=0.

func duration():
	if phase==WAIT:
		if retry:return 0.
		if ordinary:return ordinary_first if first else ordinary_wait
		return travel_first if first else travel_wait
	return TIMES[phase]

func can_cross():
	return step>=.99999 and slide>=.99999 and phase in [WAIT,RING]

func warning():
	return phase==RING and fmod(elapsed,.5)<.25

func enter(next,t=0.):
	phase=next
	elapsed=t
	cue.emit(CUES[phase])

func advance(dt:float,occupied:bool):
	if occupied and phase in [RETRACT,CLOSE,DRAW,LOCK]:
		retry=true
		# Opposite stages use matching ease curves, so reversal has no position jump.
		var other={RETRACT:EXTEND,CLOSE:OPEN,DRAW:PLUG,LOCK:UNLOCK}[phase]
		enter(other,TIMES[phase]-elapsed)
	while dt>0.:
		if phase==RUN:
			# Straight test track ends here. Brake before the unresolved splice.
			var v=minf(9.,sqrt(maxf(0.,1.4*(74.-distance))))
			var previous=speed
			speed=move_toward(speed,v,dt*.78)
			distance=minf(74.,distance+(previous+speed)*dt*.5)
			return
		var limit=duration()
		var delta=minf(dt,maxf(0.,limit-elapsed))
		dt-=delta
		elapsed+=delta
		var u=smoothstep(0.,maxf(limit,.001),elapsed)
		match phase:
			UNLOCK:outward=.012*u
			PLUG:outward=.012+.078*u
			OPEN:slide=u
			EXTEND:step=u
			RETRACT:step=1.-u
			CLOSE:slide=1.-u
			DRAW:outward=.09-.078*u
			LOCK:outward=.012*(1.-u)
		if elapsed+1e-8<limit:return
		if phase==RING and occupied:
			retry=true
			enter(RING)
		else:enter(phase+1)

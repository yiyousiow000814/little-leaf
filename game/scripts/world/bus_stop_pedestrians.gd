extends RefCounted
## A single street visit owns the berth, the door and three reusable walkers.
## Distances along the through lane run toward -Z. No cafe simulation state.
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Street=preload("res://scripts/world/street_pedestrians.gd")
const Extent=preload("res://scripts/world/exterior_world_extent.gd")
const Motion=preload("res://scripts/rendering/illustrated_motion.gd")
const COUNT=3
const SPEED=1.32
const WALK_X=-11.49
const LANE=-7.35
const CRUISE=Neighborhood.Parking.CAR_SPEED
const BERTH=Neighborhood.BUS_POSITION
const TURN=6.5
const RAMP=4.0
const ROAD_LENGTH=Extent.STREET_Z_MAX-Extent.STREET_Z_MIN
const LAP=ROAD_LENGTH/CRUISE+RAMP
const OPEN=.55
const BOARD=2.38
const WAIT=Vector2(-12.39,9.61)
const DOOR=Neighborhood.BUS_DOOR
# Walk through the far doorway until even tall ears are behind the roof.
const INSIDE=Vector2(BERTH.x+.2,DOOR.y)
var actors:Array[Dictionary]=[]
var motion=Motion.new()
var elapsed=0.0
var wheel_travel=0.0
var position=Vector2(LANE,BERTH.y+16.)
var heading=Vector2.UP
var indicator=0
var braking=false
# Signed time from standstill, with the extra half ramp at each end.
var travel=-(16./CRUISE+RAMP*.5)
var dwell=0.
var visit=0
var approach=[Vector2(WALK_X,Street.Z_MIN),Vector2(WALK_X,7.),WAIT]
var board=turn_path(WAIT,Vector2(WAIT.x,DOOR.y),DOOR)+[INSIDE]
var exit_path=[INSIDE]+turn_path(DOOR,Vector2(WALK_X,DOOR.y),Vector2(WALK_X,Street.Z_MAX))
var crossing_time=route_duration(board)
var exit_time=route_duration(exit_path)
var approach_time=route_duration(approach)
var closing=BOARD+crossing_time+.55

func _init():
	for i in range(COUNT):
		actors.append({
			"key":"bus_stop_%s"%i,"appearance":400+i,
			"state":["waiting","approaching","aboard"][i],
			"position":[WAIT,Vector2(WALK_X,-65),INSIDE][i],
			"heading":Vector2.DOWN if i==1 else Vector2.RIGHT,
			"visible":i!=2,"seconds":0.})

	actors[1].seconds=(actors[1].position.y-Street.Z_MIN)/SPEED

# Let a through car clear the whole rear overhang before committing. Leave
# room behind for the distance lost to BOTH ramps on the next circuit.
func _gap_clear(cars:Array)->bool:
	for car in cars:
		if car.direction<0 and car.position.y>BERTH.y-6. and car.position.y<BERTH.y+18.:
			return false
	return true

func _drive(delta:float,lane_time:float,cars:Array):
	if travel<0.:
		var moving=minf(-travel,lane_time)
		travel+=moving
		if lane_time>0.:delta*=1.-moving/lane_time
		lane_time-=moving
	if travel==0.:
		var waiting=minf(delta,maxf(0.,closing+.65-dwell))
		dwell+=waiting
		if delta>0.:lane_time*=1.-waiting/delta
		if dwell<closing+.65 or not _gap_clear(cars):lane_time=0.
	if lane_time>0.:
		travel+=lane_time
		if travel>=LAP*.5:
			travel-=LAP
			visit+=1
			dwell=0.
	var previous=position
	var t=absf(travel)
	var distance=CRUISE*(t*t/(2.*RAMP) if t<RAMP else t-RAMP*.5)
	var u=clampf(distance/TURN,0.,1.)
	position=Vector2(lerpf(BERTH.x,LANE,smoothstep(0.,1.,u)),wrapf(BERTH.y-signf(travel)*distance,Extent.STREET_Z_MIN,Extent.STREET_Z_MAX))
	var displacement=position-previous
	displacement.y=wrapf(displacement.y,-ROAD_LENGTH*.5,ROAD_LENGTH*.5)
	wheel_travel+=displacement.length()
	# Straighten the long body before the rear wheels reach the curved curb.
	var slope=(LANE-BERTH.x)*6.*u*(1.-u)/TURN*minf(1.,distance/5.8)
	heading=Vector2(signf(travel)*slope,-1.).normalized()
	braking=travel<=0. and t<RAMP
	indicator=0
	if fmod(elapsed,.8)<.43:
		if travel<0. and distance<TURN+2.:indicator=-1
		if (travel==0. and dwell>=closing) or (travel>0. and distance<TURN):indicator=1

func draw(a):
	Neighborhood.draw_bus(a,position,heading,braking,indicator,wheel_travel)

static func turn_path(start:Vector2,corner:Vector2,end:Vector2)->Array:
	var points=[start]
	var a=corner.move_toward(start,.55)
	var b=corner.move_toward(end,.55)
	for i in 9:
		var t=i/8.
		points.append(a.lerp(corner,t).lerp(corner.lerp(b,t),t))
	points.append(end)
	return points

static func route_duration(points:Array)->float:
	var distance=0.0
	for i in range(1,points.size()):distance+=(points[i] as Vector2).distance_to(points[i-1])
	return distance/SPEED
static func route_sample(points:Array,seconds:float)->Dictionary:
	var distance=seconds*SPEED
	for i in range(1,points.size()):
		var a:Vector2=points[i-1];var b:Vector2=points[i];var length=a.distance_to(b)
		if distance<=length:return {"position":a.lerp(b,clampf(distance/length,0,1)),"heading":(b-a).normalized()}
		distance-=length
	return {"position":points[-1],"heading":(points[-1]-points[-2]).normalized()}
func _set_actor(actor:Dictionary,index:int,delta:float):
	var state=actor.state
	if state=="aboard" and index==(visit+COUNT-1)%COUNT and dwell>=OPEN:
		actor.state="alighting"
		actor.seconds=dwell-OPEN
	elif state=="waiting" and index==visit%COUNT and dwell>=BOARD:
		actor.state="boarding"
		actor.seconds=dwell-BOARD
	elif state=="waiting" or state=="aboard":return
	else:actor.seconds+=delta
	if actor.state=="alighting" and actor.seconds>=exit_time:
		actor.seconds-=exit_time
		actor.state="approaching"
	var path=board if actor.state=="boarding" else (approach if actor.state=="approaching" else exit_path)
	var sample=route_sample(path,actor.seconds)
	actor.position=sample.position
	actor.heading=sample.heading
	if (actor.state=="approaching" and actor.seconds>=approach_time) or (actor.state=="boarding" and actor.seconds>=crossing_time):
		actor.state="waiting" if actor.state=="approaching" else "aboard"
		actor.heading=Vector2.RIGHT
	actor.visible=actor.state!="aboard"

func area_visible(origin:Vector2,tile:Vector2,view:Rect2)->bool:
	var pad=Neighborhood.STOP_PAD
	var bounds=Rect2(origin+Vector2((pad.position.x-pad.position.y)*tile.x,(pad.position.x+pad.position.y)*tile.y),Vector2.ZERO)
	for x in [pad.position.x,Neighborhood.ROAD_LEFT]:
		for z in [pad.position.y,pad.end.y]:bounds=bounds.expand(origin+Vector2((x-z)*tile.x,(x+z)*tile.y))
	if bounds.grow(110*tile.x/39).intersects(view):return true
	for actor in actors:
		if actor.visible and Street.screen_bounds(actor.position,origin,tile).intersects(view):return true
	return false
func advance(delta:float,origin:Vector2,tile:Vector2,view:Rect2,cars:Array=[],lane_step:float=-1.):
	if not is_finite(delta) or delta<=0 or (lane_step<0. and not area_visible(origin,tile,view)):return
	# Bound coarse review ticks so a whole door exchange cannot be skipped.
	var remaining=delta
	while remaining>0.:
		var step=minf(remaining,.25)
		remaining-=step
		elapsed+=step
		_drive(step,step if lane_step<0. else step*lane_step/(CRUISE*delta),cars)
		for i in actors.size():_set_actor(actors[i],i,step)
	for actor in actors:
		if not actor.visible or not Street.screen_bounds(actor.position,origin,tile).intersects(view.grow(96)):
			motion.remove(actor.key);continue
		motion.update(actor.key,actor.position,delta)
func entries(origin:Vector2,tile:Vector2,view:Rect2,under_roof:bool)->Array[Dictionary]:
	var result:Array[Dictionary]=[]
	for actor in actors:
		if not actor.visible:continue
		# The flag is at the approach end, clear of the rear doorway.
		var behind_sign=actor.position.y<Neighborhood.STOP_SIGN.y+1.5 and actor.position.x<Neighborhood.STOP_SIGN.x
		if (behind_sign or actor.position.x<Neighborhood.SHELTER_ROOF.end.x)!=under_roof:continue
		if Street.screen_bounds(actor.position,origin,tile).intersects(view):result.append(actor)
	result.sort_custom(func(a,b):return a.position.x+a.position.y<b.position.x+b.position.y)
	return result
static func walkable(p:Vector2)->bool:
	var edges=Neighborhood.pavement_edges(p.y)
	if p.x>=edges.x and p.x<=edges.y and p.y>=Street.Z_MIN and p.y<=Street.Z_MAX:return true
	return p.x>=Neighborhood.STOP_CURB and p.x<=INSIDE.x+.01 and p.y>=Neighborhood.BOARDING_GAP.x and p.y<=Neighborhood.BOARDING_GAP.y
static func obstacles()->Array[Rect2]:
	var shapes:Array[Rect2]=[Neighborhood.STOP_BENCH,Rect2(-14.60,4.635,.12,6.38),Rect2(-14.55,4.575,2.175,.12),Rect2(Neighborhood.STOP_SIGN-Vector2(.09,.09),Vector2(.18,.18))]
	for post in Neighborhood.STOP_POSTS:shapes.append(Rect2(post-Vector2(.06,.06),Vector2(.12,.12)))
	return shapes

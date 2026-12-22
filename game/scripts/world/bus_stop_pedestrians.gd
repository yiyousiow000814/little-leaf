extends RefCounted
## Two berths share a single entrance. Overflow waits upstream with the road traffic.
## Distances along the through lane run toward -Z. No cafe simulation state.
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Street=preload("res://scripts/world/street_pedestrians.gd")
const Extent=preload("res://scripts/world/exterior_world_extent.gd")
const Motion=preload("res://scripts/rendering/illustrated_motion.gd")
const MAIN_COUNT=8
const COUNT=MAIN_COUNT+4
const PAIR_PERIOD=3
const FOLLOW_DELAY=1.4
const OFFSET=Neighborhood.BERTH_OFFSET
const SPEED=1.32
const WALK_X=-16.59
const LANE=Neighborhood.Parking.FAR_END.x
const CRUISE=Neighborhood.Parking.CAR_SPEED
const BERTH=Neighborhood.BUS_POSITION
const Turn=preload("res://scripts/rendering/coach_turn.gd")
const REAR_OFFSET=1.899*Neighborhood.COACH_SCALE
# Every driver enters at the upstream end of the bay, then rolls
# straight to the assigned berth. All three use the same departure arc.
const ENTRY_Z=BERTH.y+OFFSET.y
# Queue on the approach at the same pitch as the two docked coaches.
# The nose stays behind the painted line, with no third boarding point.
const HOLD_Z=ENTRY_Z+OFFSET.y
# The rear coach has to roll visibly before the next driver reacts.
const PULL_AWAY=.16
const FOLLOW_GAP=1.5
const START_Z=ENTRY_Z+25.4
const EXTRA_PERIOD=PAIR_PERIOD*2
const EXTRA_HEADWAY=30.5
var turn_distance=ENTRY_Z-START_Z
var turn=Turn.new()
class FollowingCoach:
	var turn=Turn.new()
	var position=Vector2(LANE,START_Z+OFFSET.y+FOLLOW_DELAY*CRUISE)
	var wheel_travel=Vector2.ZERO
	var heading=Vector2.UP
	var braking=false
	var indicator=0
	var turn_distance=-24.
	var travel=0.
	var dwell=0.
var follower=FollowingCoach.new()
var rear_exchange=-1
var extra:FollowingCoach
var extra_visit=-1
var extra_exchange=-1
var held=false
var leaving_line=false
var roll_time=0.
const LINE_RUN=HOLD_Z-BERTH.y
const RUN_SECONDS=LINE_RUN/CRUISE+RAMP

func paired()->bool:
	return visit%PAIR_PERIOD==0
const RAMP=4.0
const ROAD_LENGTH=Extent.STREET_Z_MAX-Extent.STREET_Z_MIN
const LAP=ROAD_LENGTH/CRUISE+RAMP
const OPEN=.55
const BOARD=.87
const SPACING=1.24
const INTERVAL=1.19
const WAIT=Vector2(Neighborhood.STOP_CURB-.46,Neighborhood.BUS_DOOR.y)
const DOOR=Neighborhood.BUS_DOOR
# Walk through the far doorway until even tall ears are behind the roof.
const INSIDE=Vector2(BERTH.x+.2,DOOR.y)
const EXIT=BERTH+Vector2(-.93,.015)*Neighborhood.COACH_SCALE
const EXIT_INSIDE=Vector2(INSIDE.x,EXIT.y)
var actors:Array[Dictionary]=[]
var motion=Motion.new()
var elapsed=0.0
var wheel_travel=Vector2.ZERO
var position=Vector2(LANE,START_Z)
var heading=Vector2.UP
var indicator=0
var braking=false
# Signed time from standstill, with the extra half ramp at each end.
var travel=-((START_Z-BERTH.y)/CRUISE+RAMP*.5)
var dwell=0.
var visit=0
var board=[WAIT,DOOR,INSIDE]
var exit_path=[EXIT_INSIDE]+turn_path(EXIT,Vector2(WALK_X,EXIT.y),Vector2(WALK_X,EXIT.y+3.9))+[Vector2(WALK_X,Neighborhood.STOP_PAD.end.y+1.),Vector2(WALK_X,Neighborhood.STOP_PAD.end.y+8.),Vector2(-13.71,Neighborhood.STOP_APPROACH.y-1.5),Vector2(-13.71,Street.Z_MAX)]
var crossing_time=route_duration(board)
var exit_time=route_duration(exit_path)
var closing=BOARD+crossing_time+INTERVAL+.55
var last_exchange=-1

var rear_board=[WAIT+OFFSET,DOOR+OFFSET,INSIDE+OFFSET]
var rear_exit=[EXIT_INSIDE+OFFSET]+turn_path(EXIT+OFFSET,Vector2(WALK_X,EXIT.y+OFFSET.y),Vector2(WALK_X,EXIT.y+OFFSET.y+2.9))+exit_path.slice(-4)

func _init():
	for i in COUNT:
		var second=i>=MAIN_COUNT
		var slot=i-MAIN_COUNT if second else i
		var waiting=slot<(2 if second else 3)
		actors.append({
			"key":"bus_stop_%s"%i,"appearance":400+i,
			"rear":second,"state":"waiting" if waiting else "reserve",
			"position":WAIT+Vector2.DOWN*SPACING*slot+(OFFSET if second else Vector2.ZERO),
			"heading":Vector2.RIGHT,"visible":waiting,"seconds":0.})

# Let a through car clear the whole rear overhang before committing. Leave
# room behind for the distance lost to BOTH ramps on the next circuit.
func _gap_clear(cars:Array,single:bool=false)->bool:
	# Account for the full convoy now, or reserve enough room after
	# acceleration for the additional coach entering on the next circuit.
	var required=Neighborhood.BUS_REAR+17.25
	if single:required=Neighborhood.BUS_REAR+14.
	elif (visit+1)%EXTRA_PERIOD==0:required=EXTRA_HEADWAY+22.
	elif paired():required=OFFSET.y+FOLLOW_DELAY*CRUISE+16.
	elif (visit+1)%PAIR_PERIOD==0:required=31.
	for car in cars:
		if car.direction<0 and car.position.y>BERTH.y-9. and car.position.y<BERTH.y+required:
			return false
	return true

func _drive(delta:float,lane_time:float,cars:Array):
	var road_delta=lane_time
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
	_pose(self,BERTH,travel,dwell)
	if paired():
		# The rear driver stops later, then waits for the leader to move.
		follower.travel=travel-FOLLOW_DELAY if travel<0. else (minf(0.,dwell-FOLLOW_DELAY) if travel==0. else maxf(0.,travel-FOLLOW_DELAY))
		follower.dwell=maxf(0.,dwell-FOLLOW_DELAY)+clampf(travel,0.,FOLLOW_DELAY)
		_pose(follower,BERTH+OFFSET,follower.travel,follower.dwell)

	_extra_step(road_delta,cars)

# Follow the second coach as soon as it rolls. Both use the same ramp,
# so the gap grows while the front coach moves out and the next turns in.
func _extra_step(dt:float,cars:Array):
	if extra==null and visit%EXTRA_PERIOD==0 and visit!=extra_visit and travel<0.:
		var z=BERTH.y+CRUISE*(-travel-RAMP*.5)+EXTRA_HEADWAY
		if z<=Extent.STREET_Z_MAX and z>=HOLD_Z:
			extra=FollowingCoach.new()
			extra_visit=visit
			extra.position=Vector2(LANE,z)
			extra.travel=-((z-HOLD_Z)/CRUISE+RAMP*.5)
			dt=0. # The leader has already advanced for this tick.
			held=false
			leaving_line=false
			roll_time=0.
	if extra==null:return
	if not leaving_line:
		extra.travel=minf(0.,extra.travel+dt)
		held=extra.travel==0.
		_place(extra,HOLD_Z+_distance(absf(extra.travel)),extra.travel,0.)
		if not held or follower.travel<=0. or ENTRY_Z-follower.position.y<PULL_AWAY:return
		var gap=extra.position.y-follower.position.y-2.*Neighborhood.BUS_HALF.length()
		if gap>=FOLLOW_GAP:
			leaving_line=true
			held=false
			extra.travel=-RUN_SECONDS
		return
	if extra.travel<0.:
		roll_time+=dt
		extra.travel=minf(0.,extra.travel+dt)
	elif extra.travel==0.:
		extra.dwell+=dt
		if extra.dwell>=OPEN and extra_exchange!=extra_visit:
			extra_exchange=extra_visit
			_exchange(false,true)
		if extra.dwell>=closing+.65 and _gap_clear(cars,true):extra.travel=dt
	else:extra.travel+=dt
	if extra.travel>0. and BERTH.y-_distance(extra.travel)<Extent.STREET_Z_MIN:
		extra=null
		return
	if roll_time<RAMP:_place(extra,HOLD_Z-_distance(roll_time),extra.travel,0.)
	else:_pose(extra,BERTH,extra.travel,extra.dwell)

static func _distance(t:float)->float:
	return CRUISE*(t*t/(2.*RAMP) if t<RAMP else t-RAMP*.5)

func _pose(bus,berth:Vector2,clock:float,standing:float):
	_place(bus,berth.y-signf(clock)*_distance(absf(clock)),clock,standing)

func _place(bus,z:float,clock:float,standing:float):
	var previous:Vector2=bus.position
	var previous_axis:Vector2=bus.heading
	var t=absf(clock)
	var bend=minf(0.,ENTRY_Z-z) if clock<=0. else maxf(0.,BERTH.y-z)
	bus.turn_distance=bend
	var rear=Turn.rear_pose(bend)
	bus.heading=Vector2.UP.rotated(rear.y)
	bus.position=Vector2(BERTH.x+rear.x,z)+(bus.heading-Vector2.UP)*REAR_OFFSET
	bus.position.y=wrapf(bus.position.y,Extent.STREET_Z_MIN,Extent.STREET_Z_MAX)
	var displacement:Vector2=bus.position-previous
	displacement.y=wrapf(displacement.y,-ROAD_LENGTH*.5,ROAD_LENGTH*.5)
	var change:Vector2=(bus.heading-previous_axis)*Neighborhood.COACH_SCALE
	var side=displacement-change.orthogonal()*.813
	bus.wheel_travel+=Vector2((side+change*1.375).length(),(side-change*1.899).length())
	bus.braking=clock<=0. and t<RAMP
	bus.indicator=0
	if fmod(elapsed,.8)<.43:
		if clock<0. and -bend<Turn.ARRIVAL[-1]+2.:bus.indicator=-1
		if (clock==0. and standing>=closing) or (clock>0. and bend<Turn.DEPARTURE[-1]):bus.indicator=1

func draw(a):
	_draw_coach(a,self,visit)
	if paired():_draw_coach(a,follower,visit+1)
	if extra!=null:_draw_coach(a,extra,extra_visit+2)

func _draw_coach(a,bus,route:int):
	var distance:float=bus.turn_distance
	if a.has_method("render_bounds_visible"):
		var center=a.iso(bus.position.x,bus.position.y)
		var rect=Rect2(center-Turn.PIVOT*a.ui_scale*a.zoom*Neighborhood.COACH_SCALE/1.2,Turn.CELL*a.ui_scale*a.zoom*Neighborhood.COACH_SCALE/1.2)
		if not a.render_bounds_visible(rect.grow(6.)):return
	var sheet=bus.turn.update_page(Neighborhood.COACHES[route%Neighborhood.COACHES.size()],distance)
	Neighborhood.draw_bus(a,bus.position,bus.heading,bus.braking,bus.indicator,bus.wheel_travel,route,sheet,distance)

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
func _exchange(second:bool=false,third:bool=false):
	# Board up to two people. Any remaining rider moves to the door.
	if second:rear_exchange=visit
	elif not third:last_exchange=visit
	var boarding=rear_board if second else board
	var queue=actors.filter(func(row):return row.rear==second and row.state=="waiting")
	queue.sort_custom(func(a,b):return a.position.y<b.position.y)
	var free=actors.filter(func(row):return row.rear==second and row.state=="reserve")
	for i in mini(2,free.size()):
		_start(free[i],"alighting",rear_exit if second else exit_path,INTERVAL*i)
	for i in queue.size():
		var rider=queue[i]
		if i<2:
			_start(rider,"boarding",boarding if i==0 else [rider.position]+boarding,BOARD-OPEN+i*(INTERVAL-SPACING/SPEED))
		else:
			_start(rider,"shuffling",[rider.position,WAIT],1.4)
	if second or (not third and extra_visit==visit):return
	# Recent alighters can still be on the sidewalk. Refill from the
	# first vacant slot, even when only two people made this departure.
	var left=maxi(0,queue.size()-2)
	var arrivals=mini(3-left,free.size()-2)
	var interval=INTERVAL+.85 if left==0 else INTERVAL
	for i in arrivals:
		_approach(free[i+2],WAIT+Vector2.DOWN*SPACING*(left+i),interval*i)
	if not third and (visit+1)%PAIR_PERIOD==0:
		for i in 2:_approach(actors[MAIN_COUNT+i],WAIT+OFFSET+Vector2.DOWN*SPACING*i,interval*arrivals+INTERVAL*i)

func _approach(rider:Dictionary,target:Vector2,delay:float):
	_start(rider,"approaching",[Vector2(-13.71,-32.),Vector2(-13.71,Neighborhood.STOP_APPROACH.x+3.),Vector2(-16.79,Neighborhood.STOP_PAD.position.y-.3),Vector2(-16.885,WAIT.y-.44),Vector2(-17.75,WAIT.y-.27),Vector2(-17.75,maxf(WAIT.y-.2,target.y-.48)),target],delay)

func _start(actor:Dictionary,state:String,path:Array,delay:float):
	actor.state=state
	actor.path=path
	actor.seconds=-delay
	actor.duration=route_duration(path)
	actor.position=path[0]

func _set_actor(actor:Dictionary,delta:float):
	if actor.state in ["waiting","reserve"]:return
	actor.seconds+=delta
	if actor.seconds<0.:return
	var sample=route_sample(actor.path,actor.seconds)
	actor.position=sample.position
	actor.heading=sample.heading
	actor.visible=true
	if actor.seconds>=actor.duration:
		actor.visible=actor.state in ["shuffling","approaching"]
		actor.state="waiting" if actor.visible else "reserve"
		actor.heading=Vector2.RIGHT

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
		if travel==0. and dwell>=OPEN and last_exchange!=visit:_exchange()
		if paired() and follower.travel==0. and follower.dwell>=OPEN and rear_exchange!=visit:_exchange(true)
		for actor in actors:_set_actor(actor,step)
	for actor in actors:
		if not actor.visible or not Street.screen_bounds(actor.position,origin,tile).intersects(view.grow(96)):
			motion.remove(actor.key);continue
		motion.update(actor.key,actor.position,delta)
func entries(origin:Vector2,tile:Vector2,view:Rect2,under_roof:bool)->Array[Dictionary]:
	var result:Array[Dictionary]=[]
	for actor in actors:
		if not actor.visible:continue
		# The badge shares the canopy's depth, with no freestanding pole.
		if (actor.position.x<Neighborhood.SHELTER_ROOF.end.x)!=under_roof:continue
		if Street.screen_bounds(actor.position,origin,tile).intersects(view):result.append(actor)
	result.sort_custom(func(a,b):return a.position.x+a.position.y<b.position.x+b.position.y)
	return result
static func walkable(p:Vector2)->bool:
	var edges=Neighborhood.pavement_edges(p.y)
	if p.x>=edges.x and p.x<=edges.y and p.y>=Street.Z_MIN and p.y<=Street.Z_MAX:return true
	return p.x>=Neighborhood.STOP_CURB and p.x<=INSIDE.x+.01 and p.y>=Neighborhood.BOARDING_GAP.x and p.y<=Neighborhood.BOARDING_GAP.y
static func obstacles()->Array[Rect2]:
	var posts=Neighborhood.STOP_POSTS
	var shapes:Array[Rect2]=[Rect2(posts[0],posts[1]-posts[0]).grow(.06),Rect2(posts[0],posts[2]-posts[0]).grow(.06)]
	shapes.append_array(Neighborhood.STOP_BENCHES)
	for post in Neighborhood.STOP_POSTS:shapes.append(Rect2(post-Vector2(.06,.06),Vector2(.12,.12)))
	return shapes

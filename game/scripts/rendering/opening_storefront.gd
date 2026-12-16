extends RefCounted
## A leaf crosses the lens between the title sky and the live room.
const LEAF = preload("res://assets/effects/opening_leaf.png")
const Layout = preload("res://scripts/gameplay/cafe_footprint.gd")
const CLOSE = preload("res://assets/effects/leaf_close.png")
const CUT = 4.22
const END = 5.14


func matches(model) -> bool:
	if model.width != Layout.WIDTH or model.depth != Layout.DEPTH or not model.owned_parcels.is_empty():return false
	var openings = model.wall_openings()
	if openings.size()!=1:return false
	var entry = openings[0]
	if entry.kind!="door" or not is_equal_approx(entry.width,Layout.DOOR_WIDTH):return false
	var door: Vector2 = (entry.a+entry.b)*.5
	return door.is_equal_approx(Vector2(0,Layout.DOOR_CENTER)) and is_zero_approx(entry.a.x)

# Wind carries the blade into a single bank. Keep the same position,
# angle and projected velocity through the atlas-to-near handoff.
const RELEASE = 1.25
const NEAR = 2.88
const TURN = 3.24

func pass_pose(view: Vector2,time: float,stem = null) -> Transform2D:
	var dt = time-CUT
	var fly = clampf((time-RELEASE)/(TURN-RELEASE),0,1)
	var start = Vector2(.72,.61) if stem == null else stem/view
	var turn = Vector2(.19,.38)
	var center: Vector2
	if time<TURN:
		center = start.bezier_interpolate(Vector2(.68,.87),Vector2(.19,.61),turn,fly)
	else:
		var u = (time-TURN)/(CUT-TURN)
		# Extrapolate past the lens in the same direction.
		center = turn.bezier_interpolate(Vector2(.19,.38-.23*(CUT-TURN)/(TURN-RELEASE)),Vector2(.281,.235),Vector2(.5,.5),minf(1,u))
		if dt>0: center += Vector2(.657,.795)*dt/(CUT-TURN)+Vector2(.68,1.38)*dt*dt
	var bank = smoothstep(RELEASE,TURN,time)
	var angle = -.38+.48*sin(2*PI*fly-.42)*(1-bank)+.61*sin(PI*bank)
	angle += .23*sin(PI*(CUT-time)/(CUT-TURN))*smoothstep(2.65,3.48,time)
	var initial = minf(view.x*.084,view.y*.092)
	var diameter = maxf(view.x*2.87,view.y*4.48)
	var depth = pow(smoothstep(RELEASE,CUT,time),2.05)
	var span = initial*pow(diameter/initial,depth)/(1+2.9*maxf(dt,0)*maxf(dt,0))
	var pivot = center*view+Vector2(0,.095*span).rotated(angle)
	return Transform2D(angle,Vector2.ONE*span,0,pivot)

func draw_leaf(canvas,view:Vector2,time:float,stem:Vector2):
	var flight = pass_pose(view,time,stem)
	canvas.draw_set_transform_matrix(flight)
	var dest = Rect2(-.5,-.5,1,1)
	if time>=NEAR:
		canvas.draw_texture_rect(CLOSE,dest,false)
	else:
		var t = clampf((time-RELEASE)/(NEAR-RELEASE),0,1)
		var pose = roundi(14+12*sin(TAU*t-.5)*(1-smoothstep(.38,.96,t)))
		var tile = Vector2(pose%6,floori(pose/6.0))*128
		var alpha = smoothstep(0,.14,t)
		canvas.draw_texture_rect_region(LEAF,dest,Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

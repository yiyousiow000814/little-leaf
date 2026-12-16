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

# The same pose as tile 14, rebaked for the near pass. Align its opaque
# centre, not the atlas centre, to the lens when switching perspectives.
func pass_pose(view: Vector2,time: float) -> Transform2D:
	var start = minf(view.x*.135,view.y*.15)
	var t = clampf((time-2.93)/(CUT-2.93),0,1)
	var u = maxf(0,time-CUT)
	var angle = -.29 + .63*sin(PI*t*t) - .09*t - .84*u
	var diameter = maxf(view.x*2.87,view.y*4.48)
	var depth = pow(smoothstep(0,1,t),4.0)
	var span = lerpf(start,diameter,depth)/(1+4.2*u*u)
	var a = Vector2(.31,.49)
	var center = a.bezier_interpolate(a+Vector2(-.02,-.24),Vector2(.09,.04),Vector2(.5,.5),t*t)
	center += Vector2(.65*u+.7*u*u,1.28*u+.35*u*u)
	var anchor = center*view + Vector2(0,.095*span*depth).rotated(angle)
	return Transform2D(angle,Vector2.ONE*span,0,anchor)

func draw_leaf(canvas,view:Vector2,time:float,stem:Vector2):
	if time>=2.93:
		canvas.draw_set_transform_matrix(pass_pose(view,time))
		canvas.draw_texture_rect(CLOSE,Rect2(-.5,-.5,1,1),false)
		canvas.draw_set_transform_matrix(Transform2D.IDENTITY)
		return
	var t = clampf((time-1.25)/1.68,0,1)
	var progress = smoothstep(0,1,t)
	var center = stem.bezier_interpolate(view*Vector2(.84,.26),view*Vector2(.43,.75),view*Vector2(.31,.49),progress)
	var size = minf(view.x*.135,view.y*.15)*lerpf(.44,1.0,progress)
	var angle = -.29 + (.9*sin(TAU*t-.4)+.36*sin(2*TAU*t))*(1.0-progress)
	var pose = roundi(lerpf(17.5+16*sin(t*TAU-.55),14,smoothstep(.6,1,t)))
	var alpha = smoothstep(0,.11,t)
	canvas.draw_set_transform(center,angle)
	var tile = Vector2(pose%6,floori(pose/6.0))*128
	canvas.draw_texture_rect_region(LEAF,Rect2(-Vector2.ONE*size*.5,Vector2.ONE*size),Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

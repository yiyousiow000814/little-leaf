extends RefCounted
## Street-side establishing shot, only for the matching starter frontage.
const HOUSE = preload("res://assets/exterior/leaf_house.webp")
const LEAF = preload("res://assets/effects/opening_leaf.png")
const Layout = preload("res://scripts/gameplay/cafe_footprint.gd")
# Projected anchors in the Blender bake's 1440 x 960 coordinate system.
const EMBLEM = Vector2(471, 389)
const CLOSE = preload("res://assets/effects/leaf_close.png")
const CUT = 6.22
const END = 7.14


func matches(model) -> bool:
	if model.width != Layout.WIDTH or model.depth != Layout.DEPTH or not model.owned_parcels.is_empty():return false
	var openings = model.wall_openings()
	if openings.size()!=1:return false
	var entry = openings[0]
	if entry.kind!="door" or not is_equal_approx(entry.width,Layout.DOOR_WIDTH):return false
	var door: Vector2 = (entry.a+entry.b)*.5
	return door.is_equal_approx(Vector2(0,Layout.DOOR_CENTER)) and is_zero_approx(entry.a.x)

func framing(view:Vector2,time:float) -> Transform2D:
	var approach = smoothstep(2.12,4.02,time)
	var push = smoothstep(4.96,6.6,time)
	var fit = minf(view.x/1420.0,view.y/974.0)*(.87+.13*approach)
	var unit = fit*(1.0+.70*push)
	var focus = Vector2(view.x*.5,view.y*(1.54-1.04*approach))
	var pivot = Vector2(720,448+100*push)
	var top_left = focus-pivot*unit
	return Transform2D(0,Vector2.ONE*unit,0,top_left)

static func band(canvas,view:Vector2,y:float,end:float,top:Color,bottom:Color):
	if y>=view.y or end<=0 or end<=y:return
	canvas.draw_polygon(PackedVector2Array([Vector2(0,y),Vector2(view.x,y),Vector2(view.x,end),Vector2(0,end)]),PackedColorArray([top,top,bottom,bottom]))

func draw(canvas,view:Vector2,time:float,mist:Texture2D,font:Font):
	var frame = framing(view,time)
	var unit = frame.x.x
	# Only paint scenery outside the opaque centre of the baked façade.
	var left = (frame*Vector2(630,495)).x
	var right = (frame*Vector2(810,495)).x
	var lintel = (frame*Vector2(630,495)).y
	var sill = (frame*Vector2(630,777)).y
	var ground = (frame*Vector2(0,725)).y
	var sky = Color(.8,.89,.91)
	var horizon = Color(.99,.94,.77)
	var split = sky.lerp(horizon,clampf(lintel/maxf(ground,.01),0,1))
	band(canvas,view,0,lintel,sky,split)
	var curb = ground+173*unit
	var near = Color(.77,.75,.58)
	var far = Color(.91,.87,.71)
	var step = near.lerp(far,52.0/173.0)
	for edge in [Vector2(0,left),Vector2(right,view.x)]:
		if edge.y<=edge.x:continue
		canvas.draw_set_transform(Vector2(edge.x,0))
		var strip = Vector2(edge.y-edge.x,view.y)
		band(canvas,strip,lintel,ground,split,horizon)
		band(canvas,strip,ground,sill,near,step)
	canvas.draw_set_transform(Vector2.ZERO)
	# Skip trees behind the opaque middle bays. Their maximum radius is
	# 217 units. Keep their silhouettes clear of the entire doorway.
	if ground < view.y+260*unit and ground+235*unit>0:
		for i in 17:
			var w = (164+53*cos(i*2.9))*unit
			var center = Vector2(view.x*i/16.0,ground+18*unit)
			if center.x+w>left and center.x-w<right:continue
			canvas.draw_circle(center,w,Color(.64,.76,.51),true,-1,true)
			canvas.draw_circle(center+Vector2(17,44)*unit,w*.78,Color(.52,.68,.44),true,-1,true)
	band(canvas,view,sill,curb,step,far)
	band(canvas,view,curb,curb+17*unit,Color(.71,.68,.54),Color(.62,.60,.48))
	band(canvas,view,curb+17*unit,view.y,Color(.52,.58,.52),Color(.59,.64,.57))
	canvas.draw_set_transform_matrix(frame)
	if sill<view.y and curb>0:
		for i in range(-15,16):
			if i==0:continue
			canvas.draw_line(Vector2(720+137*i,725),Vector2(720+153*i,898),Color(.52,.49,.32,.33),2,true)
		canvas.draw_texture_rect_region(mist,Rect2(-70,777,1580,118),Rect2(0,mist.get_height()*84.0/202.0,mist.get_width(),mist.get_height()*118.0/202.0),Color(.25,.20,.12,.53))
	canvas.draw_texture(HOUSE,Vector2.ZERO)
	if (frame*Vector2(0,584)).y < 0:
		canvas.draw_set_transform_matrix(Transform2D.IDENTITY)
		return
	# Keep the type separate from the roof and leave the left bay for the leaf.
	var label = "Little Leaf"
	canvas.draw_string(font,Vector2(541,426),label,HORIZONTAL_ALIGNMENT_CENTER,501,99,Color(.08,.16,.12))
	canvas.draw_string(font,Vector2(541,420),label,HORIZONTAL_ALIGNMENT_CENTER,501,99,Color(1,.925,.714))
	for x in [588,852]:
		var glow = .37+.045*sin(5*time+x)
		canvas.draw_texture_rect(mist,Rect2(x-65,449,130,130),false,Color(1,.75,.28,glow))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

# The same pose as tile 14, rebaked for the near pass. Align its opaque
# centre, not the atlas centre, to the lens when switching perspectives.
func pass_pose(view: Vector2,time: float) -> Transform2D:
	var start = framing(view,4.93)
	var t = clampf((time-4.93)/(CUT-4.93),0,1)
	var u = maxf(0,time-CUT)
	var angle = -.29 + .63*sin(PI*t*t) - .09*t - .84*u
	var diameter = maxf(view.x*2.87,view.y*4.48)
	var depth = pow(smoothstep(0,1,t),4.0)
	var span = lerpf(122*start.x.x,diameter,depth)/(1+4.2*u*u)
	var a = (start*EMBLEM)/view
	var center = a.bezier_interpolate(a+Vector2(-.02,-.24),Vector2(.09,.04),Vector2(.5,.5),t*t)
	center += Vector2(.65*u+.7*u*u,1.28*u+.35*u*u)
	var anchor = center*view + Vector2(0,.095*span*depth).rotated(angle)
	return Transform2D(angle,Vector2.ONE*span,0,anchor)

func draw_leaf(canvas,view:Vector2,time:float,stem:Vector2):
	if time>=4.93:
		canvas.draw_set_transform_matrix(pass_pose(view,time))
		canvas.draw_texture_rect(CLOSE,Rect2(-.5,-.5,1,1),false)
		canvas.draw_set_transform_matrix(Transform2D.IDENTITY)
		return
	var frame = framing(view,time)
	if (frame*EMBLEM).y < -70*frame.x.x:return
	var t = clampf((time-1.25)/3.29,0,1)
	var bank = smoothstep(0,.64,t)
	var settle = smoothstep(.61,1,t)
	var bounce = sin(PI*smoothstep(4.54,4.89,time))
	var wind = Vector2(view.x*.29,view.y*(.29+.074*sin(TAU*t+.25)))
	var center = stem.lerp(wind,bank)
	center.x += view.x*.085*sin(TAU*t*1.5)*sin(PI*t)
	center.y += view.y*.087*sin(t*TAU)*sin(PI*t)
	center = center.lerp(frame*EMBLEM,settle)
	center.y -= frame.x.x*8*bounce
	var size = lerpf(minf(view.x*.18,view.y*.14)*(.46+.6*bank),frame.x.x*122,settle)*(1+.065*bounce)
	var angle = lerpf(-.45+sin(TAU*t*1.55),-.29,settle)+bounce*.09
	var pose = roundi(lerpf(17.5+17.49*sin(t*TAU*1.64-.55),14,settle))
	var alpha = smoothstep(0,.11,t)
	canvas.draw_set_transform(center,angle)
	var tile = Vector2(pose%6,floori(pose/6.0))*128
	canvas.draw_texture_rect_region(LEAF,Rect2(-Vector2.ONE*size*.5,Vector2.ONE*size),Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

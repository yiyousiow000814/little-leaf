extends RefCounted
## Street-side establishing shot, only for the matching starter frontage.
const HOUSE = preload("res://assets/exterior/leaf_house.webp")
const LEAF = preload("res://assets/effects/opening_leaf.png")
const Layout = preload("res://scripts/gameplay/cafe_footprint.gd")
# Projected anchors in the Blender bake's 1440 x 960 coordinate system.
const EMBLEM = Vector2(471, 389)
const THRESHOLD = Vector2(720, 797)
const END = 6.32
var door: Vector2

func matches(model) -> bool:
	if model.width != Layout.WIDTH or model.depth != Layout.DEPTH or not model.owned_parcels.is_empty():return false
	if model.wall_attachments.size()!=1:return false
	var entry = model.wall_attachments[0]
	if entry.kind!="door" or entry.host_id!="shell:west" or not is_equal_approx(entry.offset,Layout.DOOR_CENTER) or not is_equal_approx(entry.width,Layout.DOOR_WIDTH):return false
	door = Vector2(0,entry.offset)
	return true

func framing(view:Vector2,time:float,landing:Vector2) -> Transform2D:
	var approach = smoothstep(2.12,4.02,time)
	var enter = smoothstep(5.02,END,time)
	var unit = minf(view.x/1420.0,view.y/974.0)*(.87+.13*approach+.52*enter)
	var focus = Vector2(view.x*.5,view.y*(1.54-1.04*approach))
	var top_left = (focus-Vector2(720,448)*unit).lerp(landing-THRESHOLD*unit,enter)
	return Transform2D(0,Vector2.ONE*unit,0,top_left)

static func band(canvas,view:Vector2,y:float,end:float,top:Color,bottom:Color):
	if y>=view.y or end<=0 or end<=y:return
	canvas.draw_polygon(PackedVector2Array([Vector2(0,y),Vector2(view.x,y),Vector2(view.x,end),Vector2(0,end)]),PackedColorArray([top,top,bottom,bottom]))

func draw(canvas,view:Vector2,time:float,landing:Vector2,mist:Texture2D,font:Font):
	var frame = framing(view,time,landing)
	var unit = frame.x.x
	var opacity = 1.0-smoothstep(5.40,END,time)
	var haze = 1.0-smoothstep(5.12,6.13,time)
	var ground = (frame*Vector2(0,725)).y
	var sky = Color(.8,.89,.91,haze)
	band(canvas,view,0,ground,sky,Color(.99,.94,.77,haze))
	# Greenery beyond the pavement. Keep the skyline free of other buildings.
	if ground < view.y+260*unit:
		for i in 17:
			var w = (164+53*cos(i*2.9))*unit
			var center = Vector2(view.x*i/16.0,ground+18*unit)
			canvas.draw_circle(center,w,Color(.64,.76,.51,haze),true,-1,true)
			canvas.draw_circle(center+Vector2(17,44)*unit,w*.78,Color(.52,.68,.44,haze),true,-1,true)
	var curb = ground+173*unit
	band(canvas,view,ground,curb,Color(.77,.75,.58,haze),Color(.91,.87,.71,haze))
	band(canvas,view,curb,curb+17*unit,Color(.71,.68,.54,haze),Color(.62,.60,.48,haze))
	band(canvas,view,curb+17*unit,view.y,Color(.52,.58,.52,haze),Color(.59,.64,.57,haze))
	canvas.draw_set_transform_matrix(frame)
	for i in range(-15,16):
		canvas.draw_line(Vector2(720+137*i,725),Vector2(720+153*i,898),Color(.52,.49,.32,haze*.33),2,true)
	canvas.draw_texture_rect(mist,Rect2(-70,693,1580,202),false,Color(.25,.20,.12,haze*.53))
	canvas.draw_texture(HOUSE,Vector2.ZERO,Color(1,1,1,opacity))
	# Keep the type separate from the roof and leave the left bay for the leaf.
	var ink = 1.0-smoothstep(5.35,6.05,time)
	var label = "Little Leaf"
	canvas.draw_string(font,Vector2(541,426),label,HORIZONTAL_ALIGNMENT_CENTER,501,99,Color(.08,.16,.12,ink))
	canvas.draw_string(font,Vector2(541,420),label,HORIZONTAL_ALIGNMENT_CENTER,501,99,Color(1,.925,.714,ink))
	for x in [588,852]:
		var glow = .37+.045*sin(5*time+x)
		canvas.draw_texture_rect(mist,Rect2(x-65,449,130,130),false,Color(1,.75,.28,glow*opacity))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

func draw_leaf(canvas,view:Vector2,time:float,landing:Vector2,stem:Vector2):
	var frame = framing(view,time,landing)
	var t = clampf((time-1.25)/3.29,0,1)
	var bank = smoothstep(0,.64,t)
	var settle = smoothstep(.61,1,t)
	var bounce = sin(PI*smoothstep(4.54,4.89,time))
	var wind = Vector2(view.x*.29,view.y*(.23+.135*sin(TAU*t+.25)))
	var center = stem.lerp(wind,bank)
	center.x += view.x*.085*sin(TAU*t*1.5)*sin(PI*t)
	center.y += view.y*.13*sin(t*TAU)*sin(PI*t)
	center = center.lerp(frame*EMBLEM,settle)
	center.y -= frame.x.x*8*bounce
	var size = lerpf(minf(view.x*.18,view.y*.14)*(.46+.6*bank),frame.x.x*122,settle)*(1+.065*bounce)
	var angle = lerpf(-.45+sin(TAU*t*1.55),-.29,settle)+bounce*.09
	var pose = roundi(lerpf(17.5+17.49*sin(t*TAU*1.64-.55),14,settle))
	var alpha = smoothstep(0,.11,t)*(1.0-smoothstep(5.35,6.05,time))
	canvas.draw_set_transform(center,angle)
	var tile = Vector2(pose%6,floori(pose/6.0))*128
	canvas.draw_texture_rect_region(LEAF,Rect2(-Vector2.ONE*size*.5,Vector2.ONE*size),Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

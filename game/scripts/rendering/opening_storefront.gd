extends RefCounted
## The camera follows one small leaf from the title sky to the lawn.
const LEAF = preload("res://assets/effects/opening_leaf.png")
const BOUGH = preload("res://assets/effects/tea_bough.svg")
const RELEASE = 1.25
const LAND = 5.94
const CLEAR = 5.36

func travel(time: float) -> float:
	return smoothstep(2.82,5.82,time)

func offset(view: Vector2,time: float) -> Vector2:
	return Vector2(0,view.y*1.16*(1.0-travel(time)))

func draw_canopy(canvas,view:Vector2,time:float):
	if time<2.35 or time>CLEAR:return
	var far = smoothstep(2.26,5.36,time)
	var near = smoothstep(2.88,5.06,time)
	for layer in 2:
		var u = near if layer else far
		for side in [-1,1]:
			var left = side<0
			var w = minf(view.x*(.48 if layer else .37),view.y*(.87 if layer else .72))
			var y = 1.20-u*2.26+(.11 if left else -.07)*(1 if layer else -1)
			var height = w*.889
			var root = Vector2(0 if left else view.x,view.y*y+height*.72)
			var tilt = (.09 if left else -.16)+.034*sin(3*time+side+layer)
			var color = Color.WHITE if layer else Color(.86,1,.94,.69)
			canvas.draw_set_transform(root,tilt,Vector2(1 if left else -1,1))
			canvas.draw_texture_rect(BOUGH,Rect2(-w*.12,-height*.72,w,height),false,color)
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

func flight(view:Vector2,time:float,stem:Vector2,target:Vector2) -> Vector2:
	var t = clampf((time-RELEASE)/(LAND-RELEASE),0,1)
	var sway = sin(TAU*1.39*t+.21)
	var center = stem.lerp(target,smoothstep(.06,1,t))
	center.x -= view.x*(.245+.155*sway)*sin(PI*t)*(1.0-smoothstep(.59,1,t))
	center.y += view.y*(.078*sin(t*TAU*2.15)-.136)*sin(PI*t)
	var bounce = clampf((time-LAND)/.26,0,1)
	center += Vector2(view.y*.015*smoothstep(0,1,bounce),-view.y*.012*sin(PI*bounce))
	return center

func draw_leaf(canvas,view:Vector2,time:float,stem:Vector2,target:Vector2):
	if time<RELEASE:return
	var t = clampf((time-RELEASE)/(LAND-RELEASE),0,1)
	var settle = smoothstep(.78,1,t)
	var at = flight(view,time,stem,target)
	var angle = lerpf(-.25+.55*sin(TAU*t*2.65-.65)+.17*cos(TAU*4*t),-.17,settle)
	var span = minf(view.x*.094,view.y*.091)*(.75+.25*sin(t*PI))*(1.0-.61*settle)
	var pose = roundi(lerpf(16+13*sin(TAU*t*2.42-.24),30,settle))
	var tile = Vector2(pose%6,floori(pose/6.0))*128
	var alpha = smoothstep(0,.07,t)
	if settle>.0:
		canvas.draw_set_transform(target+Vector2(0,span*.076),0,Vector2(1,.28))
		canvas.draw_circle(Vector2.ZERO,span*.39,Color(.22,.32,.14,settle*.23),true,-1,true)
	canvas.draw_set_transform(at,angle)
	canvas.draw_texture_rect_region(LEAF,Rect2(-Vector2.ONE*span*.5,Vector2.ONE*span),Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	canvas.draw_set_transform_matrix(Transform2D.IDENTITY)

# Let the tiny prop outlive the title layer. Follow the same patch of
# ground when the player pans and never create a gameplay or save item.
class FallenLeaf extends Node2D:
	var artist
	var world_point: Vector2
	var span: float
	var initial_tile: float
	var age := 0.0
	func _process(delta):
		age += delta
		if age>=4.0 or not is_instance_valid(artist) or artist.game.editing:
			queue_free()
			return
		position = artist.iso(world_point.x,world_point.y)
		scale = Vector2.ONE*(artist.tile.x/initial_tile)
		modulate.a = 1.0-smoothstep(2.5,4.0,age)
	func _draw():
		draw_set_transform(Vector2(-span*.211,span*.076),0,Vector2(1,.28))
		draw_circle(Vector2.ZERO,span*.39,Color(.22,.32,.14,.23),true,-1,true)
		draw_set_transform(Vector2.ZERO,-.17)
		draw_texture_rect_region(LEAF,Rect2(-Vector2.ONE*span*.5,Vector2.ONE*span),Rect2(0,640,128,128))

func leave_on_grass(artist,view:Vector2,depth:float):
	var lawn = artist.iso(7.5,depth+1.35)
	if not Rect2(view*.11,view*.78).has_point(lawn) or artist.tile.x<=0:return
	var prop = FallenLeaf.new()
	prop.artist = artist
	prop.initial_tile = artist.tile.x
	prop.span = minf(view.x*.094,view.y*.091)*.75*.39
	var slide = view.y*.015/(2*artist.tile.x)
	prop.world_point = Vector2(7.5+slide,depth+1.35-slide)
	prop.position = lawn+Vector2(view.y*.015,0)
	artist.add_child(prop)

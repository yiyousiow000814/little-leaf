extends Node2D
## A small permanent door crest. Projection and the flight share one anchor.
const Openings = preload("res://scripts/rendering/illustrated_openings.gd")
const LEAF = preload("res://assets/effects/opening_leaf.png")
const ANGLE = -0.463647609 # Projected west wall, slope -1/2.
const ICON = 30.0
const POSE = 15
var revision := -1
var entrance: Dictionary = {}
var stamped := true

static func tile(index: int) -> Rect2:
	return Rect2((index%6)*128, floori(index/6.0)*128, 128, 128)

func locate(view):
	var model = view.game.model
	if revision != model.revision:
		revision = model.revision
		entrance = {}
		for opening in model.wall_openings():
			if Openings.is_storefront_door(opening) and (entrance.is_empty() or opening.id < entrance.id):
				entrance = opening
	if entrance.is_empty():return Vector2.INF
	var center: Vector2 = (entrance.a+entrance.b)*.5 + Openings.casing_front(entrance.host)
	return view.iso(center.x,center.y,(entrance.top+4.0+128.0)*.5)

func project():
	var view = get_parent()
	var intro = view.game.cafe_intro
	var anchor: Vector2 = locate(view)
	visible = anchor.is_finite() and not view.objects_hidden() and not view.game.editing
	if not visible:return
	var offset := Vector2.ZERO
	if intro != null and intro.active and not intro.preparing:
		offset = intro.render_offset(view.get_viewport_rect().size)
	position = anchor + offset
	scale = Vector2.ONE * view.tile.x / 39.0
	var complete: bool = intro == null or not intro.active or intro.reduced_motion or intro.elapsed >= intro.STAMP_TIME
	if stamped != complete:
		stamped = complete
		queue_redraw()

func _rim(w:float,h:float,drop:float,color:Color):
	var points := PackedVector2Array()
	for i in 32:
		var a := TAU*i/32.0
		var x := w*cos(a)
		points.append(Vector2(x,drop+h*sin(a)-.5*x))
	draw_colored_polygon(points,color)

func _draw():
	_rim(21,12,1.8,Color("64432f"))
	_rim(21,12,0,Color("94623c"))
	_rim(19.7,10.9,0,Color("f5cf89"))
	_rim(18.1,9.4,0,Color("324f41"))
	for side in [-1,1]:
		draw_circle(Vector2(15,-7.5)*side,1.03,Color("f7d694"))
	if stamped:
		draw_set_transform(Vector2.ZERO,ANGLE)
		draw_texture_rect_region(LEAF,Rect2(-Vector2.ONE*ICON*.5,Vector2.ONE*ICON),tile(POSE))

extends RefCounted
const Canvas = preload("res://scripts/rendering/cafe_canvas_draw.gd")
const Frames = preload("res://scripts/rendering/car_frames.gd")
const HONEY = preload("res://assets/exterior/blossom/Honey.png")
const MIST = preload("res://assets/exterior/blossom/Mist.png")
const HEATHER = preload("res://assets/exterior/blossom/Heather.png")
const BRIOCHE = preload("res://assets/exterior/blossom/Brioche.png")
const FLEET = {"a2b3b3":MIST, "ddcdb0":HONEY, "8faa8e":HEATHER, "d98c74":BRIOCHE}

# The two lanes encounter the same fleet in different orders.
const SEQUENCE = ["a2b3b3","d98c74","ddcdb0","ddcdb0","8faa8e","a2b3b3","d98c74","8faa8e"]
static func paint(id:int) -> String:
	return SEQUENCE[posmod(id,SEQUENCE.size())]

static func bounds(artist,at:Vector2) -> Rect2:
	var ground:Vector2 = artist.iso(at.x,at.y)
	var scale:float = ground.y - artist.iso(at.x,at.y,1).y
	return Rect2(ground-Vector2(80,94)*scale,Vector2(160,144)*scale)

static func draw(artist,rect:Rect2,heading:Vector2,paint_key):
	# Camera faces the diagonal. Mirror only the matching opposite view.
	var angle := wrapf(atan2(heading.x,heading.y)-PI*.25,-PI,PI)
	var index := roundi(absf(angle)*float(Frames.COUNT-1)/PI)
	var frame := Frames.region(index)
	var lo := Vector2(frame.position)/Vector2(Frames.SIZE)
	var hi := Vector2(frame.end)/Vector2(Frames.SIZE)
	if angle>0.0:
		var left := lo.x
		lo.x = hi.x
		hi.x = left
	var uv := PackedVector2Array([lo,Vector2(hi.x,lo.y),hi,Vector2(lo.x,hi.y)])
	var points := PackedVector2Array([rect.position,Vector2(rect.end.x,rect.position.y),
		rect.end,Vector2(rect.position.x,rect.end.y)])
	Canvas.draw_polygon(artist,points,PackedColorArray([artist.col(Color.WHITE)]),uv,FLEET.get(paint_key,HONEY))

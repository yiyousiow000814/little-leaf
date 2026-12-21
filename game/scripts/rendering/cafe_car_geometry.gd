extends RefCounted
const Canvas = preload("res://scripts/rendering/cafe_canvas_draw.gd")
const Frames = preload("res://scripts/rendering/car_frames.gd")
const FLEET = {
	"a2b3b3":preload("res://assets/exterior/blossom/Mist.png"),
	"ddcdb0":preload("res://assets/exterior/blossom/Honey.png"),
	"8faa8e":preload("res://assets/exterior/blossom/Heather.png"),
	"d98c74":preload("res://assets/exterior/blossom/Brioche.png"),
	"c75551":preload("res://assets/exterior/blossom/Cherry.png"),
	"6899b4":preload("res://assets/exterior/blossom/Harvest.png"),
	"b49ec5":preload("res://assets/exterior/blossom/Mochi.png"),
	"c29760":preload("res://assets/exterior/blossom/Juniper.png"),
	"f2b644":preload("res://assets/exterior/blossom/Buttercab.png"),
	"6ebca7":preload("res://assets/exterior/blossom/Tide.png"),
}

# Even and odd IDs are the two lanes. Both see all ten finishes.
const SEQUENCE = [
	"b49ec5","a2b3b3", "6899b4","f2b644", "c75551","c29760", "d98c74","6ebca7",
	"ddcdb0","8faa8e", "8faa8e","d98c74", "f2b644","b49ec5", "a2b3b3","ddcdb0",
	"6ebca7","6899b4", "c29760","c75551"
]
static func paint(id:int) -> String:
	return SEQUENCE[posmod(id,SEQUENCE.size())]

static func turn_sheet(paint_key) -> Texture2D:
	var straight:Texture2D = FLEET.get(paint_key,FLEET["ddcdb0"])
	return load(straight.resource_path.get_basename()+"Turn.png")

static func bounds(artist,at:Vector2) -> Rect2:
	var ground:Vector2 = artist.iso(at.x,at.y)
	var scale:float = ground.y - artist.iso(at.x,at.y,1).y
	return Rect2(ground-Vector2(80,94)*scale,Vector2(160,144)*scale)

static func draw(artist,rect:Rect2,heading:Vector2,paint_key):
	# Camera faces the diagonal. Mirror only the matching opposite view.
	var angle := wrapf(atan2(heading.x,heading.y)-PI*.25,-PI,PI)
	var index := roundi(absf(angle)*float(Frames.COUNT-1)/PI)
	var frame := Frames.region(index)
	var texture:Texture2D = FLEET.get(paint_key,FLEET["ddcdb0"])
	if Frames.turn(index):
		# The visit holds the resource. Probes can also draw an isolated pose.
		texture = turn_sheet(paint_key)
	var lo := Vector2(frame.position)/texture.get_size()
	var hi := Vector2(frame.end)/texture.get_size()
	if angle>0.0:
		var left := lo.x
		lo.x = hi.x
		hi.x = left
	var uv := PackedVector2Array([lo,Vector2(hi.x,lo.y),hi,Vector2(lo.x,hi.y)])
	var points := PackedVector2Array([rect.position,Vector2(rect.end.x,rect.position.y),
		rect.end,Vector2(rect.position.x,rect.end.y)])
	Canvas.draw_polygon(artist,points,PackedColorArray([artist.col(Color.WHITE)]),uv,texture)

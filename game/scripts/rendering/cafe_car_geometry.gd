extends RefCounted
const Canvas = preload("res://scripts/rendering/cafe_canvas_draw.gd")
const Frames = preload("res://scripts/rendering/car_frames.gd")
# Order controls the street rotation. Each lane steps by two, so an odd
# number of finishes visits the whole set. Do not preload unused sheets.
const FLEET = {
	"9eab5e":"res://assets/exterior/blossom/Basil.png",
	"f2b644":"res://assets/exterior/blossom/Buttercab.png",
	"77af8c":"res://assets/exterior/blossom/Florist.png",
	"626f91":"res://assets/exterior/blossom/Dusk.png",
	"45796e":"res://assets/exterior/blossom/Rosemary.png",
	"f3b9ca":"res://assets/exterior/blossom/Gelato.png",
	"80596c":"res://assets/exterior/blossom/Plum.png",
	"a6bacc":"res://assets/exterior/blossom/Alpine.png",
	"ddcdb0":"res://assets/exterior/blossom/Honey.png",
	"c45740":"res://assets/exterior/blossom/Postbox.png",
	"4b91a3":"res://assets/exterior/blossom/Lagoon.png",
	"6899b4":"res://assets/exterior/blossom/Harvest.png",
	"bf9059":"res://assets/exterior/blossom/Parcel.png",
	"eaa39e":"res://assets/exterior/blossom/Petal.png",
	"c29760":"res://assets/exterior/blossom/Juniper.png",
	"f2cf91":"res://assets/exterior/blossom/Pearl.png",
	"8faa8e":"res://assets/exterior/blossom/Heather.png",
	"81bdd4":"res://assets/exterior/blossom/Dairy.png",
	"b49ec5":"res://assets/exterior/blossom/Mochi.png",
	"a96a48":"res://assets/exterior/blossom/Timber.png",
	"c75551":"res://assets/exterior/blossom/Cherry.png",
	"d98c74":"res://assets/exterior/blossom/Brioche.png",
	"df893c":"res://assets/exterior/blossom/Toolbox.png",
	"a2b3b3":"res://assets/exterior/blossom/Mist.png",
	"6ebca7":"res://assets/exterior/blossom/Tide.png",
}
static var _paints := FLEET.keys()

static func paint(id:int) -> String:
	return _paints[posmod(id,_paints.size())]

static func road_sheet(paint_key) -> Texture2D:
	return load(FLEET.get(paint_key,FLEET["ddcdb0"]))

static func turn_sheet(paint_key) -> Texture2D:
	var path:String = FLEET.get(paint_key,FLEET["ddcdb0"])
	return load(path.get_basename()+"Turn.png")

static func bounds(artist,at:Vector2) -> Rect2:
	var ground:Vector2 = artist.iso(at.x,at.y)
	var scale:float = ground.y - artist.iso(at.x,at.y,1).y
	return Rect2(ground-Vector2(80,94)*scale,Vector2(160,144)*scale)

static func draw(artist,rect:Rect2,heading:Vector2,paint_key):
	# Camera faces the diagonal. Mirror only the matching opposite view.
	var angle := wrapf(atan2(heading.x,heading.y)-PI*.25,-PI,PI)
	var index := roundi(absf(angle)*float(Frames.COUNT-1)/PI)
	var frame := Frames.region(index)
	var texture := turn_sheet(paint_key) if Frames.turn(index) else road_sheet(paint_key)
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

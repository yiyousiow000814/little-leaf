extends RefCounted
const Canvas = preload("res://scripts/rendering/cafe_canvas_draw.gd")
const Frames = preload("res://scripts/rendering/car_frames.gd")
# Order controls the street rotation. Each lane steps by two, so an odd
# number of finishes visits the whole set. Do not preload unused sheets.
const FLEET = {
	"e47157":"res://assets/exterior/blossom/Sorbet.png",
	"9eab5e":"res://assets/exterior/blossom/Basil.png",
	"79a199":"res://assets/exterior/blossom/Citrus.png",
	"588999":"res://assets/exterior/blossom/River.png",
	"f2b644":"res://assets/exterior/blossom/Buttercab.png",
	"d2a16e":"res://assets/exterior/blossom/Fawn.png",
	"77af8c":"res://assets/exterior/blossom/Florist.png",
	"626f91":"res://assets/exterior/blossom/Dusk.png",
	"885443":"res://assets/exterior/blossom/Roast.png",
	"45796e":"res://assets/exterior/blossom/Rosemary.png",
	"5280b2":"res://assets/exterior/blossom/Comet.png",
	"447663":"res://assets/exterior/blossom/Woody.png",
	"f3b9ca":"res://assets/exterior/blossom/Gelato.png",
	"cc5248":"res://assets/exterior/blossom/Ember.png",
	"78bca8":"res://assets/exterior/blossom/Soda.png",
	"80596c":"res://assets/exterior/blossom/Plum.png",
	"c17a92":"res://assets/exterior/blossom/Lychee.png",
	"a6bacc":"res://assets/exterior/blossom/Alpine.png",
	"ddcdb0":"res://assets/exterior/blossom/Honey.png",
	"e6b43e":"res://assets/exterior/blossom/Sunbeam.png",
	"c45740":"res://assets/exterior/blossom/Postbox.png",
	"835877":"res://assets/exterior/blossom/Library.png",
	"dda064":"res://assets/exterior/blossom/Campfire.png",
	"4b91a3":"res://assets/exterior/blossom/Lagoon.png",
	"6697bf":"res://assets/exterior/blossom/Marina.png",
	"96bcc0":"res://assets/exterior/blossom/Stream.png",
	"6899b4":"res://assets/exterior/blossom/Harvest.png",
	"9c9fc6":"res://assets/exterior/blossom/Sunday.png",
	"bf9059":"res://assets/exterior/blossom/Parcel.png",
	"eaa39e":"res://assets/exterior/blossom/Petal.png",
	"f39f52":"res://assets/exterior/blossom/Hook.png",
	"c29760":"res://assets/exterior/blossom/Juniper.png",
	"94b164":"res://assets/exterior/blossom/Matcha.png",
	"62bcba":"res://assets/exterior/blossom/Gull.png",
	"f2cf91":"res://assets/exterior/blossom/Pearl.png",
	"dc8563":"res://assets/exterior/blossom/Melon.png",
	"698657":"res://assets/exterior/blossom/Scout.png",
	"8faa8e":"res://assets/exterior/blossom/Heather.png",
	"85a773":"res://assets/exterior/blossom/Bales.png",
	"81bdd4":"res://assets/exterior/blossom/Dairy.png",
	"b49ec5":"res://assets/exterior/blossom/Mochi.png",
	"b24e44":"res://assets/exterior/blossom/Auburn.png",
	"a96a48":"res://assets/exterior/blossom/Timber.png",
	"6499ab":"res://assets/exterior/blossom/Mixer.png",
	"e6aa40":"res://assets/exterior/blossom/Checkers.png",
	"c75551":"res://assets/exterior/blossom/Cherry.png",
	"b26743":"res://assets/exterior/blossom/Pretzel.png",
	"90a96d":"res://assets/exterior/blossom/Quarry.png",
	"d98c74":"res://assets/exterior/blossom/Brioche.png",
	"415e77":"res://assets/exterior/blossom/Harbor.png",
	"df893c":"res://assets/exterior/blossom/Toolbox.png",
	"a2b3b3":"res://assets/exterior/blossom/Mist.png",
	"e5a546":"res://assets/exterior/blossom/Nectar.png",
	"6ebca7":"res://assets/exterior/blossom/Tide.png",
	"e8dfcc":"res://assets/exterior/blossom/Clover.png",
}
static var _paints := FLEET.keys()

static func paint(id:int) -> String:
	return _paints[posmod(id,_paints.size())]

static func road_sheet(paint_key) -> Texture2D:
	return load(FLEET.get(paint_key,FLEET["ddcdb0"]))

static func turn_path(paint_key,departing:bool) -> String:
	var path:String = FLEET.get(paint_key,FLEET["ddcdb0"])
	return path.get_basename()+("ExitTurn.png" if departing else "Turn.png")

static func turn_sheet(paint_key,departing:bool) -> Texture2D:
	return load(turn_path(paint_key,departing))

static func bounds(artist,at:Vector2) -> Rect2:
	var ground:Vector2 = artist.iso(at.x,at.y)
	var scale:float = ground.y - artist.iso(at.x,at.y,1).y
	return Rect2(ground-Vector2(80,94)*scale,Vector2(160,144)*scale)

static func draw(artist,rect:Rect2,heading:Vector2,paint_key):
	# Camera faces the diagonal. Keep asymmetric cargo on its real side.
	var angle := wrapf(atan2(heading.x,heading.y)-PI*.25,-PI,PI)
	var index := Frames.nearest(angle)
	var frame := Frames.region(index)
	var page := Frames.page(index)
	var texture := road_sheet(paint_key) if page==Frames.Page.ROAD else turn_sheet(paint_key,page==Frames.Page.DEPARTURE)
	if page!=Frames.Page.ROAD:
		var scale := rect.size/Vector2(Frames.CANVAS)
		rect.position+=Vector2(Frames.TURN_CROP.position)*scale
		rect.size=Vector2(frame.size)*scale
	var lo := Vector2(frame.position)/texture.get_size()
	var hi := Vector2(frame.end)/texture.get_size()
	var uv := PackedVector2Array([lo,Vector2(hi.x,lo.y),hi,Vector2(lo.x,hi.y)])
	var points := PackedVector2Array([rect.position,Vector2(rect.end.x,rect.position.y),
		rect.end,Vector2(rect.position.x,rect.end.y)])
	Canvas.draw_polygon(artist,points,PackedColorArray([artist.col(Color.WHITE)]),uv,texture)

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

# Blender wheel faces in local coordinates (outboard, rear, front, radius).
# Honey and Mist share the Blossom chassis. Keep anchors keyed by paint
# so changing the traffic rotation cannot move an axle.
const BODY_SCALE=1.15
const HUBS={
	"e47157":Vector4(0.619,0.602,-0.602,0.184), # Sorbet
	"9eab5e":Vector4(0.619,0.588,-0.588,0.233), # Basil
	"79a199":Vector4(0.619,0.685,-0.685,0.21), # Citrus
	"588999":Vector4(0.619,0.678,-0.678,0.215), # River
	"f2b644":Vector4(0.619,0.677,-0.677,0.195), # Buttercab
	"d2a16e":Vector4(0.619,0.669,-0.669,0.207), # Fawn
	"77af8c":Vector4(0.619,0.689,-0.689,0.204), # Florist
	"626f91":Vector4(0.619,0.693,-0.693,0.188), # Dusk
	"885443":Vector4(0.619,0.685,-0.685,0.21), # Roast
	"45796e":Vector4(0.619,0.685,-0.685,0.194), # Rosemary
	"5280b2":Vector4(0.619,0.643,-0.643,0.217), # Comet
	"447663":Vector4(0.619,0.68,-0.68,0.194), # Woody
	"f3b9ca":Vector4(0.619,0.689,-0.689,0.204), # Gelato
	"cc5248":Vector4(0.619,0.685,-0.685,0.21), # Ember
	"78bca8":Vector4(0.619,0.685,-0.685,0.21), # Soda
	"80596c":Vector4(0.619,0.668,-0.668,0.194), # Plum
	"c17a92":Vector4(0.619,0.463,-0.463,0.19), # Lychee
	"a6bacc":Vector4(0.619,0.689,-0.689,0.206), # Alpine
	"ddcdb0":Vector4(0.597,0.668,-0.655,0.198), # Honey
	"e6b43e":Vector4(0.619,0.707,-0.707,0.205), # Sunbeam
	"c45740":Vector4(0.619,0.633,-0.633,0.181), # Postbox
	"835877":Vector4(0.619,0.685,-0.685,0.21), # Library
	"dda064":Vector4(0.619,0.685,-0.685,0.209), # Campfire
	"4b91a3":Vector4(0.619,0.649,-0.649,0.188), # Lagoon
	"6697bf":Vector4(0.619,0.685,-0.685,0.21), # Marina
	"96bcc0":Vector4(0.619,0.696,-0.696,0.21), # Stream
	"6899b4":Vector4(0.619,0.674,-0.674,0.211), # Harvest
	"9c9fc6":Vector4(0.619,0.585,-0.585,0.19), # Sunday
	"bf9059":Vector4(0.619,0.689,-0.689,0.204), # Parcel
	"eaa39e":Vector4(0.619,0.534,-0.534,0.182), # Petal
	"f39f52":Vector4(0.619,0.685,-0.685,0.21), # Hook
	"c29760":Vector4(0.619,0.637,-0.637,0.218), # Juniper
	"94b164":Vector4(0.619,0.685,-0.685,0.21), # Matcha
	"62bcba":Vector4(0.619,0.693,-0.693,0.185), # Gull
	"f2cf91":Vector4(0.619,0.443,-0.443,0.162), # Pearl
	"dc8563":Vector4(0.619,0.685,-0.685,0.21), # Melon
	"698657":Vector4(0.619,0.622,-0.622,0.237), # Scout
	"8faa8e":Vector4(0.597,0.668,-0.655,0.198), # Heather
	"85a773":Vector4(0.619,0.685,-0.685,0.21), # Bales
	"81bdd4":Vector4(0.619,0.689,-0.689,0.204), # Dairy
	"b49ec5":Vector4(0.619,0.505,-0.505,0.177), # Mochi
	"b24e44":Vector4(0.619,0.68,-0.68,0.188), # Auburn
	"a96a48":Vector4(0.619,0.689,-0.689,0.204), # Timber
	"6499ab":Vector4(0.619,0.685,-0.685,0.21), # Mixer
	"e6aa40":Vector4(0.619,0.661,-0.661,0.19), # Checkers
	"c75551":Vector4(0.619,0.648,-0.648,0.184), # Cherry
	"b26743":Vector4(0.619,0.685,-0.685,0.21), # Pretzel
	"90a96d":Vector4(0.619,0.685,-0.685,0.21), # Quarry
	"d98c74":Vector4(0.597,0.668,-0.655,0.198), # Brioche
	"415e77":Vector4(0.619,0.699,-0.699,0.209), # Harbor
	"df893c":Vector4(0.619,0.689,-0.689,0.204), # Toolbox
	"a2b3b3":Vector4(0.597,0.668,-0.655,0.198), # Mist
	"e5a546":Vector4(0.619,0.685,-0.685,0.21), # Nectar
	"6ebca7":Vector4(0.619,0.693,-0.693,0.195), # Tide
	"e8dfcc":Vector4(0.619,0.685,-0.685,0.21), # Clover
}
static var hub_texture:Texture2D

# One small shared cutout, independent of paint, exposure and turn pages.
# An offset brass valve breaks the rotational symmetry of the three vents.
static func _hub_texture()->Texture2D:
	if hub_texture!=null:return hub_texture
	var image=Image.create(64,64,true,Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			var p=(Vector2(x,y)-Vector2(31.5,31.5))/32.
			var d=p.length()
			var color=Color("e6d9ba")
			if d<.33:color=Color("697773")
			elif d>.88:color=Color("909e95")
			elif d>.46 and d<.81 and cos(p.angle()*3.)>.08:
				color=Color("475958")
			if p.distance_to(Vector2(.66,0.))<.115:color=Color("f5bd69")
			color.a=clampf((1.-d)*26.,0.,1.)
			image.set_pixel(x,y,color)
	image.generate_mipmaps()
	hub_texture=ImageTexture.create_from_image(image)
	return hub_texture

static func draw_hub(a,center:Vector2,forward:Vector2,up:Vector2,angle:float):
	# Rotate in the wheel plane before projection. At a head-on exposure
	# the rim is hidden and its projected quad would be degenerate.
	if absf(forward.x)<.45 or up.length()<1.5:return
	var x=forward*cos(angle)-up*sin(angle)
	var y=forward*sin(angle)+up*cos(angle)
	var points=PackedVector2Array([center-x-y,center+x-y,center+x+y,center-x+y])
	var uv=PackedVector2Array([Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.DOWN])
	Canvas.draw_polygon(a,points,PackedColorArray([a.col(Color.WHITE)]),uv,_hub_texture())

static func _project(axis:Vector2)->Vector2:
	return Vector2((axis.x-axis.y)*39.,(axis.x+axis.y)*19.5)

static func bounds(artist,at:Vector2) -> Rect2:
	var ground:Vector2 = artist.iso(at.x,at.y)
	var scale:float = (ground.y - artist.iso(at.x,at.y,1).y)*BODY_SCALE
	return Rect2(ground-Vector2(80,94)*scale,Vector2(160,144)*scale)

static func draw(artist,rect:Rect2,heading:Vector2,paint_key,travel:float=0.):
	var zoom=rect.size.x/160.
	var ground=rect.position+Vector2(80,94)*zoom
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
	# Use the baked heading, not the continuous steering angle.
	var axis=heading if index>=Frames.TURN_COUNT else Vector2.DOWN.rotated(-PI*.25+deg_to_rad(index*2.))
	var side=axis.orthogonal()
	if side.x+side.y<0.:side=-side
	var hub:Vector4=HUBS.get(paint_key,HUBS["ddcdb0"])
	var radius=hub.w*zoom
	var horizontal=_project(axis)*radius*.64
	var vertical=Vector2.UP*47.765*radius
	for offset in [hub.y,hub.z]:
		var center=ground+_project(side*hub.x-axis*offset)*zoom+vertical
		draw_hub(artist,center,horizontal,vertical*.64,travel/(hub.w*BODY_SCALE))

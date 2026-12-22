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
# Keep anchors keyed by paint
# so changing the traffic rotation cannot move an axle.
const BODY_SCALE=2.14
const HUBS={
	"e47157":Vector4(0.601916,0.679839,-0.679839,0.201756), # Sorbet
	"9eab5e":Vector4(0.601916,0.664028,-0.664028,0.255485), # Basil
	"79a199":Vector4(0.601916,0.77357,-0.77357,0.230265), # Citrus
	"588999":Vector4(0.601916,0.765665,-0.765665,0.235747), # River
	"f2b644":Vector4(0.601916,0.764536,-0.764536,0.213817), # Buttercab
	"d2a16e":Vector4(0.601916,0.755502,-0.755502,0.226975), # Fawn
	"77af8c":Vector4(0.601916,0.778088,-0.778088,0.223686), # Florist
	"626f91":Vector4(0.601916,0.782605,-0.782605,0.206142), # Dusk
	"885443":Vector4(0.601916,0.77357,-0.77357,0.230265), # Roast
	"45796e":Vector4(0.601916,0.77357,-0.77357,0.212721), # Rosemary
	"5280b2":Vector4(0.601916,0.72614,-0.72614,0.23794), # Comet
	"447663":Vector4(0.601916,0.767924,-0.767924,0.212721), # Woody
	"f3b9ca":Vector4(0.601916,0.778088,-0.778088,0.223686), # Gelato
	"cc5248":Vector4(0.601916,0.77357,-0.77357,0.230265), # Ember
	"78bca8":Vector4(0.601916,0.77357,-0.77357,0.230265), # Soda
	"80596c":Vector4(0.601916,0.754372,-0.754372,0.212721), # Plum
	"c17a92":Vector4(0.601916,0.522866,-0.522866,0.208335), # Lychee
	"a6bacc":Vector4(0.601916,0.778088,-0.778088,0.225879), # Alpine
	"ddcdb0":Vector4(0.580523,0.754372,-0.739691,0.217107), # Honey
	"e6b43e":Vector4(0.601916,0.798415,-0.798415,0.224782), # Sunbeam
	"c45740":Vector4(0.601916,0.714847,-0.714847,0.198466), # Postbox
	"835877":Vector4(0.601916,0.77357,-0.77357,0.230265), # Library
	"dda064":Vector4(0.601916,0.77357,-0.77357,0.229168), # Campfire
	"4b91a3":Vector4(0.601916,0.732916,-0.732916,0.206142), # Lagoon
	"6697bf":Vector4(0.601916,0.77357,-0.77357,0.230265), # Marina
	"96bcc0":Vector4(0.601916,0.785993,-0.785993,0.230265), # Stream
	"6899b4":Vector4(0.601916,0.761148,-0.761148,0.231361), # Harvest
	"9c9fc6":Vector4(0.601916,0.66064,-0.66064,0.208335), # Sunday
	"bf9059":Vector4(0.601916,0.778088,-0.778088,0.223686), # Parcel
	"eaa39e":Vector4(0.601916,0.603046,-0.603046,0.199563), # Petal
	"f39f52":Vector4(0.601916,0.77357,-0.77357,0.230265), # Hook
	"c29760":Vector4(0.601916,0.719364,-0.719364,0.239037), # Juniper
	"94b164":Vector4(0.601916,0.77357,-0.77357,0.230265), # Matcha
	"62bcba":Vector4(0.601916,0.782605,-0.782605,0.202852), # Gull
	"f2cf91":Vector4(0.601916,0.50028,-0.50028,0.177633), # Pearl
	"dc8563":Vector4(0.601916,0.77357,-0.77357,0.230265), # Melon
	"698657":Vector4(0.601916,0.702425,-0.702425,0.25987), # Scout
	"8faa8e":Vector4(0.580523,0.754372,-0.739691,0.217107), # Heather
	"85a773":Vector4(0.601916,0.77357,-0.77357,0.230265), # Bales
	"81bdd4":Vector4(0.601916,0.778088,-0.778088,0.223686), # Dairy
	"b49ec5":Vector4(0.601916,0.570296,-0.570296,0.19408), # Mochi
	"b24e44":Vector4(0.601916,0.767924,-0.767924,0.206142), # Auburn
	"a96a48":Vector4(0.601916,0.778088,-0.778088,0.223686), # Timber
	"6499ab":Vector4(0.601916,0.77357,-0.77357,0.230265), # Mixer
	"e6aa40":Vector4(0.601916,0.746467,-0.746467,0.208335), # Checkers
	"c75551":Vector4(0.601916,0.731786,-0.731786,0.201756), # Cherry
	"b26743":Vector4(0.601916,0.77357,-0.77357,0.230265), # Pretzel
	"90a96d":Vector4(0.601916,0.77357,-0.77357,0.230265), # Quarry
	"d98c74":Vector4(0.580523,0.754372,-0.739691,0.217107), # Brioche
	"415e77":Vector4(0.601916,0.789381,-0.789381,0.229168), # Harbor
	"df893c":Vector4(0.601916,0.778088,-0.778088,0.223686), # Toolbox
	"a2b3b3":Vector4(0.580523,0.754372,-0.739691,0.217107), # Mist
	"e5a546":Vector4(0.601916,0.77357,-0.77357,0.230265), # Nectar
	"6ebca7":Vector4(0.601916,0.782605,-0.782605,0.213817), # Tide
	"e8dfcc":Vector4(0.601916,0.77357,-0.77357,0.230265), # Clover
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
			if d<.27:color=Color("697773")
			elif d>.88:color=Color("909e95")
			elif d>.37 and d<.85 and cos(p.angle()*3.)>.14:
				color=Color("475958")
			if p.distance_to(Vector2(.62,0.))<.205:color=Color("e8994c")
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
	return Rect2(ground-Vector2(92,110)*scale,Vector2(184,160)*scale)

# Use the exact same rectangle and ground anchor for both exposures.
# Only the UV window changes. No shear or rotation of a baked silhouette.
static func exposure(a,rect:Rect2,tex:Texture2D,cell:Rect2,next_tex:Texture2D=null,next_cell:=Rect2(),phase:=0.):
	var points:=PackedVector2Array([rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)])
	var lo:=cell.position/tex.get_size()
	var hi:=cell.end/tex.get_size()
	var tint:=PackedColorArray([a.col(Color.WHITE)])
	var uv:=PackedVector2Array([lo,Vector2(hi.x,lo.y),hi,Vector2(lo.x,hi.y)])
	if next_tex!=null and a.has_method("art_draw_vehicle"):
		var ratio=next_cell.size/next_tex.get_size()/(hi-lo)
		var offset=next_cell.position/next_tex.get_size()-ratio*lo
		var remap=Vector4(ratio.x,ratio.y,offset.x,offset.y)
		if a.art_draw_vehicle([points,tint,uv,tex,next_tex,remap,phase]):return
	Canvas.draw_polygon(a,points,tint,uv,tex)

static func _sheet(key,index:int)->Texture2D:
	var page=Frames.page(index)
	return road_sheet(key) if page==Frames.Page.ROAD else turn_sheet(key,page==Frames.Page.DEPARTURE)

static func _crop(index:int)->Rect2:
	var cell=Rect2(Frames.region(index))
	if index>=Frames.TURN_COUNT:
		cell.position+=Vector2(Frames.TURN_CROP.position)*2.
		cell.size=Vector2(Frames.TURN_CROP.size)*2.
	return cell

static func draw(artist,rect:Rect2,heading:Vector2,paint_key,travel:float=0.):
	var zoom=rect.size.x/184.
	var ground=rect.position+Vector2(92,110)*zoom
	var angle=wrapf(atan2(heading.x,heading.y)-PI*.25,-PI,PI)
	var pair=Frames.bracket(angle)
	var index=int(pair.x)
	var texture=_sheet(paint_key,index)
	if index>=Frames.TURN_COUNT and pair.z==0.:
		exposure(artist,rect,texture,Rect2(Frames.region(index)))
	else:
		var scale=rect.size/Vector2(Frames.CANVAS)
		rect.position+=Vector2(Frames.TURN_CROP.position)*scale
		rect.size=Vector2(Frames.TURN_CROP.size)*scale
		var other=int(pair.y)
		exposure(artist,rect,texture,_crop(index),_sheet(paint_key,other),_crop(other),pair.z)
	var side=heading.orthogonal()
	if side.x+side.y<0.:side=-side
	var hub:Vector4=HUBS.get(paint_key,HUBS["ddcdb0"])
	var radius=hub.w*zoom
	var horizontal=_project(heading)*radius*.71
	var vertical=Vector2.UP*47.765*radius
	for offset in [hub.y,hub.z]:
		var center=ground+_project(side*hub.x-heading*offset)*zoom+vertical
		draw_hub(artist,center,horizontal,vertical*.71,travel/(hub.w*BODY_SCALE))

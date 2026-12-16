extends RefCounted
## Capture the original painter's opaque hit commands, not its colors or hull.
## A bounded slot per ledger identity. Reuse never changes the release check.
const MessArt = preload("res://scripts/rendering/floor_mess_art.gd")
const LIMIT = 64

class Tape:
 var art
 var game
 var ui_scale:float
 var zoom:float
 var bounds=Rect2()
 var has_bounds=false
 var bleed=0.0
 var polygons:Array[PackedVector2Array]=[]
 var lines:Array=[]
 var ellipses:Array=[]

 func _init(source):
  art=source
  game=source.game
  ui_scale=source.ui_scale
  zoom=source.zoom

 func iso(x:float,z:float,height=0.0)->Vector2:
  # Track all submitted vertices, including folds discarded by the
  # triangulator. Softening only interpolates inside their convex hull.
  var p:Vector2=art.iso(x,z,height)
  bounds=bounds.expand(p) if has_bounds else Rect2(p,Vector2.ZERO)
  has_bounds=true
  return p

 func poly(points,color):
  if color is String or color.a>.2:polygons.append(PackedVector2Array(points))

 func line(a:Vector2,b:Vector2,color,width:float):
  bleed=maxf(bleed,width*.5)
  if color is String or color.a>.2:lines.append([a,b,width])

 func ellipse(center:Vector2,radius:Vector2,color):
  bleed=maxf(bleed,maxf(radius.x,radius.y))
  if color is String or color.a>.2:ellipses.append([center,radius])

 func test(point:Vector2)->bool:
  for polygon in polygons:
   if Geometry2D.is_point_in_polygon(point,polygon):return true
  for edge in lines:
   if Geometry2D.get_closest_point_to_segment(point,edge[0],edge[1]).distance_to(point)<=maxf(1.5,edge[2]*.5):return true
  for pair in ellipses:
   var radius:Vector2=pair[1]
   if radius.x>0 and radius.y>0 and ((point-pair[0])/radius).length_squared()<=1:return true
  return false

var cache={}
var builds=0
var reuses=0
var rejects=0

func hit(key,art,record:Dictionary,point:Vector2)->bool:
 var tape=resolve(key,art,record,point)
 return tape!=null and tape.test(point)

func resolve(key,art,record:Dictionary,point=Vector2.INF)->Tape:
 var shape=art.game.floor_tasks.geometry.ensure(record)
 var inputs=[art.game.wall_detail,shape,
  record.get("floor_spill",false),record.get("spill_cleaned",false),
  record.get("spill_remaining",1.0),record.get("trash_owner","none")]
 var old=cache.get(key)
 if old!=null and old[0]==inputs:
  if art.origin==old[2] and art.tile==old[3] and art.zoom==old[4] and art.ui_scale==old[5]:
   reuses+=1
   return old[1]
  var previous:Tape=old[1]
  # Pan and uniform zoom preserve the projected envelope. Reproject
  # only that conservative rectangle for a negative query. Inside, the
  # original screen-space tessellation and stroke tests still decide.
  if point.is_finite() and previous.has_bounds and old[3].x>0 and art.tile.x>0:
   var scale_factor=art.tile.x/old[3].x
   var area=Rect2(art.origin+(previous.bounds.position-old[2])*scale_factor,previous.bounds.size*scale_factor)
   if not area.grow(maxf(1.5,previous.bleed*scale_factor)+1.0).has_point(point):
    rejects+=1
    return null
 if old==null and cache.size()>=LIMIT:cache.erase(cache.keys()[0])
 var tape=Tape.new(art)
 MessArt.draw(tape,record)
 tape.art=null
 tape.game=null
 builds+=1
 cache[key]=[inputs.duplicate(true),tape,art.origin,art.tile,art.zoom,art.ui_scale]
 return tape

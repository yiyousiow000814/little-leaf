extends SceneTree
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const Camera=preload("res://scripts/rendering/cafe_camera_landmarks.gd")
class Recorder extends RefCounted:
 var ui_scale=1.0
 var zoom=1.0
 var polygons=[]
 var lines=[]
 var plates=[]
 func iso(x:float,z:float,h:float=0.0)->Vector2:return Vector2(x,z-h/39.0)
 func get_viewport_rect()->Rect2:return Rect2(-200,-200,400,400)
 func poly(points:Array,_color):
  polygons.append(points)
 func col(color):return color
 func render_bounds_visible(_bounds):return true
 func art_draw_polygon(points,_colors,uv,texture):plates.append([points,uv,texture])
 func line(a:Vector2,b:Vector2,_color,_width=1.0):lines.append([a,b])
var checks=0
var failures=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
# Startup uses the offline ground atlas. Checking the live painter alone
# misses stale paving under the street overlay and old foundations on grass.
func terrain_sample(pack:Array,point:Vector2)->Color:
 var pixel=(Vector2(point.x-point.y,point.x+point.y)*pack[3]).floor()
 for row in pack[2][1]:
  var region:Rect2=row[1][1]
  if Rect2(row[0],region.size).has_point(pixel):
   var page=Image.new()
   check(page.load_png_from_buffer(pack[2][0][row[1][0]])==OK,"terrain page decodes")
   return page.get_pixelv(Vector2i(pixel-row[0]+region.position))
 return Color.TRANSPARENT

func check_terrain():
 var file=FileAccess.open("res://terrain.bin",FileAccess.READ)
 check(file!=null,"starter terrain is present")
 if not file:return
 var pack=file.get_var(false)
 var sill=terrain_sample(pack,Vector2(-.13,5.5))
 var path=terrain_sample(pack,Vector2(-.5,9.5))
 check(sill.a==1 and path.a==1 and sill!=path,"distinct solid threshold and paving")
 check(terrain_sample(pack,Vector2(-.5,5.5))==path,"paving continues to the threshold")
 check(terrain_sample(pack,Vector2(-.13,9.5)).a==0,"wall end meets grass")
 check(terrain_sample(pack,Vector2(11.5,-.13))==sill,"rear base matches threshold")
 check(terrain_sample(pack,Vector2(11.5,-.5)).a==0,"no oversized rear foundation")


func _init():
 check_terrain()
 var a=Recorder.new();Neighborhood.draw_ground(a)
 for footprint in [Camera.LOT,Camera.MOUTH,Camera.PEDESTRIAN_LINK]:
  var expected=[footprint.position,Vector2(footprint.end.x,footprint.position.y),footprint.end,Vector2(footprint.position.x,footprint.end.y)]
  check(not a.polygons.has(expected),"no parking lot, driveway, or link ground before parking feature")
 for x in [0.0,4.4,8.8,13.2,17.6]:check(not a.lines.has([Vector2(x,-14.95),Vector2(x,-8.65)]),"no early parking bay markings")
 var owned=Recorder.new();Neighborhood.draw_ground(owned,true);Neighborhood.draw_crossing(owned,true)
 for footprint in [Camera.LOT,Camera.MOUTH,Camera.PEDESTRIAN_LINK]:
  var expected=[footprint.position,Vector2(footprint.end.x,footprint.position.y),footprint.end,Vector2(footprint.position.x,footprint.end.y)]
  check(owned.polygons.has(expected),"owned parking enables lot, crossing and pedestrian link")
 for x in [0.0,4.4,8.8,13.2,17.6]:check(owned.lines.has([Vector2(x,-14.95),Vector2(x,-8.65)]),"owned parking enables four bay markings")
 const Street=preload("res://scripts/rendering/willow_road.gd")
 for with_lot in [false,true]:
  var recorder=Recorder.new()
  Street.draw(recorder,with_lot)
  var segments=[]
  var drive=0
  var links=0
  for plate in recorder.plates:
   for uv in plate[1]:check(Rect2(Vector2.ZERO,Vector2.ONE).has_point(uv),"street stays inside its baked camera")
   if plate[2]==Street.DRIVE:drive+=1
   elif plate[0][0].x==Neighborhood.Footprint.WEST_BASE.position.x:
    links+=1
    check(plate[0][1]==Camera.PEDESTRIAN_LINK.position and plate[0][2]==Vector2(Camera.LOT.position.x,Camera.LOT.end.y),"pavement connects to the parking path only along the lot")
   else:
    for point in [plate[0][1],plate[0][2]]:
     check(point.x==Neighborhood.Footprint.WEST_BASE.position.x,"baked sidewalk ends flush against exterior wall")
    segments.append(Vector2(plate[0][0].y,plate[0][2].y))
  check(links==int(with_lot),"no pavement extension without parking")
  check(drive==int(with_lot),"driveway appears only with purchased parking")
  segments.sort()
  for i in range(1,segments.size()):
   check(segments[i-1].y==segments[i].x,"no missing or overlapping street sections")
  check(segments.front().x<=Street.Extent.RENDER_PAVEMENT_Z_MIN and segments.back().y>=Street.Extent.RENDER_PAVEMENT_Z_MAX,"cover the exterior")
 for tile in [Vector2(13.65,6.825),Vector2(39,19.5),Vector2(156,78)]:
  check(Neighborhood.inspection_bounds(tile)==Camera.inspection_bounds(tile),"environment preserves accepted camera bounds exactly")
 print("ENVIRONMENT_SCOPE_RESULT ",JSON.stringify({"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)

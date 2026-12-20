extends SceneTree
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const Kitchen=preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const CafeArt=preload("res://scripts/rendering/illustrated_cafe.gd")
class ArtistSpy:
 extends Node2D
 var tubes=[]
 func poly(points:Array,color):
  if color=="5e7d69":tubes.append(PackedVector2Array(points))
 func rounded_poly(_points,_radius,_color):pass
 func line(_start,_end,_color,_width=1.0):pass
 func ellipse(_at,_size,_color):pass
class CupSpy extends CafeArt:
 var liquid=[]
 func rounded_poly(_points:Array,_radius:float,_color):pass
 func ellipse(at:Vector2,size:Vector2,color):
  if color is String and color=="f3ce80":liquid.append([at,size])
 func art_polyline(_points:PackedVector2Array,_tint:Color,_width:float):pass
 func outlined_ellipse(_p:Vector2,_size:Vector2,_c,_edge,_width=1.0):pass
 func line(_a:Vector2,_b:Vector2,_c,_width=1.0):pass
const Main=preload("res://scripts/main.gd")
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _initialize():run.call_deferred()
func check_cup_ownership(cafe):
 var station=Main.new()
 cafe.game=station
 var record={"guest":{"id":7},"token":21,"drink_owner":"beverage","drink_station_id":2,"drink_target_id":-1}
 var waiter={"role":"waiter","job_kind":"brew","art_guest_id":7,"job_token":21,"art_target_id":2,"art_action":"walking","art_phase":0.0}
 station.staff_states.append(waiter)
 check(cafe._station_drink_fill(record,2)<0.0,"Reserved station has no cup during approach")
 waiter.art_action="preparing_drink"
 var previous=0.0
 for tick in range(361):
  waiter.art_phase=float(tick)/360
  var level=cafe._station_drink_fill(record,2)
  check(level>=previous and level<=1.0,"Brew never drains before pickup")
  if tick<=160:check(level==0.0,"Button press and lift finish before pour")
  check(is_equal_approx(level,clampf((tick-160)/200.0,0.0,1.0)),"Two second pour follows the lift")
  if tick==260:check(is_equal_approx(level,.5),"Midpoint is half full")
  cafe.liquid.clear()
  cafe._cup(Vector2.ZERO,level)
  if level==0.0:check(cafe.liquid.is_empty(),"No liquid on initial placement")
  if level>.01:
   check(cafe.liquid.size()==1,"One liquid surface during fill")
   if cafe.liquid.size()==1:
    var surface=cafe.liquid[0]
    check(surface[0].y+surface[1].y<=0.0,"First pour stays above the base")
    check(surface[0].y-surface[1].y>=-CafeArt.CUP_RIM_HEIGHT,"Juice stays below the rim")
  previous=level
 waiter.art_target_id=3
 check(cafe._station_drink_fill(record,2)<0.0,"Another station cannot show this cup")
 waiter.art_target_id=2;waiter.job_token=20
 check(cafe._station_drink_fill(record,2)<0.0,"Stale worker cannot show this cup")
 record.drink_owner="station";record.drink_target_id=2;waiter.art_action="collecting_drink"
 check(cafe._station_drink_fill(record,2)==1.0,"Full cup waits on the tray until pickup")
 record.drink_owner="staff"
 check(cafe._station_drink_fill(record,2)<0.0,"Pickup leaves no second cup on the tray")
 record.drink_owner="table"
 check(cafe._station_drink_fill(record,2)<0.0,"Delivery leaves the station empty")
 cafe.game=null;station.people.free();station.ui.free();station.free()

func run():
 var cafe=CupSpy.new()
 check_cup_ownership(cafe)
 var artist=ArtistSpy.new();var renderer=Furniture.new()
 renderer.a=artist;renderer.origin=Vector2(40,80);renderer.kitchen_height=true
 for rotation in range(4):
  var path=Furniture.beverage_spout_path(rotation)
  check(path[0].is_equal_approx(Kitchen.surface(Vector2(.17,.06),43,rotation)),"Tube lost its reservoir mount")
  check(path[-1].is_equal_approx(Kitchen.surface(Vector2(.17,.24),39.5,rotation)),"Outlet lost its cup/tray alignment")
  var rim:Vector2=cafe._drink_surface_point(rotation)-Vector2(0,CafeArt.CUP_RIM_HEIGHT)
  check(is_equal_approx(rim.x,path[-1].x) and is_equal_approx(rim.y-path[-1].y,.5),"Painted cup rim stays centered under the outlet")
  for index in range(1,path.size()-1):
   var incoming=(path[index]-path[index-1]).normalized()
   var outgoing=(path[index+1]-path[index]).normalized()
   check(absf(incoming.angle_to(outgoing))<.30,"Tube retains a square segmented elbow")
  var silhouettes=[Furniture.beverage_spout_silhouette(rotation)]
  for scale in [1.0,4.0,10.0]:
   check(not Geometry2D.triangulate_polygon(Transform2D(0,Vector2.ONE*scale,0,Vector2.ZERO)*silhouettes[0]).is_empty(),"Actual tube cannot be filled at native or magnified scale")
  check(silhouettes.size()==1,"Tube splits into disconnected pieces")
  if silhouettes.size()==1:
   for index in range(path.size()-1):
    for fraction in [0.0,.25,.5,.75]:
     check(Geometry2D.is_point_in_polygon(path[index].lerp(path[index+1],fraction),silhouettes[0]),"Tube silhouette has an internal gap")
   for point in silhouettes[0]:check(Furniture.StaticAtlas.bounds("beverage_machine").grow(-1).has_point(point),"Tube leaves protected atlas bounds")
  artist.tubes.clear();renderer.turn=rotation;renderer.espresso()
  check(artist.tubes.size()==(1 if rotation in [0,3] else 0),"Spout ignores dispenser body occlusion")
  if artist.tubes.size()==1:
   for point in path:check(Geometry2D.is_point_in_polygon(renderer.origin+point,artist.tubes[0]),"Actual painter breaks the connected silhouette")
 artist.free();cafe.free()
 print("CONTINUOUS_SPOUT_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)

extends SceneTree
const Atlas=preload("res://scripts/rendering/furniture_static_atlas.gd")
const Contact=preload("res://scripts/rendering/table_work_contact.gd")
const Dining=preload("res://scripts/gameplay/cafe_dining_sets.gd")

class RecordingArt extends "res://scripts/rendering/illustrated_cafe.gd":
 var pads=[]
 var seat=[]
 var slab_depth=0.0
 var painted_faces=[]
 var ellipses=[]
 func line(_start:Vector2,_finish:Vector2,_color,_width=1.0):pass
 func ellipse(at:Vector2,_size:Vector2,_color):ellipses.append(at)
 func outlined_ellipse(_at:Vector2,_size:Vector2,_color,_edge,_width=1.0):pass
 func rounded_poly(_points:Array,_radius:float,_color):pass
 func art_polyline(_points:PackedVector2Array,_tint:Color,_width:float):pass
 func _retained_fill(points:PackedVector2Array,tint:Color):
  painted_faces.append({"points":points.duplicate(),"tint":tint})
 func _oak_post(p:Vector2,foot:Vector2,shoulder:Vector2,w:float,cap:float,h:float,z0:float=0.0):
  if z0==0: pads.append({"foot":foot,"shoulder":shoulder,"height":h,"width":w})
  super(p,foot,shoulder,w,cap,h,z0)
 func _oak_slab(high:Array,ease:float,thickness:float):
  seat=high
  slab_depth=thickness
  super(high,ease,thickness)

var checks=0
var failures=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok and not failures.has(label):failures.append(label);printerr(label)

func project(q:Vector2,h:float)->Vector2:
 return Vector2((q.x-q.y)*39,(q.x+q.y)*19.5-h)

func check_chair(rotation:int,origin:Vector2):
 var art=RecordingArt.new()
 art.furniture_art.cache_enabled=false
 art._chair(origin,rotation,false,"basic")
 check(art.pads.size()==4,"Four grounded, independently painted chair legs")
 check(art.ellipses.is_empty(),"No floating oval under the chair")
 var back=Vector2.DOWN.rotated(rotation*PI*.5)
 var feet=Vector2(.209,.178) if rotation%2==0 else Vector2(.178,.209)
 var shoulders=Vector2(.188,.161) if rotation%2==0 else Vector2(.161,.188)
 var half=Vector2(.249,.220) if rotation%2==0 else Vector2(.220,.249)
 var corners=[Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]
 check(art.seat.size()==4 and is_equal_approx(art.slab_depth,1.65),"Basic oak seat has a top and a lip")
 for i in 4:
  var q:Vector2=corners[i]
  var inward=back if q.dot(back)<0 else Vector2.ZERO
  var foot=q*feet+inward*.030
  var shoulder=q*shoulders+inward*.029
  var matches=art.pads.filter(func(pad):return pad.foot.is_equal_approx(foot) and pad.shoulder.is_equal_approx(shoulder))
  check(matches.size()==1,"Each foot must taper into its own shoulder")
  if matches.size()!=1:continue
  check(is_equal_approx(matches[0].height+art.slab_depth,18.0),"No floating gap below the seat")
  check(is_equal_approx(matches[0].width,.0185),"Floor pads retain the actual leg width")
  if i<art.seat.size():
   check(art.seat[i].is_equal_approx(origin+project(q*half+inward*.052,18)),"Only the front lip is recessed; seat height stays 18")
  for side in corners:
   var corner=origin+project(foot+side*.0185,0)
   check(Atlas.bounds("chair_seat").grow(-.5).has_point(corner-origin),"Foot and fringe remain in the chair atlas")
  # Left and right exposed planes must meet at this actual floor vertex.
  var join=origin+project(foot+Vector2.ONE*.0185,0)
  var facets=art.painted_faces.filter(func(face):return face.points.size()==4 and (face.points[0].is_equal_approx(join) or face.points[1].is_equal_approx(join)))
  check(facets.size()==2,"Seat pass includes both ground-facing facets per foot")
  if facets.size()==2:
   for scale in [.5,1.0,2.2,4.0]:
    for dock in [Vector2.ZERO,Vector2(9.91,-4.96),Vector2(-11.7,5.85)]:
     var transform=Transform2D(0,Vector2.ONE*scale,0,Vector2(750,550)+dock)
     check((transform*facets[0].points[1]).is_equal_approx(transform*join) and (transform*facets[1].points[0]).is_equal_approx(transform*join),"Dock carries both leg faces together")
 art.pads.clear()
 art._chair(origin,rotation,true,"basic")
 check(art.pads.is_empty() and art.ellipses.is_empty(),"Back pass cannot re-emit floor legs or shadows")
 art.free()

func check_table(turn:int):
 var table=Contact.geometry(Dining.style_for_variant("oak_single"),turn)
 var old=Contact.geometry(Dining.style_for_variant("legacy_bench"),turn)
 var centre=Vector2(0,-27)
 check(table.supports.size()==4,"Four independent Basic table ground pads")
 for side in [Vector2(-1,0),Vector2(1,0),Vector2(0,-.5),Vector2(0,.5)]:
  var point=centre+side*34
  check(Geometry2D.is_point_in_polygon(point,table.top),"Exposed Basic corners belong to the new tabletop")
  check(not Geometry2D.is_point_in_polygon(point,old.top),"Old bench set cannot inherit the square corners")
  check(not Geometry2D.is_point_in_polygon(centre+side*40,table.top),"Outside the tile stays outside the top")
 var art=RecordingArt.new()
 art.furniture_art.cache_enabled=false
 art.item("table",Vector2.ZERO,turn,0,"oak_single")
 check(art.ellipses.is_empty(),"Basic oak has no vase or old round top")
 check(art.painted_faces.any(func(face):return face.points==table.top),"Picking and wiping use the painted outline")
 art.item("table",Vector2.ZERO,turn,0,"legacy_bench")
 check(not art.ellipses.is_empty(),"Owned bench retains the original round table")
 art.free()

func check_dining_crops():
 var atlas=Atlas.new()
 var image=load("res://assets/cache/furniture-atlas.png").get_image()
 image.convert(Image.FORMAT_RGBA8)
 # Keep the approved oak and the original bench top in independent slots.
 # The rerouted rug also retains its original bytes, not just its dimensions.
 var expected_crops={
  "table_body/0":"c94fba8a62f9f24180770c67b58680153215080dcc0fa47af6fecccc809f5e42",
  "oak_table/0":"d8ff27702c8fd6bf95b640bb12c3d071e20c15f16ec03100c0b0d97051cdc01b",
  "rug/0":"83c3d0f5f501887495b9b624b8a177c1a96dea17a78ee8cc1e17fed742ab2a19",
 }
 for name in expected_crops:
  var region:Rect2=atlas.regions[name]
  check(Rect2(Vector2.ZERO,atlas.size).encloses(region),"Crop fits in the shared atlas: "+name)
  for other in atlas.regions:
   if name!=other:check(not region.intersects(atlas.regions[other]),name+" overlaps "+other)
  var hash=HashingContext.new()
  hash.start(HashingContext.HASH_SHA256)
  hash.update(image.get_region(Rect2i(region)).get_data())
  check(hash.finish().hex_encode()==expected_crops[name],"Retained pixel mismatch: "+name)

func _initialize():
 check_dining_crops()
 for rotation in range(4):
  for offset in [Vector2.ZERO,Vector2(13,-4)]:check_chair(rotation,offset)
  check_table(rotation)
 print("CHAIR_GROUND_CONTACT_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)

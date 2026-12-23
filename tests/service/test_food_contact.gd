extends SceneTree
## Cooking is now covered: verify actual draw calls, not obsolete food motion.
# The retired open-pan palette is a regression fixture. It must not appear through the lid.
const OPEN_PAN_COLORS=["d9a962","829760","d2a05e","d2a05e","829760","d9a962"]
const Pose=preload("res://scripts/rendering/cooking_tool_pose.gd")
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
var checks=0
var failures=[]
class Artist extends Node2D:
 var colors=[]
 var seconds=0.0
 var matrix=Transform2D.IDENTITY
 # Record the retained-mesh tint through the same palette checks as primitives.
 func art_draw_mesh(_mesh,_texture,_transform,tint):colors.append(tint.to_html(false))
 func art_local_begin(at):
  var saved=matrix;_set_art_matrix(matrix.translated_local(at));return saved
 func _set_art_matrix(value):matrix=value
 func art_local_end(saved):_set_art_matrix(saved)
 func col(c):return Color(c)
 func art_polyline(_points,_color,_width):colors.append(_color)
 func ellipse(_at,_size,color):colors.append(color)
 func rounded_poly(_points,_radius,color):colors.append(color)
 func poly(_points,color):colors.append(color)
 func line(_a,_b,color,_width=1.0):colors.append(color)
 func outlined_ellipse(_at,_size,color,_edge,_width=1.0):colors.append(color)
 func _round_limb(_a,_b,color,_width):colors.append(color)
 func _stove_vessel_motion(_id):return Pose.vessel(seconds)
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _initialize():run.call_deferred()
func run():
 var artist=Artist.new()
 var furniture=Furniture.new()
 var cast=preload("res://scripts/rendering/live_cast.gd").new(false)
 for rear in [false,true]:
  for sample in 101:
   var seconds=float(sample)*.08
   var joints=cast._sample("idle0",0)[1]
   var before=joints["Fore.R"]
   var prop=cast.CastMotion.animate(joints,"cooking","none",seconds/45.0,seconds,1,false,{"cooking_elapsed":seconds,"view_back":rear},{})
   check(prop.is_empty(),"Chef exposes a prop through the covered lid")
   if seconds>.6:check(joints["Fore.R"].is_finite() and joints["Fore.R"]!=before,"Cooking arm did not reach the pot")
   for rotation in range(4):
    artist.seconds=seconds;artist.colors.clear()
    furniture.draw_stove_vessel(artist,Vector2.ZERO,rotation,1)
    check(artist.matrix==Transform2D.IDENTITY,"Cooking vessel restores artist transform")
    check("b5c2a7" in artist.colors and "c9d1b7" in artist.colors,"Covered lid absent in rotation")
    for food_color in OPEN_PAN_COLORS:check(food_color not in artist.colors,"Cooking vessel exposes ingredients")
 check_delivery(cast)
 check_delivery(cast,true)
 check_recall(cast)
 artist.free()
 print("FOOD_CONTACT_TESTS checks=",checks," failures=",failures.size())
 quit(0 if failures.is_empty() else 1)

# Sample the live skeleton, including the turn and both contact poses.
func check_delivery(cast,dirty=false):
 const Model=preload("res://scripts/core/cafe_model.gd")
 var rig=cast.Rig.new()
 check(rig.setup(root,1,"waiter"),"Waiter rig loaded")
 var actor={"art_service_kind":"cleanup" if dirty else "meal"}
 var actions=["collecting","carrying_dishes","dropping_dishes"] if dirty else ["collecting_plate","carrying_plate","serving"]
 var payload="dishes" if dirty else "covered_plate"
 var lift_at=cast.CastMotion.Dining.PLATE_LIFT if dirty else Model.MEAL_PICKUP_PHASE
 var lower_at=.65 if dirty else Model.MEAL_SERVE_PHASE
 var radius_held=14.0 if dirty else 21.4
 var now=0.0
 for action in actions:
  var walk=action==actions[1]
  var clip="walk" if walk else "idle0"
  var last_height=0.0
  for i in 48:
   var t=float(i)/47
   var p=lerpf(lift_at,1.0,t) if action==actions[0] else t*lower_at
   var j=cast._sample(clip,i*.5 if walk else 0,walk)[1]
   var prop=cast.CastMotion.animate(j,action,payload,p,now,1,false,{},actor)
   rig.apply(clip,j,t*TAU if walk else 0.0,now,0,false,0,[])
   rig.prop(prop.kind,false,0,1,prop.lift)
   var plate=rig.held.position
   var hands=[]
   for side in ["L","R"]:
    var bone=rig.skeleton.find_bone("Paw."+side)
    var point=rig.actor.global_transform*rig.skeleton.get_bone_global_pose(bone).origin
    var offset=point-plate
    var radius=Vector2(offset.x,offset.z).length()
    hands.append(point)
    check(offset.y<0 and radius>radius_held-2.4 and radius<radius_held+4.6,"Paw within reach of rim")
    if walk:check(radius<radius_held and offset.y< -4.7 and offset.y> -5.7,"Paw supporting underside")
   check(absf(hands[0].y-hands[1].y)<.25 and rig.held.basis.is_equal_approx(Basis.IDENTITY),"Level two-paw grip")
   if walk or (action==actions[2] and p<=(.17 if dirty else .24)):check(absf(plate.y-(38.90 if dirty else 39.17))<.25,"Plate stays level through strides and the turn")
   elif i>0:check(plate.y>=last_height-.01 if action==actions[0] else plate.y<=last_height+.01,"Continuous lift and set-down")
   last_height=plate.y
   now+=1.0/60
  if action==actions[2]:check(absf(last_height*.8660254-27)<.1,"Set-down meets work surface")
 var release=cast.CastMotion.animate(cast._sample("idle0",0)[1],actions[2],"none",.75,now,1,false,{},actor)
 check(release.is_empty(),"No duplicate dish after handoff")
 rig.view.free()

# Exercise both casting hands, checking the wrist before the light begins.
func check_recall(cast):
 const Dining=preload("res://scripts/gameplay/dining_placement.gd")
 for side in [-1.0,1.0]:
  var j=cast._sample("idle0",0)[1]
  var idle=j.duplicate()
  var cue={"cup_side":side}
  var key="R" if side<0 else "L"
  var other="L" if side<0 else "R"
  var prop=cast.CastMotion.animate(j,"collecting","none",Dining.RECALL_START,0.0,1,false,cue,{})
  var wrist:Transform3D=j.Root*j.Body*j["Upper."+key]*j["Fore."+key]*j["Paw."+key]
  check(prop.is_empty() and wrist.origin.y*cast.Rig.CHARACTER_SCALE>36,"Casting paw rises before the first spark")
  check(j["Upper."+other]==idle["Upper."+other],"Free paw stays at rest during cast")
  cast.CastMotion.animate(idle,"collecting","none",Dining.RECALL_START,0.0,1,false,{}, {})
  check(j["Upper."+key]!=idle["Upper."+key],"No casting gesture without a glass")
  for tick in range(12,49):
   var still=cast._sample("idle0",0)[1]
   var empty=still.duplicate()
   var during=cast.CastMotion.animate(still,"collecting","none",tick*.01,0.0,1,false,cue,{})
   check(during.is_empty() and still["Upper."+other]==empty["Upper."+other],"Free paw waits through the last spark")
   var raised:Transform3D=still.Root*still.Body*still["Upper."+key]*still["Fore."+key]*still["Paw."+key]
   check(raised.origin.y*cast.Rig.CHARACTER_SCALE>34,"Casting paw stays above the plate until light is gone")
 check(Dining.PLATE_REACH>Dining.RECALL_END,"Cup recall finishes before reaching for the dish")
 for facing in [Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT]:
  var rig=cast.Rig.new()
  check(rig.setup(root,1,"waiter"),"Pickup rig loaded")
  var table=facing*.53
  var point=Dining.pickup_position(table,facing,facing,Dining.PLATE_REACH)
  check(point==Dining.pickup_position(table,facing,facing,Dining.PLATE_PULL),"Plate rests until both paws reach")
  var prev=point
  for phase in [.50,.55,.60,.63,.64,.649,.65,.651,.66,.70,.74,.76,.769,.77,.771]:
   var j=cast._sample("idle0",0)[1]
   var pose={"plate_at":Dining.pickup_position(table,facing,facing,phase)}
   var prop=cast.CastMotion.animate(j,"collecting","none" if phase<.65 else "dishes",phase,phase,1,false,pose,{})
   rig.apply("idle0",j,atan2(facing.x,facing.y),phase,0,false,0,[])
   rig.prop(prop.kind,false,0,1,prop.lift)
   if prop.has("table_at"):rig.held.position=prop.table_at
   check(rig.item=="dishes","Same 3D dish before and after contact")
   if absf(phase-.65)<.002 or absf(phase-Dining.PLATE_LIFT)<.002:check(prev.distance_to(rig.held.position)<.25,"No plate jump on transfer")
   prev=rig.held.position
  rig.view.free()

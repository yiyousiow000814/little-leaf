extends SceneTree
const Main=preload("res://scripts/main.gd")
const Start=preload("res://scripts/minimal_start.gd")
const G=preload("res://stove_shared_grip_qa.gd")
const C=preload("res://scripts/rendering/directional_character_art.gd")
const Art=preload("res://scripts/rendering/illustrated_cafe.gd")
var checks:=0
var fails:=0
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:
  fails+=1
  if fails<=12:printerr("FAIL ",label)
func run():
 var g=Main.new()
 var art=Art.new()
 Start.apply(g.model)
 var stove:Dictionary=g.model.get_item(1)
 stove.x=8;stove.z=4
 var station:=Vector2(8.5,4.5)
 var rows=[]
 var park_lift=float(OS.get_cmdline_user_args()[0]) if not OS.get_cmdline_user_args().is_empty() else G.PAN_LIFT
 for r in range(4):
  stove.rot=r
  var work:Vector2i=g.model.workface_cell(stove)
  var floor:Vector2=g.model.cell_center(work)
  var stand:=floor-station
  var old_heading:=-stand
  var dock:=-stand*G.DOCK
  var pan:=G.vessel(r,park_lift,float(OS.get_cmdline_user_args()[1]) if OS.get_cmdline_user_args().size()>1 else G.PARK_Z)
  var center:=G.support(r)
  check(G.support_radius(r)<G.HALF,"ceramic projected footprint inside stove")
  var max_handle_extension:=G.PARK_Z+(.26*1.90)+1.1*sqrt(1./(68.*68.)+1./(34.*34.))
  check(max_handle_extension<G.HALF,"parked vessel handle stays within cabinet projection, padded")
  check(not G.touches_vessel(center,pan),"parked pan does not intersect stationary plate")
  var arm_max:=0.0
  var payload_gap:=0.0
  var first_max:=0.0
  var first_60:=0.0
  var first_residual:=0.0
  var highest_unexpected:=0.0
  var ground_pass_changes:=0
  for jitter in [Vector2.ZERO,Vector2(.01,0),Vector2(-.01,0),Vector2(0,.01),Vector2(0,-.01)]:
   var initial_floor:Vector2=floor+jitter
   var anchor:=G.project(initial_floor+dock-station)
   var contact:=G.grip(center,anchor)
   arm_max=maxf(arm_max,contact.arm)
   check(contact.arm<=G.ARM,"initial grip is reachable from either projected shoulder")
   check((G.state(contact,anchor,anchor).center as Vector2).distance_to(center)<.0001,"exact dish-center cutover")
   g.staff_states=[{"pos":initial_floor}]
   var destination:Vector2i=g._service_cell(g.model.get_item(6),work,[],"waiter")
   var route:Array=g._staff_route(0,destination)
   if not route.is_empty() and route[0]==work:route.pop_front()
   check(not route.is_empty(),"real waiter route from current workface")
   if route.is_empty():continue
   var endpoint:Vector2=g.model.cell_center(route[0])
   check((route[0]-work).length_squared()==1 and route[0]!=Vector2i(stove.x,stove.z),"real first route step uses neighboring legal floor")
   for hz in [30,60,120]:
    var key:=str(r)+":"+str(jitter)+":"+str(hz)
    art._update_character_facing(key,old_heading)
    var pos:Vector2=initial_floor
    var bias:=dock
    art.motion.update(key,initial_floor+dock,1./float(hz))
    var prev:=center
    var prev_foot:=anchor
    var last_depth_front:bool=initial_floor.x+initial_floor.y+bias.x+bias.y+.15>=station.x+station.y
    for i in range(100):
     var dt:=1.0/float(hz)
     pos=pos.move_toward(endpoint,dt*1.8)
     bias=bias.move_toward(Vector2.ZERO,dt*1.5)
     var world_foot:Vector2=pos+bias
     var foot:=G.project(world_foot-station)
     var travel={"art_action":"carrying_plate","pos":pos,"path":route,"index":0,"art_heading":(endpoint-initial_floor).normalized()}
     var heading:Vector2=art._staff_visual_heading(travel,{})
     art._update_character_facing(key,heading)
     var facing:Dictionary=art.character_facings[key]
     art.motion.update(key,world_foot,dt)
     var pose:Dictionary=art.motion.sample(key)
     pose.mirror=float(facing.mirror)
     var gait:Vector2=C.leg_pose(pose,float(pose.get("blend",0.0))>.02,float(pose.get("phase",0.0)),bool(facing.back)).body
     var sh:=foot+Vector2((7. if bool(facing.back) else -7.)*float(facing.mirror),-24.)+gait*Vector2(float(facing.mirror),1.)
     var body_depth_front:bool=world_foot.x+world_foot.y+.15>=station.x+station.y
     if body_depth_front!=last_depth_front:ground_pass_changes+=1
     last_depth_front=body_depth_front
     var current:=G.state(contact,anchor,foot,initial_floor.distance_to(pos))
     var wrist:Vector2=current.wrist
     var dish:Vector2=current.center
     var reach:=wrist.distance_to(sh)
     arm_max=maxf(arm_max,reach)
     check(reach<=G.ARM,"actual first-step shoulder can grip slice "+str(r))
     check(not G.touches_vessel(dish,pan),"held plate doesn't intersect parked pan r="+str(r))
     var residual:=(dish-prev).distance_to(foot-prev_foot)
     highest_unexpected=maxf(highest_unexpected,residual)
     if i==0:
      check(residual<.001,"plate moves only with body on the first frame, no jump")
      first_residual=maxf(first_residual,residual)
      first_max=maxf(first_max,dish.distance_to(prev))
      if hz==60:first_60=maxf(first_60,dish.distance_to(prev))
     var relative:=wrist-dish
     var radial:=Vector2(relative.x/G.RIM.x,relative.y/G.RIM.y).length()
     payload_gap=maxf(payload_gap,absf(radial-1.0))
     check(absf(radial-1.0)<.0001,"plate supported by sleeve-clamped wrist through walk")
     prev=dish;prev_foot=foot
     if pos.distance_to(endpoint)<.0001:break
  rows.append({"r":r,"arm_max_px":arm_max,"rim_residual":payload_gap,"first_step_max_px_30_to_120":first_max,"first_frame_px_60hz":first_60,"unexplained_first_frame_px":first_residual,"max_grip_roll_change_px":highest_unexpected,"support_extent":G.support_radius(r),"paint_depth_changes":ground_pass_changes})
 print("STOVE_SHARED_GRIP_RESULT ",JSON.stringify({"rows":rows,"checks":checks,"fails":fails,"park_lift":park_lift}))
 art.free()
 g.free()
 quit(0 if fails==0 else 1)

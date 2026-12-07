extends "res://scripts/rendering/illustrated_cafe.gd"
const Main=preload("res://scripts/main.gd")
const Start=preload("res://scripts/minimal_start.gd")
const G=preload("res://stove_shared_grip_qa.gd")
const F=preload("res://scripts/rendering/illustrated_furniture.gd")
const C=preload("res://scripts/rendering/directional_character_art.gd")
const A=preload("res://scripts/rendering/character_arm_occlusion.gd")
const K=preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const FRAMES:=[0,0,1,6,15,30]
var scale_px:=1.0
var furniture:=F.new()
var actor:=C.new()
var frames:Array=[]
var pot:=Vector2.ZERO
var verification_failed:=false
func _ready():
 set_process(false)
 use_native_object_nodes=false
 use_retained_head_nodes=false
 use_retained_geometry=false
 use_command_retention=false
 _prepare()
 queue_redraw()
func _stove_vessel_motion(_id:int)->Dictionary:
 return {"pot":pot,"lid":pot,"steam_age":-1.0}
func _prepare():
 var controller=Main.new()
 Start.apply(controller.model)
 var stove:Dictionary=controller.model.get_item(1)
 stove.x=8;stove.z=4
 var station:=Vector2(8.5,4.5)
 for r in range(4):
  stove.rot=r
  var key:="probe_%s"%r
  var face:Vector2i=controller.model.workface_cell(stove)
  var pos:Vector2=controller.model.cell_center(face)
  var floor_pos:=pos
  var docking:=(station-pos)*G.DOCK
  var hold_heading:=(station-pos).normalized()
  var anchor:=G.project(pos+docking-station)
  var contact:=G.grip(G.support(r),anchor)
  var snapshot:=G.state(contact,anchor,anchor)
  controller.staff_states=[{"pos":pos}]
  var dst:Vector2i=controller._service_cell(controller.model.get_item(6),face,[],"waiter")
  var route:Array=controller._staff_route(0,dst)
  if route.is_empty():
   verification_failed=true
   frames.append([])
   continue
  _update_character_facing(key,hold_heading)
  motion.update(key,pos+docking,1./60.)
  var points:=[{"grip":snapshot,"foot":anchor,"heading":character_facings[key],"pose":motion.sample(key),"front":(pos+docking-station).dot(Vector2.ONE)+.15>=0.}]
  var first:Vector2=controller.model.cell_center(route[0])
  for index in range(30):
   pos=pos.move_toward(first,1.8/60.)
   docking=docking.move_toward(Vector2.ZERO,1.5/60.)
   var body_world:=pos+docking
   var staff={"art_action":"carrying_plate","pos":pos,"path":route,"index":0,"art_heading":(first-floor_pos).normalized()}
   _update_character_facing(key,_staff_visual_heading(staff,{}))
   motion.update(key,body_world,1./60.)
   var foot:=G.project(body_world-station)
   points.append({"grip":G.state(contact,anchor,foot,floor_pos.distance_to(pos)),"foot":foot,"heading":character_facings[key],"pose":motion.sample(key),"front":(body_world-station).dot(Vector2.ONE)+.15>=0.})
  frames.append(points)
 controller.free()
func _parked_furniture(at:Vector2,r:int):
 art_transform(at,0.,Vector2.ONE*scale_px)
 furniture.a=self;furniture.origin=Vector2.ZERO;furniture.kitchen_height=true;furniture.turn=r
 furniture._stove_base()
 # Scratch visuals only. Two posts join cabinet and raised pan rails.
 for x in [-.13,.13]:
  var a:=K.surface(Vector2(x,-.43),31.,r)
  var b:=K.surface(Vector2(x,-.43),34.+G.PAN_LIFT,r)
  var end:=K.surface(Vector2(x,.26),34.+G.PAN_LIFT,r)
  line(a,b,"627b70",1.25)
  line(b,end,"8fa395",1.25)
 for x in [-.15,.15]:
  var q=Vector2(x,G.PLATE_Z)
  line(K.surface(q,31.,r),K.surface(q,G.PLATE_TOP,r),"6d8677",1.2)
 pot=K.surface(Vector2(0,G.PARK_Z),34.,r)-K.surface(Vector2.ZERO,34.,r)+Vector2(0,-G.PAN_LIFT)
 furniture.draw_stove_vessel(self,Vector2.ZERO,r)
 furniture._stove_controls()
func _hand_pose(local:Vector2,back:bool)->Dictionary:
 var shoulder:=Vector2(7,-24) if back else Vector2(-7,-24)
 var distance:=shoulder.distance_to(local)
 var axis:=(local-shoulder)/maxf(distance,.01)
 var k:=(25.-30.25+distance*distance)/maxf(2.*distance,.01)
 var elbow:=shoulder+axis*k+Vector2(-axis.y,axis.x)*sqrt(maxf(0.,25.-k*k))
 return {"hand":local,"elbow":elbow}
func _person_and_held(at:Vector2,frame:Dictionary,with_dish:bool,walking:bool):
 var foot:Vector2=frame.foot
 var facing:Dictionary=frame.heading
 var basis:=Vector2(float(facing.mirror),1.)
 var back:=bool(facing.back)
 art_transform(at+foot*scale_px,0.,basis*scale_px)
 var options:Dictionary=frame.pose.duplicate(true)
 options.mirror=basis.x
 options.role="waiter";options.action="carrying_plate" if walking else "idle";options.payload="none";options.shirt="95b9bb"
 var body:Vector2=C.leg_pose(options,walking,float(options.get("phase",0.0)),back).body
 var wrist:Vector2=(frame.grip.wrist-foot)*basis-body
 if with_dish:options.stove_contact_probe=_hand_pose(wrist,back)
 actor.draw(self,Vector2.ZERO,0,back,walking,float(options.get("phase",0.0)),true,false,options)
 if with_dish:
  art_transform(at,0.,Vector2.ONE*scale_px)
  _plate(frame.grip.center,1.,false)
 # Plate and wearer render as one combined depth item; no separate high layer
 # follows the actor. Cabinet and vessel occlude both if painter depth says so.
func _draw():
 draw_rect(Rect2(Vector2.ZERO,get_viewport_rect().size),Color("e7e9d7"))
 if verification_failed:return
 for r in range(4):
  for c in range(FRAMES.size()):
   var at:=Vector2(61+c*128,88+r*123)*scale_px
   var frame:Dictionary=frames[r][FRAMES[c]]
   if not frame.front:_person_and_held(at,frame,c>1,c>1)
   _parked_furniture(at,r)
   if c<=1:
    art_transform(at,0.,Vector2.ONE*scale_px)
    _plate(G.support(r),1.,false)
   if frame.front:_person_and_held(at,frame,c>1,c>1)
   # c=1 explicitly shows same stationary plate and mounted wrist at .65.
   # Re-use treated surgical contact stroke only within the existing top.
   if c==1:
    art_transform(at,0.,Vector2.ONE*scale_px)
    var work:=PackedVector2Array()
    for p in [Vector2(-G.HALF,-G.HALF),Vector2(G.HALF,-G.HALF),Vector2(G.HALF,G.HALF),Vector2(-G.HALF,G.HALF)]:
     work.append(K.surface(p,31.,r))
    var foot:Vector2=frame.foot
    var basis:=Vector2(float(frame.heading.mirror),1.)
    var p:Vector2=frame.grip.wrist
    var local:Vector2=(p-foot)*basis
    var hand:=_hand_pose(local,bool(frame.heading.back))
    var e:Vector2=foot+hand.elbow*basis
    var shoulder:Vector2=foot+Vector2(7. if bool(frame.heading.back) else -7.,-24.)*basis
    for ends in [[shoulder,e,4.8],[e,p,4.1]]:
     for shape in Geometry2D.intersect_polygons(A.capsule(ends[0],ends[1],ends[2]),work):
      if shape.size()>=3:art_draw_colored_polygon(shape,col("efe5c7"))
 art_transform(Vector2.ZERO)

extends "res://scripts/rendering/illustrated_cafe.gd"
const ProbeFurniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const ProbeActor=preload("res://scripts/rendering/directional_character_art.gd")
const K=preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const ProbeArm=preload("res://scripts/rendering/character_arm_occlusion.gd")
const STOVE_HALF:=39.0/68.0
const LATERAL=[-.05,-.20,.20,.05]
var probe_furn=ProbeFurniture.new()
var probe_actor=ProbeActor.new()
var camera_scale:float=1.0
var jitter:=Vector2.ZERO
var probe_lift:=0.0
var probe_steam:=false
var rear_overlay_enabled:=true
var departure_phase:=.82

func _ready():
 set_process(false)
 use_native_object_nodes=false
 use_retained_head_nodes=false
 use_retained_geometry=false
 use_command_retention=false
 queue_redraw()

func _stove_vessel_motion(_id:int)->Dictionary:
 return {"pot":Vector2(0,-probe_lift),"lid":Vector2(0,-probe_lift),"steam_age":.43 if probe_steam else -1.0,"steam":1.0 if probe_steam else 0.0}

func _mark(at:Vector2,rotation:int,h:float,tray:float):
 for x in [-.07,.07]:
  var bottom=at+K.surface(Vector2(x,-.49),31.0,rotation)
  var top=at+K.surface(Vector2(x,-.49),h,rotation)
  line(bottom,top,"627b70",1.15)
  line(top,at+K.surface(Vector2(x,.05),h,rotation),"8fa395",1.15)
 if tray<=0.0:return
 var food_at=at+K.surface(Vector2(0,.20),37.0,rotation)
 # A short saddle is supported from worktop below, not a floating plate.
 for x in [-.15,.15]:
  var stem=at+K.surface(Vector2(x,.20),31.0,rotation)
  line(stem,stem.lerp(at+K.surface(Vector2(x,.20),36.3,rotation),tray),"6d8677",1.20)
 outlined_ellipse(food_at+Vector2(0,3.4),Vector2(13.0,4.6)*tray,"bac9b3","708a79",.7)

func _origin_for(r:int)->Vector2:
 var g=Vector2(float(LATERAL[r]),.65).rotated(r*PI/2)+jitter
 return Vector2(39.0*(g.x-g.y),19.5*(g.x+g.y))

func _contact(r:int,t:float)->Dictionary:
 var back=r==0 or r==3
 var mirror=-1.0 if r>=2 else 1.0
 var foot=_origin_for(r)
 var plate=K.surface(Vector2(0,.20),37.0,r)-foot
 plate.x*=mirror
 var shoulder=Vector2(7,-24) if back else Vector2(-7,-24)
 var carry=Vector2(13,-17) if back else Vector2(2,-18)
 var angle=PI*(52.0 if back else 73.0)/64.0
 var lip=Vector2(12.0*cos(angle),5.1*sin(angle))
 var rim=plate+lip
 var neutral=shoulder+Vector2(7,3).normalized()*10.5
 var depart=smoothstep(.78,1.0,t) if back else smoothstep(.65,1.0,t)
 var blend_grip=smoothstep(.86,1.0,t) if back else depart
 var hand=neutral.lerp(rim,smoothstep(0.0,.65,t)) if t<=.65 else rim.lerp(carry,depart)
 var d=shoulder.distance_to(hand)
 assert(d>=1.0 and d<=12.0,"Stove grip outranges stock rig")
 var axis=(hand-shoulder)/d
 var k=(5.5*5.5-6.5*6.5+d*d)/(2.0*d)
 var elbow=shoulder+axis*k+Vector2(-axis.y,axis.x)*sqrt(maxf(0.0,5.5*5.5-k*k))
 var center=hand+(-lip).lerp(Vector2(4,-2),blend_grip)
 center.x*=mirror
 return {"shoulder":shoulder,"hand":hand,"elbow":elbow,"plate":foot+center,"foot":foot,"back":back,"mirror":mirror}

func _panel(at:Vector2,r:int,c:int):
 art_transform(at,0.0,Vector2.ONE*camera_scale)
 var foot=_origin_for(r)
 var back=r==0 or r==3
 var chef=c<=4
 var w=-1.0 if r>=2 else 1.0
 var stationary=K.surface(Vector2(0,.20),37.0,r)
 var t=float([0.0,0.0,0.0,.67,.65,0.0,.65,departure_phase][c])
 var contact:Dictionary=_contact(r,t)
 var show_actor=c in [0,3,4,6,7]
 var show_plate=c>=3
 var carry_plate=c==3 or c>=6
 var settings={"role":"chef" if chef else "waiter","chef_hat":chef,"action":"idle","payload":"none","shirt":"d6b16b" if chef else "95b9bb"}
 if c!=0:settings.stove_contact_probe=contact
 if c==0:
  settings.action="cooking"
  settings.cooking_grip=true
  settings.cooking_elapsed=.43
  settings.cooking_remaining=1.4
  var handle_points=ProbeFurniture.stove_handle_points(r)
  var target=handle_points[0].lerp(handle_points[1],.68)-foot
  target.x*=w
  settings.reach=target
 # Actor body drawn behind stock furniture in away stances, and in front
 # otherwise; visual inspection must decide refinement of forearm depth.
 if show_actor and back:
  art_transform(at+foot*camera_scale,0.0,Vector2(w,1)*camera_scale)
  probe_actor.draw(self,Vector2.ZERO,0,back,false,0.0,true,false,settings)
 art_transform(at,0.0,Vector2.ONE*camera_scale)
 probe_furn.a=self;probe_furn.origin=Vector2.ZERO;probe_furn.kitchen_height=true;probe_furn.turn=r
 probe_furn._stove_base()
 if c==0:probe_furn.draw_stove_heat(self,Vector2.ZERO,r,.43)
 probe_steam=c==0
 probe_lift=float([0.0,17.0,24.0,24.0,24.0,24.0,24.0,24.0][c])
 if c>0:_mark(Vector2.ZERO,r,34.0+probe_lift,0.0 if c<2 else 1.0)
 probe_furn.draw_stove_vessel(self,Vector2.ZERO,r)
 probe_furn._stove_controls()
 if show_actor and not back:
  art_transform(at+foot*camera_scale,0.0,Vector2(w,1)*camera_scale)
  probe_actor.draw(self,Vector2.ZERO,0,back,false,0.0,true,false,settings)
 art_transform(at,0.0,Vector2.ONE*camera_scale)
 if show_plate:_plate(contact.plate if carry_plate else stationary,1.0,false)
 # Redraw only the rear contact clipped to the top, never the whole actor.
 if back and c in [3,4,6,7]:
  if rear_overlay_enabled:_overlay_rear_grip(r,contact)
 elif c in [4,6]:
  var palm:Vector2=foot+Vector2(contact.hand.x*w,contact.hand.y)
  ellipse(palm,Vector2(1.15,.95),"efe5c7")
 art_transform(Vector2.ZERO)

func _draw():
 draw_rect(Rect2(Vector2.ZERO,get_viewport_rect().size),Color("e7e9d7"))
 for r in range(4):
  for c in range(8):
   _panel(Vector2(50+c*95,82+r*104)*camera_scale,r,c)

func worktop(r:int)->PackedVector2Array:
 var top:=PackedVector2Array()
 for q in [Vector2(-STOVE_HALF,-STOVE_HALF),Vector2(STOVE_HALF,-STOVE_HALF),Vector2(STOVE_HALF,STOVE_HALF),Vector2(-STOVE_HALF,STOVE_HALF)]:
  top.append(K.surface(q,31.0,r))
 return top

func _overlay_rear_grip(r:int,contact:Dictionary):
 var top:=worktop(r)
 var basis:=Vector2(float(contact.mirror),1.0)
 var foot:Vector2=contact.foot
 var s:Vector2=foot+contact.shoulder*basis
 var e:Vector2=foot+contact.elbow*basis
 var p:Vector2=foot+contact.hand*basis
 var upper:=ProbeArm.capsule(s,e,4.8)
 var lower:=ProbeArm.capsule(e,p,4.1)
 var paw_shape:=ProbeArm.oval(p,Vector2(1.8,1.55))
 var united:=Geometry2D.merge_polygons(upper,lower)
 if united.is_empty():
  united.append(upper);united.append(lower)
 for shape in united:
  for piece in Geometry2D.intersect_polygons(shape,top):
   if piece.size()>=3:art_draw_colored_polygon(piece,col("efe5c7"))
 for piece in Geometry2D.intersect_polygons(paw_shape,top):
  if piece.size()>=3:art_draw_colored_polygon(piece,col("efe5c7"))

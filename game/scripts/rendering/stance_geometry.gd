extends RefCounted
const DiningPose=preload("res://scripts/rendering/dining_pose.gd")
const CleaningPose=preload("res://scripts/rendering/cleaning_tool_pose.gd")
const CookingPose=preload("res://scripts/rendering/cooking_tool_pose.gd")
const LEG_LENGTH=9.5
const SEATED_LEG_REACH=6.0
# Rounded leg caps overlap the shirt hem. Their centers may sit this far
# below the nominal socket without leaving a gap or changing limb length.
const HIP_COVER=1.25
# Comparison candidate: unladen walking only. These sub-pixel accents consume
# existing lift samples; they never advance cadence or move a stance anchor.
const WALK_CLEARANCE_ACCENT=.60
const WALK_WEIGHT_RISE=.32

static func _lift_accent(settings:Dictionary,left:bool)->float:
 if bool(settings.get("left_stance" if left else "right_stance",true)):return 0.0
 var lift=maxf(0.0,float(settings.get("left_lift" if left else "right_lift",0.0)))
 # Extra corner clearance is already supplied by the contact controller.
 # Fade this purely visual accent out rather than amplify those high steps.
 return WALK_CLEARANCE_ACCENT*minf(lift,1.0)*(1.0-smoothstep(1.0,2.0,lift))*clampf(float(settings.get("blend",0.0)),0.0,1.0)

static func seated_hip(near:bool,facing_back:bool)->Vector2:
 # Short figurine legs share the chair plane and project beyond its front edge.
 # The unchanged actor/body inset is subtracted to express the socket locally.
 var depth=-1.0 if facing_back else 1.0
 var along=Vector2(25,depth*12.5)
 var across=Vector2(-depth*25,12.5)
 var on_seat=along*.20+across*(.15 if near else -.15)+Vector2(0,-18)
 return on_seat-Vector2(4.68,depth*2.34)-Vector2(2,-5.5)

static func leg_pose(settings:Dictionary,walking:bool,phase:float,facing_back:bool,side_profile=false,body_only:=false)->Dictionary:
 var seated=clampf(float(settings.get("seat_mix",0.0)),0,1)
 var far_hip=Vector2(-1.8,-12) if side_profile else (Vector2(-3.7,-12) if facing_back else Vector2(3.7,-12))
 var near_hip=Vector2(1.4,-10.8) if side_profile else (Vector2(3.7,-10.5) if facing_back else Vector2(-3.7,-10.5))
 var near_rest=near_hip;var far_rest=far_hip
 var near_axis=Vector2.RIGHT if side_profile else Vector2(1,-.48 if facing_back else .48).normalized()
 var far_axis=near_axis
 var body=Vector2.ZERO
 var near_angle=0.0
 var far_angle=0.0
 var near_slot=""
 var far_slot=""
 if bool(settings.get("grounded_feet",false)) and not bool(settings.get("dismounting",false)) and not side_profile:
  var mirror=float(settings.get("mirror",1.0))
  var near_left:bool=near_hip.x*mirror<0.0
  near_slot="left" if near_left else "right"
  far_slot="right" if near_left else "left"
  # The floor's near/far depth turns continuously, even when the intact
  # torso selects another of its four drawings. Keep sockets at that depth
  # so a facing change alone cannot make the body hop by 1.5 pixels.
  var rest_axis:Vector2=settings.rest_axis
  near_hip.y=((settings.left_rest if near_left else settings.right_rest) as Vector2).y-rest_axis.y*1.5-LEG_LENGTH
  far_hip.y=((settings.right_rest if near_left else settings.left_rest) as Vector2).y-rest_axis.y*1.5-LEG_LENGTH
  var near_center:Vector2=(settings.left_foot if near_left else settings.right_foot)
  var far_center:Vector2=(settings.right_foot if near_left else settings.left_foot)
  # Ground contact and dismount were already checked for this pair.
  # Bubble poses omit the walking action and keep their original lift.
  var accented:bool=(walking and seated==0.0 and str(settings.get("action","idle"))=="walking"
   and str(settings.get("payload","none"))=="none" and str(settings.get("tool","none"))=="none"
   and float(settings.get("speed",0.0))>0.0)
  var near_accent=_lift_accent(settings,near_left) if accented else 0.0
  var far_accent=_lift_accent(settings,not near_left) if accented else 0.0
  near_center.y-=near_accent;far_center.y-=far_accent
  near_axis=(settings.left_axis if near_left else settings.right_axis);far_axis=(settings.right_axis if near_left else settings.left_axis)
  near_center.x*=mirror;far_center.x*=mirror;near_axis.x*=mirror;far_axis.x*=mirror
  var near_ankle=near_center-near_axis*1.5
  var far_ankle=far_center-far_axis*1.5
  # Move the intact torso only if a turning contact needs lateral room. Feet
  # remain exact world targets; no foot clamp or stretched leg hides slipping.
  # A socket can tuck two pixels across beneath the shirt during a turn.
  # Combined with the small torso translation, this keeps the one-piece leg
  # compact instead of making a nearly horizontal leg lower the whole body.
  var low=maxf(near_ankle.x-near_hip.x-7.5,far_ankle.x-far_hip.x-7.5)
  var high=minf(near_ankle.x-near_hip.x+7.5,far_ankle.x-far_hip.x+7.5)
  body.x=clampf(0.0,low,high) if low<=high else (low+high)*.5
  near_hip.x+=clampf(near_ankle.x-near_hip.x-body.x,-2.0,2.0)
  far_hip.x+=clampf(far_ankle.x-far_hip.x-body.x,-2.0,2.0)
  var near_dx=near_ankle.x-near_hip.x-body.x
  var far_dx=far_ankle.x-far_hip.x-body.x
  var near_y=near_ankle.y-sqrt(maxf(0.0,LEG_LENGTH*LEG_LENGTH-near_dx*near_dx))
  var far_y=far_ankle.y-sqrt(maxf(0.0,LEG_LENGTH*LEG_LENGTH-far_dx*far_dx))
  var support_floor=maxf(near_y-near_hip.y,far_y-far_hip.y)-HIP_COVER
  var weight_rise=WALK_WEIGHT_RISE*maxf(near_accent,far_accent)/WALK_CLEARANCE_ACCENT
  # Lift the intact shirt/head very slightly over mid-step. The exact leg
  # solution clamps this rise before a socket could uncover under the hem.
  body.y=maxf(-weight_rise,support_floor)
  # A symbol only consumes torso translation. Stop before solving the
  # hidden sockets, foot angles, seat axes and shoe positions.
  if body_only:return {"body":body.lerp(Vector2(2,-5.5),seated)}
  # Each full-length leg disappears naturally under the unchanged shirt hem.
  # The raised leg's hip can tuck upward; there are no articulated knees.
  var tucked_near=Vector2(near_hip.x,near_y-body.y)
  var tucked_far=Vector2(far_hip.x,far_y-body.y)
  near_angle=atan2(near_dx,near_ankle.y-near_y)
  far_angle=atan2(far_dx,far_ankle.y-far_y)
  near_hip=tucked_near.lerp(near_rest,seated)
  far_hip=tucked_far.lerp(far_rest,seated)
 else:
  var blend=0.0 if bool(settings.get("dismounting",false)) else clampf(float(settings.get("blend",1.0 if walking else 0.0)),0,1)
  body.y=-absf(sin(phase*TAU))*.40*blend if walking else 0.0
  if body_only:return {"body":body.lerp(Vector2(2,-5.5),seated)}
  var angle=sin(phase*TAU)*.18*blend if walking else 0.0
  near_angle=-angle;far_angle=angle
 # Ground locomotion has no seat interpolation. Keep the final shoe
 # normalization even at zero blend, including on tight turns.
 var seat_axis:=Vector2.ZERO
 if seated>0.0:
  body=body.lerp(Vector2(2,-5.5),seated)
  near_hip=near_hip.lerp(seated_hip(true,facing_back),seated)
  far_hip=far_hip.lerp(seated_hip(false,facing_back),seated)
  seat_axis=Vector2(1,-.5 if facing_back else .5).normalized()
  near_axis=near_axis.lerp(seat_axis,seated)
  far_axis=far_axis.lerp(seat_axis,seated)
 near_axis=near_axis.normalized()
 far_axis=far_axis.normalized()
 var near_foot=near_hip+Vector2(sin(near_angle),cos(near_angle))*LEG_LENGTH
 var far_foot=far_hip+Vector2(sin(far_angle),cos(far_angle))*LEG_LENGTH
 if seated>0.0:
  near_foot=near_foot.lerp(near_hip+seat_axis*SEATED_LEG_REACH,seated)
  far_foot=far_foot.lerp(far_hip+seat_axis*SEATED_LEG_REACH,seated)
 return {"body":body,"near_hip":near_hip,"far_hip":far_hip,"near_foot":near_foot,"far_foot":far_foot,"near_axis":near_axis,"far_axis":far_axis,"near_slot":near_slot,"far_slot":far_slot}

static func solve_legs(settings:Dictionary,walking:bool,phase:float,back:bool,profile:bool,staff:bool,action:String)->Dictionary:
 var legs=leg_pose(settings,walking,phase,back,profile)
 if staff and action=="cooking":
  # A small upper-body weight transfer drives the scoop while the shoes stay
  # planted. Solve the short legs back to their original ground anchors.
  legs=CookingPose.apply_body_weight(legs,float(settings.get("cooking_elapsed",0.0)),LEG_LENGTH,float(settings.get("cooking_remaining",-1.0)),float(settings.get("cooking_strength",1.0)))
 return legs

static func body_offset(settings:Dictionary,walking:bool,phase:float) -> Vector2:
 return leg_pose(settings,walking,phase,bool(settings.get("view_back",false)),false,true).body

static func head_bounds(species:int,side_profile=false,with_hat=false) -> Rect2:
 # The outer ear/skull extents used by head() and profile_head(), including hat.
 var top=[-73.0 if side_profile else -72.0,-59.0 if side_profile else -60.0,-53.7 if side_profile else -54.4][posmod(species,3)]
 if with_hat:top=minf(top,-63.5)
 return Rect2(Vector2(-14.5,top),Vector2(29.0,-25.0-top))

const DRINK_HAND_TO_CUP := Vector2(4,3)
static func shoe_outline(ankle:Vector2,axis:Vector2)->Array:
 var center=ankle+axis*1.5;var across=axis.orthogonal();var outline=[]
 for q in [Vector2(-3.9,-1.25),Vector2(-2.8,-2.0),Vector2(1.4,-2.2),Vector2(3.5,-1.6),Vector2(4.1,-.3),Vector2(3.5,1.45),Vector2(1.4,2.15),Vector2(-2.8,1.9),Vector2(-3.9,.95)]:outline.append(center+axis*q.x+across*q.y)
 return outline
static func carry_anchor(away:bool)->Vector2:return Vector2(13,-17) if away else Vector2(2,-18)

extends RefCounted
const K=preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const F=preload("res://scripts/rendering/illustrated_furniture.gd")
const RIM:=Vector2(14.,6.4)
const PLATE_Z:=.26
const PLATE_TOP:=33.0
const ARM:=10.5
const HALF:=39.0/68.
const DOCK:=.40
const PAN_LIFT:=35.0
const PARK_Z:=.035

static func project(p:Vector2)->Vector2:
 return Vector2((p.x-p.y)*39.0,(p.x+p.y)*19.5)
static func support(r:int)->Vector2:
 return K.surface(Vector2(0,PLATE_Z),PLATE_TOP,r)
static func rim(p:Vector2)->PackedVector2Array:
 var points:=PackedVector2Array()
 for i in range(128):points.append(p+Vector2.from_angle(TAU*float(i)/128.0)*RIM)
 return points
static func support_radius(r:int)->float:
 # Invert projection at tabletop elevation; both physical plate lip and
 # lower ceramic (y+.8) must stay within the authored full cabinet.
 var max_q:=0.0
 for p in rim(Vector2.ZERO):
  for y in [0.,.8]:
   var relative=p+Vector2(0,y)
   var local:=Vector2(relative.x/68.+relative.y/34.,relative.y/34.-relative.x/68.).rotated(-r*PI*.5)
   local.y+=PLATE_Z
   max_q=maxf(max_q,maxf(absf(local.x),absf(local.y)))
 return max_q
static func shoulders(foot:Vector2)->Array[Vector2]:
 return [foot+Vector2(-7,-24),foot+Vector2(7,-24)]
static func grip(center:Vector2,foot:Vector2)->Dictionary:
 var pair:=shoulders(foot)
 var best_dist:=INF
 var best:=Vector2.ZERO
 for point in rim(center):
  var worst:=maxf(point.distance_to(pair[0]),point.distance_to(pair[1]))
  if worst<best_dist:
   best=point;best_dist=worst
 return {"wrist":best,"offset":center-best,"arm":best_dist}
static func state(contact:Dictionary,initial_foot:Vector2,current_foot:Vector2,step:=0.)->Dictionary:
 # Keep the initial grip exact through mirror change. Only after real
 # foot progress settles the hand and plate into a lower shared carry pose.
 var advance:=smoothstep(.065,.62,step)
 var relative:Vector2=contact.wrist-initial_foot
 var wrist:=current_foot+relative.lerp(Vector2(0.,-16.9),advance)
 var radial:Vector2=-contact.offset/RIM
 var grip_angle:=lerp_angle(radial.angle(),-PI*.5,advance)
 var offset:=-Vector2.from_angle(grip_angle)*RIM
 return {"wrist":wrist,"center":wrist+offset}
static func vessel(r:int,lift:=PAN_LIFT,park_z:=PARK_Z)->Array[PackedVector2Array]:
 var result:Array[PackedVector2Array]=[]
 var motion:=K.surface(Vector2(0.,park_z),34.0,r)-K.surface(Vector2.ZERO,34.0,r)+Vector2(0,-lift)
 var c:=K.surface(Vector2.ZERO,34.0,r)+motion
 var body:=PackedVector2Array()
 for i in range(33):
  var a:=PI+PI*float(i)/32.
  body.append(c+Vector2(cos(a)*8.5*F.PAN_WIDTH,-7.+sin(a)*4.2*F.PAN_DEPTH))
 for i in range(33):
  var a:=PI*float(i)/32.
  body.append(c+Vector2(cos(a)*7.*F.PAN_WIDTH,sin(a)*1.4*F.PAN_DEPTH))
 result.append(body)
 var lid:=PackedVector2Array()
 for i in range(64):lid.append(c+Vector2(0,-7.6)+Vector2.from_angle(TAU*float(i)/64.)*Vector2(8.4*F.PAN_WIDTH,4.1*F.PAN_DEPTH))
 result.append(lid)
 var h:=F.stove_handle_points(r)
 var ht:=motion
 result.append(preload("res://scripts/rendering/character_arm_occlusion.gd").capsule(h[0]+ht,h[1]+ht,2.2))
 return result
static func touches_vessel(center:Vector2,pan:Array[PackedVector2Array])->bool:
 for area in pan:
  for p in [rim(center),rim(center+Vector2(0,.8))]:
   if not Geometry2D.intersect_polygons(area,p).is_empty():return true
 return false

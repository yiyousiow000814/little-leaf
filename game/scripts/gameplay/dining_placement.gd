extends RefCounted
## Pure presentation coordinates. Model cells, routes and saved positions stay put.
const CHAIR_REST=.13
const CHAIR_PULL=.15
const DOCK_SPEED=.30
const TABLE_HEIGHT=27.0
# Authored table geometry, shared by drawing and display-only contact checks.
# Project the four .345-tile foot centres from the Blender oak model.
const BASIC_LEGS=[Vector2(-26.91,0),Vector2(26.91,0),Vector2(0,-13.455),Vector2(0,13.455)]
const COTTAGE_LEGS=[Vector2(-.32,-.32),Vector2(.32,-.32),Vector2(-.32,.32),Vector2(.32,.32)]
const REFINED_LEGS=[Vector2(-.30,-.30),Vector2(.30,-.30),Vector2(-.30,.30),Vector2(.30,.30)]
# One complete ground tile at the furniture painter's 34:17 basis.
const SQUARE_HALF=39.0/(2.0*34.0)
const SQUARE_TOP=[Vector2(-SQUARE_HALF,-SQUARE_HALF),Vector2(SQUARE_HALF,-SQUARE_HALF),Vector2(SQUARE_HALF,SQUARE_HALF),Vector2(-SQUARE_HALF,SQUARE_HALF)]
const COTTAGE_APRON=[Vector2(-.45,-.45),Vector2(.45,-.45),Vector2(.45,.45),Vector2(-.45,.45)]
const REFINED_TOP=[Vector2(-.45,-.27),Vector2(-.27,-.45),Vector2(.27,-.45),Vector2(.45,-.27),Vector2(.45,.27),Vector2(.27,.45),Vector2(-.27,.45),Vector2(-.45,.27)]
# Conservative contact area inside the rounded corners.
const WIPE_AREA=Vector2(25,12)
# One presentation clock. Leave a clear beat after the final spark;
# the simulation hands off at .65, while the plate is still on the table.
const RECALL_START=.12
const RECALL_END=.44
const PLATE_REACH=RECALL_END+.04
const PLATE_PULL=.65
const PLATE_LIFT=.77
const PLATE_OFFSET=.14
const CUP_SIDE=.24
static func seat_support(progress:float)->float:
 return clampf((.50-progress)/.30,0,1)
static func plane(point:Vector2)->Vector2:
 return Vector2((point.x-point.y)*34,(point.x+point.y)*17-TABLE_HEIGHT)
static func cup_offset(front:Vector2)->Vector2:
 return -front*.33+Vector2(-front.y,front.x)*CUP_SIDE

# Keep the dish fixed on the tabletop while the waiter approaches. The
# ground projects at 39:19.5, the tabletop artwork at 34:17. Both hands
# meet the near rim before drawing it to the rig's two-paw grip.
static func pickup_position(table:Vector2,front:Vector2,heading:Vector2,phase:float)->Vector3:
 var start=(table*39.0+front*PLATE_OFFSET*34.0)*sqrt(2.0)
 var grip=heading.normalized()*(11.6+sqrt(17.3*17.3-11.0*11.0))
 var center=start.lerp(grip,smoothstep(PLATE_PULL,PLATE_LIFT,phase))
 return Vector3(center.x,TABLE_HEIGHT/.8660254,center.y)

static func layout(toward_guest:Vector2)->Dictionary:
 var front=toward_guest.normalized() if toward_guest.length_squared()>.01 else Vector2.DOWN
 var side=Vector2(-front.y,front.x)
 return {"plate":plane(front*PLATE_OFFSET),"cup":plane(cup_offset(front)),"vase":plane(-front*.32-side*.04),"front":front,"side":side}
static func target_dock(toward_table:Vector2,eating:bool)->Vector2:
 return toward_table.normalized()*CHAIR_PULL if eating else Vector2.ZERO

static func table_height(height:float)->float:
 # Keep floor contacts fixed while lowering the dining top and supports together.
 return height if height<=1.0 else 1.0+(height-1.0)*(TABLE_HEIGHT-1.0)/32.0

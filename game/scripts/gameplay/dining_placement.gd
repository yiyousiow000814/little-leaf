extends RefCounted
## Pure presentation coordinates. Model cells, routes and saved positions stay put.
const CHAIR_PULL=.37
const DOCK_SPEED=1.4
const TABLE_HEIGHT=27.0
const BASIC_SQUARE_EASE=2.6
# Authored table geometry, shared by drawing and display-only contact checks.
const BASIC_LEGS=[Vector2(-17,-5),Vector2(18,-5),Vector2(-16,6),Vector2(17,6)]
const COTTAGE_LEGS=[Vector2(-.32,-.32),Vector2(.32,-.32),Vector2(-.32,.32),Vector2(.32,.32)]
const REFINED_LEGS=[Vector2(-.30,-.30),Vector2(.30,-.30),Vector2(-.30,.30),Vector2(.30,.30)]
# One complete ground tile at the furniture painter's 34:17 basis.
const SQUARE_HALF=39.0/(2.0*34.0)
const SQUARE_TOP=[Vector2(-SQUARE_HALF,-SQUARE_HALF),Vector2(SQUARE_HALF,-SQUARE_HALF),Vector2(SQUARE_HALF,SQUARE_HALF),Vector2(-SQUARE_HALF,SQUARE_HALF)]
const COTTAGE_APRON=[Vector2(-.45,-.45),Vector2(.45,-.45),Vector2(.45,.45),Vector2(-.45,.45)]
# Preserve the brass bevel's chamfer ratio on the shared full-cell extent.
const REFINED_CHAMFER=SQUARE_HALF*.6
const REFINED_TOP=[Vector2(-SQUARE_HALF,-REFINED_CHAMFER),Vector2(-REFINED_CHAMFER,-SQUARE_HALF),Vector2(REFINED_CHAMFER,-SQUARE_HALF),Vector2(SQUARE_HALF,-REFINED_CHAMFER),Vector2(SQUARE_HALF,REFINED_CHAMFER),Vector2(REFINED_CHAMFER,SQUARE_HALF),Vector2(-REFINED_CHAMFER,SQUARE_HALF),Vector2(-SQUARE_HALF,REFINED_CHAMFER)]
const ROUND_TOP=Vector2(25,12)
const PLATE_OFFSET=.14
const CUP_SIDE=.24
static func plane(point:Vector2)->Vector2:
 return Vector2((point.x-point.y)*34,(point.x+point.y)*17-TABLE_HEIGHT)
static func basic_surface(at:Vector2=Vector2.ZERO)->Array:
 # One world cell at the unchanged table plane. The visible and contact paths share it.
 var result=[]
 for q in SQUARE_TOP:result.append(at+plane(q))
 return result

static func layout(toward_guest:Vector2)->Dictionary:
 var front=toward_guest.normalized() if toward_guest.length_squared()>.01 else Vector2.DOWN
 var side=Vector2(-front.y,front.x)
 return {"plate":plane(front*PLATE_OFFSET),"cup":plane(-front*.33+side*CUP_SIDE),"vase":plane(-front*.32-side*.04),"front":front,"side":side}
static func target_dock(toward_table:Vector2,eating:bool)->Vector2:
 return toward_table.normalized()*CHAIR_PULL if eating else Vector2.ZERO

static func table_height(height:float)->float:
 # Keep floor contacts fixed while lowering the dining top and supports together.
 return height if height<=1.0 else 1.0+(height-1.0)*(TABLE_HEIGHT-1.0)/32.0

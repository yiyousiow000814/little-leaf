extends RefCounted
## Two-degree Blender exposures plus exact, full-resolution street headings.
const TURN_COUNT := 91
const COUNT := TURN_COUNT + 2
const CANVAS := Vector2i(240,216)
const SIZE := CANVAS * Vector2i(4,2)
# Trim only transparent margins, keeping the same ground pivot and pixel scale.
const TURN_CROP := Rect2i(12,-2,216,200)
const COLUMNS := 13
const TURN_SIZE := TURN_CROP.size * Vector2i(COLUMNS,7)

static func turn(index:int) -> bool:
	return index<TURN_COUNT

static func nearest(angle:float) -> int:
	var degrees := absf(rad_to_deg(angle))
	if absf(degrees-45.)<=.5:return TURN_COUNT
	if absf(degrees-135.)<=.5:return TURN_COUNT+1
	return roundi(degrees*.5)

static func region(index:int) -> Rect2i:
	if not turn(index):
		return Rect2i(Vector2i(index-TURN_COUNT,0)*CANVAS*2,CANVAS*2)
	@warning_ignore("integer_division")
	return Rect2i(Vector2i(index%COLUMNS,index/COLUMNS)*TURN_CROP.size,TURN_CROP.size)

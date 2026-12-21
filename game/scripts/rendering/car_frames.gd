extends RefCounted
## Keep high resolution road and bay headings resident. Load the 35 other
## five-degree exposures only for vehicles entering or leaving the lot.
const COUNT := 37
const CELL := Vector2i(240,216)
const SIZE := CELL * Vector2i(4,2)
const TURN_SIZE := CELL * Vector2i(7,5)

static func turn(index:int) -> bool:
	return index!=9 and index!=27

static func region(index:int) -> Rect2i:
	if not turn(index):
		return Rect2i(Vector2i(0 if index==9 else 2,0)*CELL,CELL*2)
	var slot := index-int(index>9)-int(index>27)
	@warning_ignore("integer_division")
	return Rect2i(Vector2i(slot%7,slot/7)*CELL,CELL)

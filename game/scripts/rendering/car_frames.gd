extends RefCounted
## One half turn, front to rear. Road and bay headings use double resolution.
const COUNT := 37
const CELL := Vector2i(240,216)
const SIZE := CELL * Vector2i(8,6)

static func region(index:int) -> Rect2i:
	if index==9 or index==27:
		return Rect2i(Vector2i(0 if index==9 else 2,0)*CELL,CELL*2)
	@warning_ignore("integer_division")
	var offset := Vector2i(4+index%4,index/4) if index<8 else Vector2i(index%8,1+index/8)
	return Rect2i(offset*CELL,CELL)

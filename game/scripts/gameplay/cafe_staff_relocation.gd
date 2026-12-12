extends RefCounted
## Physical point clearance shared by floor-cleaning approach.
static func point_clear(model,point:Vector2,layout:Array)->bool:
 var cell=Vector2i(point.floor())
 if cell.x<1 or not model.is_floor_owned(cell):return false
 for item in layout:
  if str(item.kind)=="rug":continue
  var bounds=Rect2(model.furniture_bounds(item))
  if point.distance_squared_to(point.clamp(bounds.position,bounds.end))<model.STAFF_PLACEMENT_RADIUS*model.STAFF_PLACEMENT_RADIUS:return false
 return true


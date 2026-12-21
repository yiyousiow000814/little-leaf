extends RefCounted
## Imported partitions still affect picking, routes, storage and reconciliation.
## Seed the saved shape directly. New construction is perimeter-only.
static func install(model,axis:String,x:int,z:int,height:String="full")->bool:
 var walls=model.WallGeometry
 if not model.get_wall(walls.key(axis,x,z)).is_empty():return false
 var price=model.wall_price(height)
 var shape=walls.make(axis,x,z,height)
 model.built_walls.append(walls.installed("wall:%d"%model._next_wall_id,shape,price,price/2))
 model._next_wall_id+=1
 model._notify()
 return true

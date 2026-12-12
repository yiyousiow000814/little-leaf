extends RefCounted
## Model transaction exercise. Does not drive or qualify drag previews.
const View=preload("res://furniture_view.gd")
const STEPS=[50,70,90,110,130,150,170]
var owner
var model
var view
var id=-1
var cell=Vector2i.ZERO
var signature=[]
var events=[]
var instance=0

func _init(controller):
 owner=weakref(controller)
 model=controller.game.model
 model.coins=10000000
 model.begin_decoration_session()
 if controller.world:
  view=View.new(controller.painter)
  for layer in controller.order:
   if layer[2] in controller.cars:continue
   signature.append([layer[2],layer[2].transform,layer[2].texture])

func find_cell(turn):
 for z in range(1,9):
  for x in range(1,9):
   if Vector2i(x,z)!=cell and model.can_place("bookshelf",x,z,id,turn,[]):
    cell=Vector2i(x,z)
    return true
 return false

func apply(step:int)->bool:
 match step:
  0:
   if not find_cell(0):return false
   id=model._next_item_id
   return model.place("bookshelf",cell.x,cell.y,0,[])
  1,2,3:
   return model.move(id,cell.x,cell.y,step,[])
  4:
   return find_cell(3) and model.move(id,cell.x,cell.y,3,[])
  5:return model.store_item(id)
  6:return model.place_stored(id,cell.x,cell.y,0,[])
 return false

func advance(i:int):
 var step=STEPS.find(i)
 if step<0 or events.size()!=step:return
 var controller=owner.get_ref()
 if not controller.require(apply(step),"Layout step %s failed: %s"%[step,model.last_error]):return
 var item=model.get_item(id)
 events.append([i,id,cell.x,cell.y,item.get("rot",-1),model.coins])
 if not view:
  controller.art.queue_redraw()
  return
 if step==5:
  controller.require(item.is_empty() and id in model.stored_ids("bookshelf"),"Storage ownership")
  view.erase(id)
  instance=0
 else:
  if not controller.require(view.apply(controller.art,item),"Unsupported layout part"):return
  var node=view.owners[id]["bookshelf"]
  if instance:controller.require(instance==node.get_instance_id(),"Rotation replaced sprite")
  instance=node.get_instance_id()
  var old=view.changes
  controller.require(view.apply(controller.art,item) and old==view.changes,"Duplicate write")
  controller.require(controller.painter.valid(),"Order after edit")
 for row in signature:
  controller.require(row[0].transform==row[1] and row[0].texture==row[2],"Unrelated layer mutated")

func finish():
 var controller=owner.get_ref()
 controller.report["edits"]=events
 controller.require(events.size()==STEPS.size(),"Layout coverage")
 if view:
  controller.report["writes"]=[view.creates,view.changes,view.drops]
  controller.require(view.creates==2 and view.drops==1 and view.changes==6,"Layout churn")
 model.finish_decoration_session()

# Outside the measurement window. Exercise the actual half-price resale
# after commit, then cancel twelve independent purchase sessions. Do not
# treat frame-delayed deletion as immediate destruction.
func lifecycle():
 var controller=owner.get_ref()
 var saved_mode=controller.game.process_mode
 controller.game.process_mode=Node.PROCESS_MODE_DISABLED
 var wallet=model.coins
 var quoted=model.logical_refund(id)
 var released=[]
 if view:released.append(weakref(view.owners[id]["bookshelf"]))
 if not controller.require(model.remove(id) and model.coins==wallet+quoted,"Resale quote changed"):return
 if view:view.erase(id)
 var balance=model.coins
 var original=model.items.duplicate(true)
 var live=[]
 for n in 12:
  model.begin_decoration_session()
  id=model._next_item_id
  if not controller.require(model.place("bookshelf",cell.x,cell.y,n%4,[]),"Repurchase failed"):return
  if view:
   if not controller.require(view.apply(controller.art,model.get_item(id)),"Repurchase display"):return
   released.append(weakref(view.owners[id]["bookshelf"]))
  if not controller.require(model.cancel_decoration_session(),"Cancel failed"):return
  if view:view.erase(id)
  controller.require(model.coins==balance and model.items==original and model.get_item(id).is_empty(),"Cancel changed inventory")
  await RenderingServer.frame_post_draw
  if view:
   controller.require(view.owners.is_empty() and controller.painter.valid(),"Stale sprite after cancel")
   live.append(controller.stage.get_child_count())
 await RenderingServer.frame_post_draw
 for reference in released:controller.require(reference.get_ref()==null,"Detached sprite retained")
 if view:
  controller.require(live.min()==live.max() and view.creates==view.drops,"Unbounded purchase cycle")
  for row in signature:
   controller.require(row[0].transform==row[1] and row[0].texture==row[2],"Unrelated sprite changed")
 controller.report["cycles"]={"resale":quoted,"balance":balance,"cancelled":12,"released":released.size(),"children":live}
 controller.game.process_mode=saved_mode

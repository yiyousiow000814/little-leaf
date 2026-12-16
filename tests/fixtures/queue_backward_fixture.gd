extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
func _initialize():run.call_deferred()
func run():
 var model=Model.new()
 var mode=OS.get_environment("QUEUE_COMPAT_MODE")
 var input=OS.get_environment("QUEUE_COMPAT_INPUT")
 var output=OS.get_environment("QUEUE_COMPAT_OUTPUT")
 var ok=true
 if mode=="produce":
  model._spawn_walkers(2)
  model._spawn_customer()
  model.OutsideQueue.advance(model,65.0)
  model._spawn_customer()
  model.OutsideQueue.advance(model,.5)
  ok=model.outside_queue.size()==2 and model.customers.size()==2 and model.outside_queue[0].phase=="outside_passing" and model.outside_queue[1].phase=="outside_approach"
 else:
  ok=model.load_save(input)
  if ok and mode=="baseline-read":model.OutsideQueue.advance(model,1.0)
 if ok:ok=model.save(output)
 var queue=model.get("outside_queue")
 print("QUEUE_BACKWARD_RESULT ",JSON.stringify({"mode":mode,"ok":ok,"error":model.last_error,"customers":model.customers.size(),"queue":queue.size() if queue is Array else null,"next_id":model._next_customer_id,"user_data":OS.get_user_data_dir()}))
 quit(0 if ok else 1)

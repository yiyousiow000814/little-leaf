# Stage-only split points. Capture the actual original painter commands on
# each side of an insertion. The service run only samples moving residents.
var world_stage=false
var collect_street=false
func stage_break(depth:float,tie:String):
	if world_stage and clean_plate:
		boundaries.append([canvas_stream.cursor,depth,tie,false])

func stage_tree(tree):
	stage_break(-800.0+tree.depth,"0"+str(tree.tree_id))
	_draw_depth_tree(tree)

func street_actor(key,depth,tie):
	if collect_street:
		current_actor={"motion_key":"outside/"+str(key),"entry":{"id":tie},"depth":depth,"type":"1"}

func collect_exterior():
	collect_street=true
	_draw_bus_stop_people(true)
	_draw_bus_stop_people(false)
	_draw_street_people(true)
	collect_street=false
	current_actor={}


# Store positions only. Reordering, removal and replacement must resolve
# the current record even when callers bypass a model revision bump.
var stage_slots={}
var slot_rebuilds=0
func stage_item(id:int)->Dictionary:
	if not quiet_stage:return _presentation_item(id)
	if id<0:return {}
	var items=game.model.items
	var slot=int(stage_slots.get(id,-1))
	if slot>=0 and slot<items.size() and int(items[slot].id)==id:return items[slot]
	if stage_slots.size()>items.size():stage_slots.clear()
	slot_rebuilds+=1
	for i in items.size():stage_slots[int(items[i].id)]=i
	slot=int(stage_slots.get(id,-1))
	if slot>=0 and slot<items.size() and int(items[slot].id)==id:return items[slot]
	return {}

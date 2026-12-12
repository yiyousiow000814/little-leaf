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

# These slots contain render state only. A fresh pose and current action
# must match. The source of table orientation is the first guest at a table.
class SeatedView:
	var pose:Dictionary
	var row:Array
	var seen:int

var seat_views={}
var stage_chairs={}
var seat_reuses=0
var staging_tick=0
var seats_expired=[]
var stage_surfaces={}

func stage_table_surface(id,drink):
	if not quiet_stage or not terrain_stage:return _table_surface_point(id,drink)
	if not stage_chairs.has(id):return _table_surface_point(id,drink)
	var chair=stage_item(stage_chairs[id])
	var table=stage_item(id)
	if chair.is_empty() or table.is_empty():return _table_surface_point(id,drink)
	var direction=Vector2(chair.x-table.x,chair.z-table.z).normalized()
	if not stage_surfaces.has(direction):
		if stage_surfaces.size()>=16:stage_surfaces.clear()
		stage_surfaces[direction]=DiningPlacement.layout(direction)
	return stage_surfaces[direction].cup if drink else stage_surfaces[direction].plate

func stage_seated(e,pose,action,moving,payload,progress,reach):
	if moving or e.type!="guest" or action!="ordering" or pose.seat_mix!=1.0:return null
	if payload!="none" or e.entry.get("art_tool","none")!="none" or pose.dismounting:return null
	var slot:SeatedView=seat_views.get(e.motion_key)
	if slot==null:
		slot=SeatedView.new()
		seat_views[e.motion_key]=slot
	slot.seen=staging_tick
	if slot.row.is_empty() or slot.pose!=pose:
		slot.pose=pose.duplicate(true)
		return slot
	var row=slot.row
	row[1]=_art_transform
	row[7].progress=progress
	row[7].reach=reach
	row[7].blink=fposmod(game.animation_time+int(e.entry.id)*1.73,4.6)<.13
	row[8]=e.depth
	rows.append(row)
	seat_reuses+=1
	return slot

func retire_seats():
	seats_expired.clear()
	for key in seat_views:
		if seat_views[key].seen!=staging_tick:seats_expired.append(key)
	for key in seats_expired:seat_views.erase(key)

extends "compare.gd"
# Additional A18 stress pass. Same cameras. Do not rely on proximity opening all leaves.
var all_rooms
var controller
var checks=0
func after_stream():
	if is_instance_valid(controller):controller.set_process(false)
func tick(delta):
	super.tick(delta)
	# entries._stream re-enables proximity processing after every forced LOD update.
	if is_instance_valid(controller):
		controller.set_process(false)
		if live and checks%60==0:confirm_open("sample",false)
		checks+=1
func capture(key,at,aim,fov,hour,duration):
	if not duration or not key.left(5) in ["11051","11082","11084"]:return
	var ent=world.get_node("entries")
	world.cam.position=at
	world.update_lod(true)
	after_stream()
	await process_frame
	controller=ent
	ent.set_process(false)
	if not all_rooms:
		all_rooms=ent.active.wheat[0].get_node("A18Rooms")
		# Freeze the automatic door approach while holding all leaves open.
		for id in all_rooms.rooms.OUTER:all_rooms.set_outer(id,true)
		for row in all_rooms.inner:all_rooms.set_door(row[0],row[1],true)
		await create_timer(.92).timeout
	confirm_open(key)
	await super.capture(key,at,aim,fov,hour,duration)
	confirm_open(key)
func confirm_open(key,verbose=true):
	var count=0
	for id in all_rooms.rooms.OUTER:
		var o=all_rooms.rooms.OUTER[id]
		var opened=all_rooms.sample.is_open(o[1]) if o[0]=="11082" else all_rooms.slope.is_open(id)
		if opened:count+=1
	for row in all_rooms.inner:
		if all_rooms.rooms.inside[row[0]].open[row[1]]:count+=1
	if verbose:print("OPEN ",key," ",count,"/18 checks ",checks)
	if count!=18:push_error("Not all doors open");quit(3)

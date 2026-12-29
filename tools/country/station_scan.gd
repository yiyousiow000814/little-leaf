extends SceneTree
## Feed the baker with the same triangles that survive the door and lining cuts.
var out=OS.get_environment("CAFE_OUT")
func _initialize():call_deferred("run")
func record(offset,kind,parts):
	var f=FileAccess.open(out.path_join("%s-%d.raw"%[int(offset),kind]),FileAccess.WRITE)
	for bytes in parts:f.store_buffer(bytes)
	f.close()
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var places=world.get_node("places")
	places.record_finish=record
	world.cam.look_at_from_position(Vector3(8945,63,7104),Vector3(8945,63,7091))
	world.update_lod(true)
	for i in 900:
		world.update_lod()
		await process_frame
		if i>90 and places.active.size()>=places.wanted.size():break
	print("Survey ",places.active.size(),"/",places.wanted.size())
	world.free()
	quit()

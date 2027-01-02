extends SceneTree
var dir:String
var seen:={}
var lock:=Mutex.new()
var target:String
func _initialize():call_deferred("run")

func record(street,key,geometry):
	if street!=target:return
	lock.lock()
	var fp=FileAccess.open(dir.path_join(key+".raw"),FileAccess.WRITE)
	for b in geometry:fp.store_buffer(b)
	fp.close()
	seen[key]=true
	lock.unlock()

func run():
	var args=OS.get_cmdline_user_args()
	target=args[0]
	dir=OS.get_environment("CAFE_OUT")
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var craft=world.get_node("places").craft
	var info=craft.index[target]
	craft.capture=record
	for key in info.points:
		world.cam.position=Vector3(key[0],key[1]+1.7,key[2])
		world.update_lod(true)
		var deadline:=Time.get_ticks_msec()+1300
		while Time.get_ticks_msec()<deadline:
			OS.delay_msec(3)
			world.update_lod()
			await process_frame
	lock.lock()
	var captured=seen.duplicate()
	lock.unlock()
	print("Baked inputs ",target," ",captured.size()," / ",info.rows.size())
	for k in info.rows:
		if not captured.has(k):print("Missing ",k," ",info.rows[k])
	world.queue_free()
	for i in 6:await process_frame
	quit(0 if captured.size()==info.rows.size() else 1)

extends SceneTree
var dir:String
var seen:={}
var target:String
func _initialize():call_deferred("run")

func record(street,key,geometry):
	if street!=target:return
	var fp=FileAccess.open(dir.path_join(key+".raw"),FileAccess.WRITE)
	for b in geometry:fp.store_buffer(b)
	fp.close()
	seen[key]=true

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
		for i in 160:
			await create_timer(.014).timeout
			world.update_lod()
			await process_frame
	print("Baked inputs ",target," ",seen.size()," / ",info.rows.size())
	for k in info.rows:
		if not seen.has(k):print("Missing ",k," ",info.rows[k])
	world.queue_free()
	for i in 6:await process_frame
	quit(0 if seen.size()==info.rows.size() else 1)

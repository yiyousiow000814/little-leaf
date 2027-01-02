extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var game=preload("res://terrain/world.tscn").instantiate()
	game.manual=true
	root.add_child(game)
	game.set_process(false)
	var out:=FileAccess.open(OS.get_cmdline_user_args()[0].path_join("physics.csv"),FileAccess.WRITE)
	out.store_line("name,u,v,east,south,target,soil,walk_surface,clear")
	var jobs=[
		["16606 entry",0.,-2.6,12.90],["57 south left",-4.2,0.,12.90],["57 south",0.,0.,12.90],
		["57 south right",4.2,0.,12.90],["annex",19.8,-2.25,12.90],["57 lower hall",0.,4.,12.90],
		["57 stairs",8.5,4.45,12.90],["57 north",-3.,9.5,20.40],["near platform",-3.,12.2,20.40],
		["56",0.,24.7,20.40],["47 lamp",34.,24.7,23.012],["55 deck",40.9,18.5,25.45],["55 stairs near",30.,13.4,20.75],["55 stairs far",30.,24.7,20.75]]
	var walker=game.walk
	for j in jobs:
		var p:=Vector3(6131.18+.1205*j[1]+.9927*j[2],j[3],10851.77+.9927*j[1]-.1205*j[2])
		game.cam.position=p+Vector3.UP*1.7
		walker.enter(game.cam.position)
		game.update_lod()
		for i in 100:
			await process_frame
		walker.refresh()
		for i in 4:await physics_frame
		var soil:float=game.height_at(p.x,p.z)
		var surface:float=walker.ground(p)
		var blocked:bool=walker.barrier(p)
		print(j[0]," soil ",soil," floor ",surface," blocked ",blocked)
		out.store_line("%s,%.2f,%.2f,%.3f,%.3f,%.2f,%.3f,%.3f,%s"%[j[0],j[1],j[2],p.x,p.z,p.y,soil,surface,not blocked])
		walker.leave()
		await process_frame
	out.close()
	game.queue_free()
	for i in 5:await process_frame
	quit()

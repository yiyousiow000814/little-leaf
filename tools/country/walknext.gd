extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var game = load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var out = OS.get_environment("CAFE_OUT")
	var src = FileAccess.open(out.path_join("points96.csv"),FileAccess.READ)
	var dst = FileAccess.open(out.path_join("point_results.csv"),FileAccess.WRITE)
	var title = src.get_csv_line()
	title.append_array(["游戏地面","与参考绝对高差","1米处最大地面落差","行走层高","行走层与参考绝对高差","读入齐全"])
	dst.store_csv_line(title)
	var total=0
	var review=0
	var rows: Array=[]
	while not src.eof_reached():
		var row=src.get_csv_line()
		if row.size()==7:rows.append(row)
	rows.sort_custom(func(a,b): return a[0]=="雾泉乡" and b[0]!="雾泉乡")
	for row in rows:
		var x=float(row[1])
		var z=float(row[2])
		var ref=float(row[5])
		var eye=Vector3(x,ref+2.,z)
		game.cam.position=eye
		game.update_lod(true)
		var places=game.get_node("places")
		for i in 420:
			await process_frame
			places.focus(eye)
			if i>=6 and places.active.size()==places.wanted.size(): break
		var test=eye-Vector3.UP*2.
		game.walk.foot=test
		game.walk.refresh()
		await physics_frame
		await physics_frame
		var surface=game.walk.ground(test)
		var height=game.height_at(x,z)
		var drop=0.
		for i in 16:
			var angle=TAU*i/16.
			drop=maxf(drop,height-game.height_at(x+cos(angle),z+sin(angle)))
		row.append_array(["%.3f"%height,"%.3f"%absf(height-ref),"%.3f"%drop,"%.3f"%surface,"%.3f"%absf(surface-ref),str(int(places.active.size()==places.wanted.size()))])
		dst.store_csv_line(row)
		total+=1
		if absf(surface-ref)>1.:review+=1
		if total%10==0:
			dst.flush()
			print(total)
	print("Checked ", total," review ",review)
	game.queue_free()
	await process_frame
	quit(int(total!=96))

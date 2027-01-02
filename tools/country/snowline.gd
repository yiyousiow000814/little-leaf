extends SceneTree
# Surveyed views of the southern snow line. Uses world camera & lighting.
func _initialize():
	run.call_deferred()

func run():
	var game=load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var out=OS.get_environment("CAFE_OUT")
	var views = [
		["crossing", Vector3(11231,235,3935), Vector3(11352,148,3924),58.],
		["rise", Vector3(11370,234,4087), Vector3(11352,171,3824),60.],
		["ridge", Vector3(11469,315,3652), Vector3(11332,160,3918),54.],
		["full", Vector3(11355,845,4142), Vector3(11350,154,3795),49.],
		["woods", Vector3(11239,200,3861), Vector3(11243,184,3798),60.],
	]
	for shot in views:
		game.cam.look_at_from_position(shot[1],shot[2])
		game.cam.near=.18
		game.cam.fov=shot[3]
		game.update_lod(true)
		for k in 310:
			await RenderingServer.frame_post_draw
			var layer=game.get_node("places")
			if k>34 and k%10==0 and layer.active.size()==layer.wanted.size():break
		if shot[0]=="crossing":
			var csv=FileAccess.open(out.path_join("transect.csv"),FileAccess.WRITE)
			csv.store_line("x,z,height_m,base_snow_fraction")
			var start=-1
			var end=-1
			for z in range(3500,4251):
				var h=game.height_at(11352.,z)
				var weight=smoothstep(103.,242.,h+clampf((3820.-z)*.052,-20.,25.))
				csv.store_line("11352,%d,%.3f,%.5f"%[z,h,weight])
				if weight>=.95:start=z
				if weight<=.05 and end<0:end=z
			csv.close()
			print("95 to 5 percent ",start,"..",end," = ",end-start,"m")
			if start<0 or end-start<200:
				push_error("Snow transition too narrow")
				quit(1)
				return
		print("View ",shot[0]," altitude ",game.height_at(shot[1].x,shot[1].z)," target ",game.height_at(shot[2].x,shot[2].z))
		root.get_texture().get_image().save_jpg(out.path_join(shot[0]+".jpg"),.963)
	game.queue_free()
	await process_frame
	quit()

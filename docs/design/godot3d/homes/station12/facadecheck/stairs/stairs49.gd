extends SceneTree
## Inspect both skins under subpixel translation in the normal connected world.
var output=OS.get_environment("CAFE_OUT")

func _initialize():call_deferred("run")

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	var points={}
	var args=OS.get_cmdline_user_args()
	for file in ["doorway/entrances.csv","outland/entries.csv"]:
		var f=FileAccess.open(ProjectSettings.globalize_path("res://../docs/design/godot3d/homes/")+file,FileAccess.READ)
		f.get_csv_line()
		while not f.eof_reached():
			var r=f.get_csv_line()
			if r.size()<10 or points.has(r[1]) or not r[1] in args:continue
			var j=3 if file.begins_with("outland") else 5
			points[r[1]]=[Vector3(float(r[j]),float(r[j+1]),float(r[j+2])),Vector3(float(r[j+3]),0,float(r[j+4])).normalized()]
	cam.fov=72.
	cam.near=.047
	for key in points:
		var row=points[key]
		var base=row[0]
		var right=row[1]
		var into=Vector3(right.z,0.,-right.x)
		for side in ["steps","turn","door","upper"]:
			var eye=base+Vector3.UP*1.53
			var view=into
			var org:=Vector3(8960.68,61.2,7117.23)
			match side:
				"steps":
					eye=org+right*1.02+into*5.34+Vector3.UP*1.53
					view=into+right*.135-Vector3.UP*.24
				"turn":
					eye=org+right*1.18+into*8.62+Vector3.UP*2.94
					view=-into+right*.41-Vector3.UP*.25
				"door":
					eye=org-right*.83+into*4.02+Vector3.UP*1.53
					view=into-right*.14-Vector3.UP*.18
				"upper":
					eye=org+right*1.82+into*5.51+Vector3.UP*4.73
					view=into-right*.23-Vector3.UP*.86
			cam.look_at_from_position(eye,eye+view)
			world.update_lod(true)
			for j in (88 if side=="steps" else 44):await process_frame
			var places=world.get_node("places")
			var waited:=0
			while places.waiting_at(base) and waited<600:
				waited+=1
				await process_frame
			if places.waiting_at(base):
				push_error("No facade for "+key+" "+side)
				world.free()
				quit(1)
				return
			if waited:
				print(key," ",side," waited for shell ",waited)
				for j in 44:await process_frame
			for i in 6:
				cam.global_position=eye if "--stationary" in args else eye+right*.00075*(i-3)
				await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png(output.path_join("%s-%s-%d.png"%[key,side,i]))
		print("Inspected ",key)
	world.free()
	quit()

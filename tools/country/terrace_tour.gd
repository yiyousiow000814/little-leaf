extends SceneTree
## Moving shots in world.tscn. Use --fixed-fps 30 -- --hour=14
var world
var frame:=0
var folder=OS.get_environment("CAFE_OUT")

func _initialize():call_deferred("run")

func take(label,eye,focus,translation,lens):
	var cam=world.cam
	cam.near=.047
	cam.fov=lens
	cam.look_at_from_position(eye,focus)
	world.update_lod(true)
	for j in 210:await process_frame
	for i in 120:
		var t=(i+.5)/120.
		var delta=translation*t*t*(3.-2.*t)
		cam.look_at_from_position(eye+delta,focus+delta*.45)
		world.atmosphere(4.+i/30.)
		world.update_lod()
		await process_frame
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_jpg(folder+"/f%05d.jpg"%frame,.97)==OK)
		frame+=1
	print("Captured ",label," to ",frame)

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json")):
		if int(row[0]) not in [11219,11495]:continue
		var c=Vector3(row[1],row[2]-1.87,row[3])
		var u=Vector3(row[4],0,row[5])
		var side=u.cross(Vector3.UP)
		await take(int(row[0]),c+u*20.+Vector3.UP*5.5+side*6.,c,side*2.-u*1.7,55.)
	var details=OS.get_cmdline_user_args().has("--round")
	for item in [["mill",Vector3(7310.091,65.07,8456.841),Vector3(-.29398,.13,-.95590)],
				 ["star",Vector3(24928.,17.,10212.),Vector3(1.,.22,-.65)]]:
		if details and item[0]=="star":
			var threshold=Vector3(27098.009766,12.36,8685.744141)
			await take("portal",threshold+Vector3(9.,.9,1.1),threshold+Vector3(-3.,.88,.65),Vector3(-2.,.48,-5.2),53.)
			continue
		await take(item[0],item[1],item[1]+item[2]*5.,Vector3(.46,0,.23),72.)
	var file=FileAccess.open(ProjectSettings.globalize_path("res://../docs/design/godot3d/homes/outland/entries.csv"),FileAccess.READ)
	while not file.eof_reached():
		var r=file.get_csv_line()
		if r.size()<10 or r[1]!="13114":continue
		var right=Vector3(float(r[6]),0,float(r[7])).normalized()
		var into=Vector3(right.z,0,-right.x)
		var eye=Vector3(float(r[3]),float(r[4])+1.53,float(r[5]))+into*1.72
		await take(r[1],eye-right*.29,eye+(right*.84-into)*2.,right*.61,72.)
		break
	if details:
		await take("mill-wide",Vector3(7318.,67.,8466.),Vector3(7304.,70.2,8449.),Vector3(-4.,0.,1.5),62.)
		var right=Vector3(.81817,0.,-.57498).normalized()
		var into=Vector3(right.z,0.,-right.x)
		var inside=Vector3(7307.16,65.1,8453.4)+into*1.3
		await take("mill-stairs",inside-right*.32,inside+into*4.5+right*1.05+Vector3.UP*.4,right*.8,75.)
		var axis=Vector3(-.205703,0.,-.978614).normalized()
		var inward=Vector3(axis.z,0.,-axis.x)
		var store=Vector3(27098.009766,12.36,8685.744141)
		await take("grain",store+inward*.73-axis*.38,store+inward*3.3-Vector3.UP*.62,axis*.76,76.)
	world.queue_free()
	await process_frame
	quit(int(frame!=(960 if details else 600)))

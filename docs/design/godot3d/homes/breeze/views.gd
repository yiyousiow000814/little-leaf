extends SceneTree
var world
var street
var output=OS.get_environment("CAFE_OUT")
var cam
var points={
	"tree":[Vector3(8933.3,64.29,7100.7),Vector3(8937.86,64.82,7095.95)],
	"street":[Vector3(8918.62,63.83,7098.1),Vector3(8920.6,63.74,7092.21)],
	"awning":[Vector3(8923.1,63.4,7094.5),Vector3(8921.28,63.55,7092.6)],
	"curtain":[Vector3(8914.51,65.26,7094.92),Vector3(8914.2,65.26,7092.44)]}
func _initialize():run.call_deferred()
func frame(t):
	world.sky.advance_wind(t)
	world.atmosphere(t)
	world.update_lod()
	await RenderingServer.frame_post_draw

func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	cam=world.cam
	cam.near=.047
	cam.fov=52.
	world.sky.rate=0.
	world.sky.hour=15.
	world.sky.wind_manual=true
	cam.position=points.street[0]
	cam.look_at(points.street[1])
	world.update_lod(true)
	for i in 150:await frame(0.)
	street=world.get_node("station").street
	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	var mode=OS.get_environment("TEST")
	if mode=="short":
		for id in points:
			cam.position=points[id][0]
			cam.look_at(points[id][1])
			world.sky.wind=Vector2(1.70,1.06)
			if id=="curtain":assert(street.window_open("17655",0,true))
			for i in 60:await frame(i/30.)
			save(id)
			if id=="curtain":
				assert(street.curtain("17655",0,false))
				await create_timer(1.1).timeout
				await frame(3.2)
				save("closed")
	if mode=="film":
		for k in ["calm","light","strong"]:
			world.sky.wind=Vector2(.85,.53)*{"calm":0.,"light":1.,"strong":2.}[k]
			for i in 24:await frame(0.)
			for i in 480:
				await frame(i/24.)
				save("%s%04d"%[k,i])
			print("Captured ",k)
	if mode=="bench":
		var f=FileAccess.open(output+"/walk.csv",FileAccess.WRITE)
		f.store_line("pass,wind,i,us,focus")
		for j in 4:
			for k in [["calm","light","strong"],["strong","light","calm"]][j%2]:
				world.sky.wind=Vector2(.85,.53)*{"calm":0.,"light":1.,"strong":2.}[k]
				for i in 30:await frame(0.)
				var t=Time.get_ticks_usec()
				var rows=[]
				for i in 240:
					await frame(i/12.)
					var now=Time.get_ticks_usec()
					rows.append("%s,%s,%s,%s,%s"%[j,k,i,now-t,int(DisplayServer.window_is_focused())])
					t=now
				for row in rows:f.store_line(row)
				f.flush()
			print("Measured ",j)
		f.close()
	world.queue_free()
	for i in 6:await process_frame
	quit()

func save(id):
	var err=root.get_texture().get_image().save_jpg(output+"/"+id+".jpg",.965)
	assert(err==OK)

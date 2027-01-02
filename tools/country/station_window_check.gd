extends SceneTree
## Forward+ connected-world night check. Origin is the approved 17452 sill.
const ORIGIN=Vector3(8981.902,62.2,7115.024)
const SIDE=Vector3(-.99511,0,.0988)
const INTO=Vector3(.0988,0,.99511)
const POSES={
	"straight":[0.,-6.9,ORIGIN+Vector3.UP*1.70],
	"glass":[-1.5,-1.56,ORIGIN-SIDE*1.39+Vector3.UP*1.21],
	"glassB":[2.44,-1.74,ORIGIN+SIDE*1.72+Vector3.UP*1.3],
	"rack":[.2,1.51,Vector3(8983.13,62.98,7116.21)],
	"handle":[-.28,2.4,ORIGIN-SIDE*.78+Vector3.UP*.87+INTO*.44],
	"hinge":[-.02,.46,ORIGIN-SIDE*.8+Vector3.UP*.72+INTO*.77],
	"far":[2.77,4.,Vector3(8978.21,62.82,7119.50)],
	"desk":[3.48,2.,Vector3(8978.49,63.15,7116.08)],
	"table":[1.52,3.84,Vector3(8980.78,63.03,7117.81)]
}
func _initialize():call_deferred("run")

func run():
	var folder=OS.get_environment("CAFE_OUT")
	if folder.is_empty() or DirAccess.make_dir_recursive_absolute(folder)!=OK:
		quit(1)
		return
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.cam.fov=72.
	world.cam.near=.047
	var places=world.get_node("places")
	for key in POSES:
		var p=POSES[key]
		var eye=ORIGIN+SIDE*p[0]+INTO*p[1]
		if p[1]<0:eye.y=world.height_at(eye.x,eye.z)
		eye.y+=1.70
		world.cam.look_at_from_position(eye,p[2])
		world.update_lod(true)
		for i in 700:
			world.update_lod()
			world.atmosphere(2.)
			await process_frame
			if i%15==14:
				places.focus(eye)
				if i>=59 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		if p[1]<0:
			world.walk.foot=eye-Vector3.UP*1.70
			world.walk.refresh()
			await physics_frame
			await physics_frame
			eye.y=world.walk.ground(world.walk.foot)+1.70
			world.cam.look_at_from_position(eye,p[2])
		print(key," ",eye," ",places.active.size(),"/",places.wanted.size()," interior ",root.find_child("Interior_17452",true,false)!=null)
		for hour in [14.,20.]:
			world.sky.hour=hour
			world.sky.advance(0.)
			world.cam.global_position=eye
			for i in 22:await RenderingServer.frame_post_draw
			var img=root.get_texture().get_image()
			if img.save_jpg(folder.path_join(key+str(int(hour))+".jpg"),.96)!=OK:
				quit(1)
				return
			if hour==14.:continue
			for run_id in ["still","move"]:
				for j in 6:
					world.cam.global_position=eye if run_id=="still" else eye+SIDE*.00075*(j-3)
					await process_frame
					await RenderingServer.frame_post_draw
					img=root.get_texture().get_image()
					img.save_png(folder.path_join(key+"-"+run_id+"-"+str(j)+".png"))
	world.free()
	quit()

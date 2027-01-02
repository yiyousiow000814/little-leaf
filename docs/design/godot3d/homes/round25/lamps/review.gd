extends SceneTree
# Same fixed views for both light levels; no postprocessing.
const CAMERAS:={
	"west":[Vector3(8838.6,61.37,7114.6),Vector3(8845.8,62.63,7109.9)],
	"east":[Vector3(8862.,61.43,7121.7),Vector3(8854.5,62.89,7126.3)],
	"cross":[Vector3(8849.1,61.31,7116.5),Vector3(8847.5,62.4,7109.8)],
	"back":[Vector3(8851.,61.35,7119.1),Vector3(8853.1,62.4,7126.4)],
	"walk":[Vector3(8884.8,61.68,7106.4),Vector3(8889.8,63.,7103.4)]
}
func _initialize():
	call_deferred("run")

func run():
	var out:=OS.get_environment("CAFE_OUT")
	var world=load("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.fov=67.
	world.cam.near=.047
	world.cam.far=5500
	var places=world.get_node("places")
	var initial:=true
	for key in CAMERAS:
		var view:Array=CAMERAS[key]
		world.cam.look_at_from_position(view[0],view[1])
		world.update_lod(true)
		for i in 1100:
			world.atmosphere(4.)
			world.update_lod()
			if i%15==14:places.focus(view[0])
			await process_frame
			if i>=(45 if initial else 15) and places.active.size()>=places.wanted.size():break
		initial=false
		for hour in [14.,18.8]:
			world.sky.hour=hour
			world.sky.advance(0.)
			for i in 6:await RenderingServer.frame_post_draw
			var suffix:="-1400" if hour==14. else "-1848"
			var file:=out.path_join(key+suffix+".jpg")
			assert(root.get_texture().get_image().save_jpg(file,.97)==OK)
			print(key,suffix," ",world.cam.fov," ",places.active.size(),"/",places.wanted.size())
			if key=="west":
				for entry in world.sky.lights:
					var pos:Vector3=entry[0].global_position
					if pos.x>8825. and pos.x<8990. and pos.z<7115. and pos.z>7080.:
						print(hour," ",pos," ",entry[0].light_energy," ",entry[0].visible)
	world.queue_free()
	for j in 4:await process_frame
	quit()

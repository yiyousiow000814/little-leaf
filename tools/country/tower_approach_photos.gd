extends SceneTree
var out := OS.get_environment("TOWER_QA")
var world
const VIEWS := {
	"fishnet":[
		["Port",Vector3(48,32,30),Vector3(0,4,-24)],
		["Front",Vector3(12,7,16),Vector3(1,6,-1.25)],
		["Quay",Vector3(7,4,-17),Vector3(1,5,-2.)],
		["Stair",Vector3(3.14,3.11,-7.),Vector3(3.14,4.5,-2.)],
		["Threshold",Vector3(.1,10.11,1.22),Vector3(0,9.6,-2.)],
		["Room",Vector3(.1,10.11,-.7),Vector3(0,9.4,-2.5)],
		["Shore",Vector3(154.,14.,-166.),Vector3(154.,2.,-191.)],
	],
	"resin":[
		["Front",Vector3(14,14,17),Vector3(0,14,-2)],
		["Left",Vector3(-13,12,14),Vector3(-2,13,-1)],
		["Stair",Vector3(1.54,8.73,2.42),Vector3(-5.,10.2,2.42)],
		["Threshold",Vector3(0,20.81,1.2),Vector3(0,20.4,-2.)],
		["Room",Vector3(0,20.81,-.78),Vector3(0,19.97,-5.)],
	]
}

func _initialize():
	call_deferred("go")

func go():
	world=preload("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.cam.fov=66.
	world.cam.near=.047
	world.sky.rate=0.
	world.sky.hour=11.
	for slug in VIEWS:
		var tower=preload("res://terrain/places/lookout.gd").TOWERS[slug]
		var pose=Transform3D(Basis(Vector3.UP,-tower[3]),tower[2])
		for entry in VIEWS[slug]:
			world.cam.position=pose*entry[1]
			world.cam.look_at(pose*entry[2])
			world.update_lod(true)
			world.atmosphere(60.)
			for i in 180 if entry[0]=="Front" or entry[0]=="Port" else 45:
				await process_frame
				if i%15==14:world.get_node("places").focus(world.cam.position)
			for i in 5:await RenderingServer.frame_post_draw
			var rooms=world.get_node("rooms")
			var inside=rooms.active.has(slug) and rooms.active[slug].occupants.has(tower[0])
			print("Photo ",slug," ",entry[0]," cabin_loaded=",inside)
			var image=root.get_texture().get_image()
			image.save_jpg(out.path_join(slug+entry[0]+".jpg"),.94)
	world.queue_free()
	for i in 5:await process_frame
	quit()

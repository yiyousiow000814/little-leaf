extends SceneTree
## --path game --fixed-fps 30 --script ../tools/town/forest_reel.gd -- --survey
const CUTS = [
	["Roots",5,14.,-5.,6.,-2.],
	["Bough",5,1.6,3.,2.,48.],
	["Path17",6,6.,0.,0.,.35],
	["Walk",4,2.4,0.,0.,.16],
	["Rim",4,.6,1.,.18,.4],
	["PoolDusk",5,7.,-4.,1.8,1.],
	["HoverNight",4,3.,2.,-3.,-2.],
	["VastNight",5,10.,-7.,2.,-69.],
	["HeartNight",7,9.,5.,-2.,1.],
]

func _initialize():
	call_deferred("record")

func record():
	var out=OS.get_environment("CAFE_OUT").path_join("Reel")
	DirAccess.make_dir_recursive_absolute(out)
	var town=load("res://town/sylvan.tscn").instantiate()
	root.add_child(town)
	town.preview=true
	var n=0
	for shot in CUTS:
		var id=shot[0]
		town.frame(id)
		var pos=town.cam.global_position
		var target=town.info.shots[id][1]
		var aim=Vector3(target[0],target[1],target[2])
		var front=pos.direction_to(aim)
		var slide=town.cam.global_basis.x*shot[3]
		var delta=front*shot[2]+slide+Vector3.UP*shot[4]
		var pan=delta*.7+Vector3.UP*shot[5]
		var frames=30*shot[1]
		for i in range(-10,frames):
			var f=maxf(i,0.)/(frames-1.)
			var t=lerpf(f,smoothstep(0.,1.,f),.48)
			town.cam.look_at_from_position(pos+delta*t,aim+pan*t,Vector3.UP)
			town.nearby()
			await RenderingServer.frame_post_draw
			if i<0:continue
			var error=root.get_texture().get_image().save_jpg(out.path_join("%04d.jpg"%n),.95)
			if error!=OK:
				quit(1)
				return
			n+=1
		print(id," ",n)
	quit()

extends "res://shell/island.gd"
func capture(_scout):
	var shots=[
		["island",[5633.,249.,16162.],[5823.,2.,15962.],59.],
		["street",2023,10.2,1.68,2.4,61.],
		["spire",2023,16.,8.2,5.,62.],
		["inside",2023,-1.15,1.7,.45,90.],
		["water",13485,12.,2.9,-3.,56.],
		["home",12101,9.,1.75,1.8,61.],
		["spiral",12122,9.,2.2,-2.,61.],
		["bed",12101,-.91,1.67,.01,86.],
		["food",12108,9.,1.74,-2.,61.],
		["store",12108,-.74,1.68,.0,82.],
		["dining",2324,-.68,1.65,.04,89.],
		["grill",2324,10.,2.25,2.6,53.],
		["craft",2488,-.94,1.62,.04,86.],
		["button",2488,5.,2.12,-2.,76.],
		["chancel",2023,-9.,1.52,1.,76.],
		["hall",13485,-.68,1.6,.1,90.],
		["bench",17158,-.4,1.51,-.28,96.],
		["lane",12118,4.,1.65,-2.,79.],
		["hill",[5781.,45.,15964.],[5827.,4.,15893.],46.]]
	for time in [12.8,20.5]:
		pearl.hour=time
		for shot in shots:
			var target
			if shot[1] is Array:
				cam.position=vec(shot[1])
				target=vec(shot[2])
			else:
				var pose=pearl.poses[shot[1]]
				cam.position=pose[0]+Vector3.UP*shot[3]+pose[1]*shot[4]+pose[2]*shot[2]
				target=pose[3]+Vector3.UP*(6.2 if shot[0]=="spire" else 1.9 if shot[2]>0. else 1.45)
				if shot[0]=="chancel":target=pose[0]+Vector3.UP*3.8
			cam.look_at(target)
			cam.set_perspective(shot[-1],.053,6000.)
			update_lod(true)
			pearl.advance(self,1.)
			weather(3.)
			for frame in 4:await RenderingServer.frame_post_draw
			var path=OS.get_environment("CAFE_OUT")+"/"+shot[0]+("_pm" if time>18 else "")+".jpg"
			if get_viewport().get_texture().get_image().save_jpg(path,.948)!=OK:
				get_tree().quit(1)
				return
			print("Shot ",path)
	get_tree().quit()

func vec(p):
	return Vector3(p[0],p[1],p[2])

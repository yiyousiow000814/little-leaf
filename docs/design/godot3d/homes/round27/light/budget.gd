extends SceneTree
func _initialize():call_deferred("run")
func run():
	var lamp=preload("res://terrain/places/world_lamps.gd").new()
	root.add_child(lamp)
	var data={"new":[],"old":[],"wall":{}}
	for i in 35:
		data.new.append([i*3.,1.,1.,0,0.,1.,"test",i*3.+.43,4.,1.,float(i)])
		if i%3==0:data.wall[str(i)]=[i*3.,4.,1.,0.]
	lamp.setup(data)
	for q in ["high","medium","low","best"]:
		root.get_node("Quality").use_preset(q,false)
		var peak:=0
		var spots:=0
		for j in range(-20,400):
			lamp.update(Vector3(.45*j,2.,1.),18.8)
			var n:=0
			for node in lamp.get_children():
				if node is Light3D and node.visible:
					n+=1
					if node is SpotLight3D:
						var approach:Vector3=-node.basis.z
						assert(approach.x>.59)
						assert(approach.y<=-.79)
						spots+=1
			assert(n<=lamp.budget)
			assert(n<=lamp.nearby.size())
			peak=maxi(n,peak)
		print("budget=",q," peak=",peak," spots=",spots)
	lamp.queue_free()
	await process_frame
	quit()
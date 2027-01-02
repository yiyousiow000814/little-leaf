extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var scene=load("res://shell/island.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.set_physics_process(false)
	var v=scene.village
	var trees=0
	for node in scene.get_children():
		if node.is_in_group("shell_palm_stands"):
			trees+=node.multimesh.instance_count
	print("Palm pairs ",trees," hanging groups ",v.strings.size()," lights ",v.lamps.size()," roaming hens ",v.hens.size())
	if trees!=1370 or v.lamps.size()!=9 or v.hens.size()!=2 or v.strings.size()<10 or v.glass==null:
		quit(1)
		return
	scene.walking=true
	scene.cam.position=Vector3(5700,5,15916)
	scene.atelier_view(false,0)
	v.advance(scene,0.)
	if v.lamps[0].light_energy!=0 or not v.rattles.is_empty():
		quit(2)
		return
	scene.cam.position=Vector3(5909,8,15916)
	scene.atelier_view(false,1)
	var first=v.hens[0][0].transform
	v.advance(scene,1.)
	print("Night lamp energy ",v.lamps[0].light_energy," samples ",v.rattles.size()," first tap delay ",v.next_tap-1.)
	if v.lamps[0].light_energy<=0 or v.rattles.size()!=6 or v.next_tap<=1. or first==v.hens[0][0].transform:
		quit(3)
		return
	print("Village probe passed")
	quit()

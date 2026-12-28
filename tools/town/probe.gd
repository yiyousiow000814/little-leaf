extends SceneTree

func _initialize():
	test.call_deferred()

func test():
	var oasis=OS.get_cmdline_user_args().has("--oasis")
	var coast=OS.get_cmdline_user_args().has("--coast")
	var site=load("res://town/coast.tscn" if coast else "res://town/oasis.tscn" if oasis else "res://town/leaf.tscn").instantiate()
	root.add_child(site)
	site.preview=true
	await process_frame
	if site.homes.size()!=(1148 if coast else 531 if oasis else 2174) or site.lamps.size()!=(123 if coast else 65 if oasis else 626) or (not coast and not oasis and not site.waterwheel):
		push_error("Missing building or transport data")
		quit(1)
		return
	if coast:
		assert(site.weak_lamps.size()==2 and site.mats.has("LampOut"))
		assert(site.tin_flaps.size()==1)
		var flap=site.tin_flaps[0][0]
		var before=flap.global_transform
		site.clock_time=1.
		site._process(.05)
		assert(flap.get_parent()==site.homes["16129"])
		assert(flap.global_position==before.origin and not flap.global_basis.is_equal_approx(before.basis))
		site.frame("Weak")
		var a=site.weak_lamps[0]
		var b=site.weak_lamps[1]
		if a.mat=="LampWeakB":
			a=site.weak_lamps[1]
			b=site.weak_lamps[0]
		var normal=a.light.light_energy
		assert(normal>1. and b.light.light_energy>1.)
		site.frame("WeakLow")
		assert(a.light.light_energy<normal*.08 and b.light.light_energy>1.)
		assert(site.mats.LampWeakA.get_shader_parameter("glow")<.07)
		site.frame("Mended")
		assert(not a.light.visible and not b.light.visible)
		print("Lamp states verified")
	if not oasis and not coast:
		var rotation=site.waterwheel.basis
		site._process(.1)
		assert(not rotation.is_equal_approx(site.waterwheel.basis))
	var total=0
	for id in site.homes:
		var node=site.homes[id]
		var start=node.transform
		var child=node.get_child(0)
		var pos=child.global_position
		site.place(int(id),start.origin+Vector3(3,0,2),site.info.anchors[id][5])
		assert(child.global_position.distance_to(pos+Vector3(3,0,2))<.004)
		node.transform=start
		total+=1
	print("Moving building roots ",total,", lights ",site.lamps.size())
	quit()

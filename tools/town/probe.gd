extends SceneTree

func _initialize():
	test.call_deferred()

func test():
	var site=load("res://town/leaf.tscn").instantiate()
	root.add_child(site)
	site.preview=true
	await process_frame
	if site.homes.size()!=2174 or site.lamps.size()!=626 or not site.waterwheel:
		push_error("Missing building or transport data")
		quit(1)
		return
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
	print("Moving building roots ",total,", wheel turning, lights ",site.lamps.size())
	quit()

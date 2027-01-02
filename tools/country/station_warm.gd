extends SceneTree
## Compare lazy access, district prefetch and a cold arrival while decoding.
const Station=preload("res://terrain/rooms/decor/station.gd")

func _initialize():
	call_deferred("run")

func run():
	var test=Station.new()
	var baseline=Station.new()
	var plans=[]
	for id in Station.GOODS:plans.append([id,120.,10.,-50.])
	test.warm(plans,Vector3.ZERO)
	assert(test.pending<0)
	await process_frame
	await process_frame
	var p=Vector3(121.,10.,-53.)
	test.warm(plans,p)
	assert(test.pending>=0)
	var first=test._piece(test.loading)
	test.finish_job()
	assert(test.additions[test.loading]==first)
	for i in 1000:
		await process_frame
		test.warm(plans,p)
		if test.pending<0:break
		OS.delay_msec(1)
	assert(test.pending<0)
	for kind in test.additions:
		var loaded=test.additions[kind].surface_get_arrays(0)
		var expected=baseline._piece(kind).surface_get_arrays(0)
		for attr in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_INDEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
			assert(loaded[attr]==expected[attr],kind)
	assert(test.additions.size()>=30)
	print("Station product meshes matched ",test.additions.size())
	quit()

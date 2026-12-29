extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var layer = preload("res://terrain/forest97/main.gd").new()
	root.add_child(layer)
	await process_frame
	var n := 0
	var roots := 0
	var peak := 0
	var times := []
	for i in layer.species.size():
		for j in 3:
			for k in 3:
				var model = layer._mesh(i,j,k)
				assert(model.get_surface_count()>0)
	for key in layer.pages:
		var nodes: Array = layer._load_page(key)
		for group in layer.pages[key][4]:
			assert(group[2]>=0 and group[2]<=group[1])
			roots += int(group[2])
		for node in nodes:
			n += node.multimesh.instance_count
			var b = node.multimesh.buffer
			for l in range(0,b.size(),16):
				assert(b[l+5]>0 and b[l+12]>0)
				var crown := Vector2(b[l],b[l+2]).length()
				assert(Vector2(b[l+3],b[l+11]).distance_to(Vector2(8300,2500))>750.+crown)
				assert(int(b[l+3]/layer.span)==int(key)%int(layer.stride))
				assert(int(b[l+11]/layer.span)==int(key)/int(layer.stride))
			node.free()
	print("pages ",layer.pages.size()," stems ", n," eligible roots ", roots)
	assert(n==532816)
	for j in 9:
		for i in 14:
			var start := Time.get_ticks_usec()
			layer.focus(Vector3(i*2004+1002,50,j*2004+1002))
			times.append((Time.get_ticks_usec()-start)/1000.)
			peak=maxi(peak,layer.get_child_count())
			await process_frame
	times.sort()
	print("focus median ",times[times.size()/2]," ms max ",times.back()," ms peak ",peak)
	layer.queue_free()
	await process_frame
	print("FOREST97_OK")
	quit()

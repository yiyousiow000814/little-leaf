extends SceneTree
## Run the connected world, with its normal distance-based streaming.
const SHOTS = [
	["13677",6.,5.,13.], ["2511",19.,12.,39.], ["13313",45.,43.,49.],
	["1932",11.,6.,17.], ["20057",4.,3.45,11.], ["20058",-10.,7.,23.],
	["13330",12.,8.,28.], ["2148",8.,5.,12.], ["13292",15.,7.,17.],
	["1963",16.,11.,16.], ["13109",4.,3.,12.], ["13114",8.,6.,16.],
	["13677",0.,1.6,-1.],["1932",0.,1.62,-1.],["20057",0.,1.61,-1.],
	["2511",0.,1.6,-1.],["13330",0.,1.64,-1.]]
func _initialize():call_deferred("capture")

func capture():
	var out=OS.get_environment("CAFE_OUT")
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var layer=world.get_node("outland")
	for item in SHOTS:
		var key: String=item[0]
		if OS.get_cmdline_user_args().has("--pick") and not OS.get_cmdline_user_args().has(key):continue
		var a=layer.anchors[key]
		var base=Vector3(a[0],a[1],a[2])
		var axis=Basis(Vector3.UP,-float(a[5]))
		var inside:bool=item[3]<0
		var focus=base+Vector3.UP*(10. if key=="2511" else 4. if key in ["13292","1963"] else 1.25)-axis.z*(5. if key=="1963" else 2.)
		var eye=base+axis*Vector3(item[1],item[2],item[3])
		if inside:
			var d=layer.plans[key][-1 if key=="20057" else 0]
			eye=Vector3(d[0],d[1]+item[2],d[2])-axis.z*.62
			focus=eye-axis.z*4.-Vector3.UP*.73
			if key=="13330":
				eye=base+axis*Vector3(-1.8,1.62,-1.3)
				focus=eye+axis*Vector3(-2.,-.85,-4.)
		world.cam.look_at_from_position(eye,focus)
		world.cam.fov=76 if inside else 56
		world.cam.near=.034
		world.update_lod(true)
		for i in 135:
			await process_frame
			if i>48 and layer.active.has(key) and layer.tasks.is_empty() and world.get_node("places").uploading.is_empty():break
		assert(layer.active.has(key),key)
		if inside:assert(layer.rooms.rooms.occupants.has(key),key)
		await RenderingServer.frame_post_draw
		var shot=key+("-in" if inside else "-out")
		assert(root.get_texture().get_image().save_jpg(out.path_join(shot+".jpg"),.957)==OK)
		print(shot)
	world.free()
	quit()

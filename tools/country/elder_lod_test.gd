extends SceneTree
## Run headless from repo root with --path game --script ../tools/country/elder_lod_test.gd.
const EDGE := Vector3(4167.7344,720.89233,3818.4307)
class Places:
	extends Node3D
	const WATER:=[]
	var first:=0
	var materials:=[StandardMaterial3D.new(),StandardMaterial3D.new(),StandardMaterial3D.new()]
	var sylvan:
		get:return self
	func prepare(_places):pass

func _initialize():
	call_deferred("run")

func check(lod):
	var worst:=0
	var pumps:=0
	while not lod.pending.is_empty():
		var start:=Time.get_ticks_usec()
		lod.pump()
		pumps+=1
		worst=maxi(worst,Time.get_ticks_usec()-start)
		assert(lod.fallback[0].visible or lod.ready_count==lod.pages.size())
	var table:=[0,0,0]
	var tris:=0
	if lod.tier!=3:
		assert(not lod.fallback[0].visible)
		for page in lod.pages:
			assert(page.active==page.target and page.far_mesh.visible)
			assert(page.far_mesh.cast_shadow==(lod.ONLY if page.active<2 else lod.ON))
			if page.active<2:
				assert(page.detail.visible and page.detail.cast_shadow==lod.OFF)
			table[page.active]+=1
			tris+=page.blocks[page.active].w
		assert(tris==lod.visible_triangles)
	else:
		assert(lod.fallback[0].visible)
		tris=lod.horizon_triangles
	print("tier ",lod.tier," groups ",table," tris ",tris," loads ",pumps," longest upload ",worst)

func run():
	var parent:=Node3D.new()
	root.add_child(parent)
	var tree:=preload("res://terrain/elder/main.gd").new()
	var places:=Places.new()
	places.name="places"
	parent.add_child(places)
	parent.add_child(tree)
	tree.set_process(false)
	var quality:=root.get_node("Quality")
	for name in ["low","medium","high","best"]:
		quality.use_preset(name,false)
		var preset:=[quality.reach("scenery",1.),quality.reach("horizon",1.)]
		assert(tree.scenery_scale==preset[0] and tree.horizon_scale==preset[1])
		var ranges:=[120.*preset[0],400.*preset[0],1500.*preset[1]]
		for i in [2,1,0]:
			for step in [1.,-1.]:
				var eye:Vector3=EDGE+Vector3.RIGHT*(ranges[i]+step)
				var t:=Time.get_ticks_usec()
				tree.focus(eye)
				print(preset," ",eye," selection usec ",Time.get_ticks_usec()-t)
				assert(tree.lod.tier==i+int(step>0.))
				check(tree.lod)
				await process_frame
		var foot:=Vector3(2950,94,3937)
		tree.focus(foot)
		tree.walk(foot)
		assert(tree.lod.tier==0 and tree.barriers.size()>0)
		check(tree.lod)
		print("barriers ",tree.barriers.size())
		await process_frame
	tree.focus(Vector3(21500,260,5000))
	assert(tree.models.is_empty() and tree.barriers.is_empty() and tree.spring==null)
	parent.queue_free()
	await process_frame
	print("PASS")
	quit()

extends SceneTree
## Isolated controls for the quay branch. Real town runs are in confirmation.csv.
const Walker = preload("res://terrain/footpath.gd")

class Scene extends Node3D:
	var cam := Camera3D.new()

class Places extends Node3D:
	var stoops := {"active": {}}

func _initialize():
	run.call_deferred()

func box(parent:Node3D, p:Vector3, layer:int):
	var body := StaticBody3D.new()
	body.position = p
	body.collision_layer = layer
	var node := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.,.10,1.)
	node.shape = shape
	body.add_child(node)
	parent.add_child(body)

func run():
	var scene := Scene.new()
	root.add_child(scene)
	scene.add_child(scene.cam)
	var places := Places.new()
	places.name = "places"
	scene.add_child(places)
	var walker = Walker.new(scene)
	var p := Vector3(11109.5,1.5,10564.)
	var outside := Vector3(11185.,1.5,10442.)
	box(places,p,8)
	box(places,p+Vector3.BACK*2.,8)
	box(places,p+Vector3.BACK*2.+Vector3.UP*.85,16)
	box(scene,p+Vector3.BACK*4.,8)
	box(places,p+Vector3.BACK*6.+Vector3.UP*.28,8)
	box(places,outside,8)
	await physics_frame
	await physics_frame
	var failed := false
	for test in [
		["real deck",p-Vector3.UP*3.,true],
		["already grounded",p+Vector3.UP*.05,false],
		["obstacle",p+Vector3.BACK*2.-Vector3.UP*3.,false],
		["foreign node",p+Vector3.BACK*4.-Vector3.UP*3.,false],
		["wrong level",p+Vector3.BACK*6.-Vector3.UP*3.,false],
		["no solid face",p+Vector3.BACK*8.-Vector3.UP*3.,false],
		["outside stonework",outside-Vector3.UP*3.,false]
	]:
		walker.foot = test[1]
		walker.spawn_retry = 1.
		var hit:bool = walker.raised_spawn()
		var ok:bool = hit == test[2] and (absf(walker.foot.y-1.55)<.001 if hit else walker.foot == test[1])
		failed = failed or not ok
		print(test[0]," ",ok)
	scene.queue_free()
	await process_frame
	quit(1 if failed else 0)

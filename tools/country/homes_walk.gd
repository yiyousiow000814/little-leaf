extends SceneTree
## Walk the real walker from the pavement through the front door of every home that town/homes builds, and out again.
## godot --headless --path game --script ../tools/country/homes_walk.gd
var world
func _initialize():
	run.call_deferred()

func go(walk, target: Vector3) -> float:
	for i in 400:
		var d := Vector3(target.x-walk.foot.x,0.,target.z-walk.foot.z)
		if d.length()<.06:break
		var step := d.normalized()*minf(.05,d.length())
		if walk.advance(step):continue
		# slide along whatever is in the way, as the player does
		if walk.advance(Vector3(step.x,0.,0.)):continue
		if not walk.advance(Vector3(0.,0.,step.z)):break
	return Vector2(target.x-walk.foot.x,target.z-walk.foot.z).length()

func run():
	root.disable_3d = true
	world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual = true
	var places = world.get_node("places")
	var homes: Dictionary = places.homes.homes
	var failed := 0
	for id in homes:
		var h: Dictionary = homes[id]
		var at: Transform3D = places.homes.frame(h)
		var door: float = h["doors"][0][1]
		var inside: Vector3 = at*Vector3(door,0.,-1.3)
		var outside: Vector3 = at*Vector3(door,0.,1.25)
		var eye := outside+Vector3.UP*2.
		world.cam.transform = Transform3D(Basis(),eye)
		for i in 900:
			world.atmosphere(4.)
			world.update_lod(i==0)
			if i%12==5:places.focus(eye)
			for room in world.find_children("*","",true,false) if i==1 else []:pass
			await process_frame
			if i>90 and places.active.size()>=places.wanted.size():break
		var walk = world.walk
		walk.enabled = true
		walk.foot = outside
		# the entry leaves its collision to the opened door
		walk.refresh()
		await physics_frame
		await physics_frame
		walk.foot.y = walk.ground(outside+Vector3.UP*.1)
		for k in 6:
			var y: float = walk.ground(Vector3(outside.x,h["at"][1]-.2*k,outside.z))
			if absf(y-(h["at"][1]-.2*k))<.3:
				walk.foot.y = y
				break
		var start: Vector3 = walk.foot
		var in_: float = go(walk,inside)
		if in_>.1:
			walk.probe.transform = Transform3D(Basis.IDENTITY,walk.foot+(inside-walk.foot).normalized()*.05+Vector3.UP*.966)
			for hit in world.get_world_3d().direct_space_state.intersect_shape(walk.probe,4):print("  blocked by ",hit.collider.get_path())
			print("  floor ahead ",walk.ground(walk.foot+(inside-walk.foot).normalized()*.05)-walk.foot.y," rooms ",world.get_tree().get_nodes_in_group("world_interiors").map(func(r):return r.name))
		var floor_: float = walk.foot.y-h["at"][1]
		var out_: float = go(walk,outside)
		var good := in_<.1 and absf(floor_)<.12 and out_<.1
		if not good:failed += 1
		print(id," start ",snappedf(start.y-h["at"][1],.01)," inside missing ",snappedf(in_,.01)," floor ",snappedf(floor_,.01)," back missing ",snappedf(out_,.01)," ","ok" if good else "FAILED")
	print("homes ",homes.size()," failed ",failed)
	quit(1 if failed else 0)

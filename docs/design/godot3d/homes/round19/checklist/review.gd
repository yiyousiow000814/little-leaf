extends SceneTree
## Full atlas, noon. Exterior positions from star_review; the three corridors
## are in hospital 2350's local design frame (u,v,h), in metres.
var out := OS.get_environment("STAR_19")
func _initialize():
	call_deferred("run")

func hospital(u: float,v: float) -> Vector3:
	return Vector3(25444.8-.0004*u+v,11.4+1.55,11063.99+u+.0004*v)

func run():
	if out.is_empty() or DirAccess.make_dir_recursive_absolute(out)!=OK:
		quit(1)
		return
	seed(765)
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.sky.rate=0.
	world.sky.hour=12.
	world.sky.rain=0.
	world.sky.target_rain=0.
	world.cam.near=.047
	world.cam.fov=66.
	var places=world.get_node("places")
	for shot in [
		["Station",Vector3(25701,15.75,10351),Vector3(25732,20.66,10350)],
		["Hospital",Vector3(25412,15.99,11060),Vector3(25451,20.26,11060)],
		["WestIn",hospital(-3.6,-3.5),hospital(-3.6,44.)],
		["WestBack",hospital(-3.6,44.),hospital(-3.6,-3.5)],
		["EastBack",hospital(3.6,44.),hospital(3.6,-3.5)],
		["EastIn",hospital(3.6,-3.5),hospital(3.6,44.)],
		["Rear",hospital(4.,44.6),hospital(-4.,44.6)],
		["WestSide",hospital(-2.9,17.),hospital(-5.8,22.)],
		["EastSide",hospital(2.9,28.),hospital(6.5,23.)]
	]:
		world.cam.look_at_from_position(shot[1],shot[2])
		world.sky.advance(0.)
		world.update_lod(true)
		for i in 900:
			world.atmosphere(2.)
			world.update_lod()
			await process_frame
			if i%15==14:
				places.focus(world.cam.position)
				if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		for i in 20:await RenderingServer.frame_post_draw
		var frame=root.get_texture().get_image()
		print(shot[0]," ",shot[1]," ",world.sky.hour," ",places.active.size(),"/",places.wanted.size()," ",frame.get_size()," ",RenderingServer.get_current_rendering_method())
		if frame.save_png(out.path_join(shot[0]+".png"))!=OK:
			quit(1)
			return
	quit()

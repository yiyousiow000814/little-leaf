extends SceneTree
## Same optics for the west gully, the bridge and the eastern shoulder.
const VIEWS = [
	["77under",8092,8316,55.,8104,8305,56.,65.],
	["77aerial",8073,8345,87.,8114,8294,55.,59.],
	["77window",8113.024,8306.261,60.575,8088.39,8284.359,60.535,64.],
	["77side",8091,8326,64.,8102,8305,57.,66.],
	["66under",8120,8293,55.2,8134,8280,56.2,65.],
	["66above",8110,8264,77.,8136,8280,57.,61.],
	["77lane",8081,8329,-1.6,8103,8305,55.25,58.],
	["66lane",8149,8269,-1.6,8134,8280,55.25,58.],
]
var out=OS.get_environment("CAFE_OUT")
var world

func _initialize():run.call_deferred()

func position(x,z,h):
	return Vector3(x,h if h>0. else world.height_at(x,z,true)-h,z)

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.sky.hour=13.
	for s in VIEWS:
		world.cam.fov=s[7]
		world.cam.near=.14
		world.cam.look_at_from_position(position(s[1],s[2],s[3]),position(s[4],s[5],s[6]))
		world.update_lod(true)
		var places=world.get_node("places")
		for frame in 160:
			world.update_lod()
			world.atmosphere(6.)
			await process_frame
			if frame>=32 and frame%4==0 and places.active.size()==places.wanted.size() and world.cover.tufts.settled():break
		world.cam.look_at_from_position(position(s[1],s[2],s[3]),position(s[4],s[5],s[6]))
		for frame in 6:await RenderingServer.frame_post_draw
		var p=world.cam.position
		print(s[0]," ",p," above ",p.y-world.height_at(p.x,p.z,true)," | pages ",places.active.size(),"/",places.wanted.size())
		root.get_texture().get_image().save_jpg(out.path_join(s[0]+".jpg"),.953)
	world.queue_free()
	await process_frame
	quit()

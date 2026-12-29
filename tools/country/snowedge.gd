extends SceneTree
## Same optics for the west gully, the bridge and the eastern shoulder.
const VIEWS = [
	["pass",11231,3935,235.,11352,3924,148.,58.],
	["west",11267,3470,354.,11099,3260,161.,54.],
	["ridge",11109,3535,219.,11087,3249,185.,55.],
	["foot",11326,3942,-2.,11352,3924,-6.,67.],
	["tip",11365,3806,-1.5,11385,3779,-2.,65.],
	["fir",11092,3286,-3.,11105,3319,-5.,61.],
	["joined",11353,3825,-2.,11366,3839,-1.,67.],
	["near",11367,3826,-2.,11372.84,3828.51,-1.,66.],
	["second",11386,3819,-2.,11381.545,3816.1772,-1.,63.],
	["woods",11239,3861,200.,11243,3798,184.,60.],
	["grass",11325,3792,-1.3,11309,3782,-.4,66.],
	["high",11130,3276,-1.7,11086,3326,-1.7,61.],
	["east",11613,4179,257.,11667,4029,164.,49.],
]
var out=OS.get_environment("CAFE_OUT")
var world

func _initialize():run.call_deferred()

func position(x,z,h):
	return Vector3(x,h if h>0. else world.height_at(x,z,true)-h,z)

func run():
	assert(not out.is_empty() and DirAccess.dir_exists_absolute(out))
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

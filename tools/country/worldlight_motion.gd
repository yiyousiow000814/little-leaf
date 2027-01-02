extends SceneTree
## Capture the real world twice along the same subpixel walk. This intentionally
## compares only the depth and normal offsets on the existing shadow maps.
const W := 800
const H := 500
const N := 13
const POSES := {
	"star":[[24928.,17.,10212.],[1.,.22,-.65],14.],
	"star_moon":[[24928.,17.,10212.],[1.,.22,-.65],2.],
	"mill":[[7310.091,65.07,8456.841],[-.29398,.13,-.95590],14.],
	"mill_dusk":[[7310.091,65.07,8456.841],[-.29398,.13,-.95590],16.8],
	"coast":[[6797.,9.8,11562.6],[-1.,.07,.86],14.],
	"maple":[[24769.,29.81,6530.],[18.,-7.,68.],14.],
	"oldcity":[[9976.6,79.0054,10334.6],[9.97,3.66,-10.16],9.5],
	"forest":[[9822.,51.,7131.],[-15.,-3.,-5.],14.],
	"leaf":[[9065.207,65.5,7131.036],[-.919,.13,.394],14.]
}

var world
var places
var out := OS.get_environment("MOTION_OUT")
var failures := 0

func _initialize():
	call_deferred("check")

func vec(p) -> Vector3:
	return Vector3(p[0],p[1],p[2])

func sample(key: String):
	var pose: Array = POSES[key]
	var eye := vec(pose[0])
	var camera: Camera3D = world.cam
	camera.position = eye
	camera.basis = Basis.looking_at(vec(pose[1]),Vector3.UP)
	world.sky.hour = pose[2]
	world.update_lod(true)
	world.atmosphere(60.)
	for i in 600:
		await process_frame
		if i%15 == 14:
			places.focus(eye)
			if places.active.size() >= places.wanted.size() and i >= 44:
				break
	for i in 9:await RenderingServer.frame_post_draw
	var signature = hash(places.active.keys())
	var lights := [world.sky.sun,world.sky.moon]
	var targets := []
	for source in lights:
		targets.append([source.shadow_bias,source.shadow_normal_bias])
	for mode in ["before","after"]:
		for i in 2:
			lights[i].shadow_bias = .032 if mode=="before" else targets[i][0]
			lights[i].shadow_normal_bias = .66 if mode=="before" else targets[i][1]
		camera.position = eye
		for i in 4:await RenderingServer.frame_post_draw
		var stem := out.path_join(key+"-"+mode)
		var data := FileAccess.open(stem+".gray",FileAccess.WRITE)
		for i in N:
			camera.position = eye + Vector3(2.,0.,1.)*((i-6)/512.)
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image()
			if image.get_size()!=Vector2i(W,H) or signature!=hash(places.active.keys()):
				failures += 1
			if i==6 and image.save_png(stem+".png")!=OK:
				failures += 1
			image.convert(Image.FORMAT_L8)
			data.store_buffer(image.get_data())
		data.close()
	print("MOTION ",key," active=",places.active.size()," hour=",pose[2]," offsets=",targets," errors=",failures)

func check():
	if out.is_empty() or DisplayServer.get_name()=="headless":
		push_error("Set MOTION_OUT, use a GPU and --resolution 800x500")
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(out)
	world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.cam.near = .047
	world.cam.fov = 72.
	world.sky.rate = 0.
	places = world.get_node("places")
	for key in POSES:await sample(key)
	world.queue_free()
	for i in 5:await process_frame
	quit(0 if failures==0 else 1)

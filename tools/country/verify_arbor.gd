extends SceneTree
## Isolated structural preview. Run with CAFE_OUT set and --quality=high.
const SUPPORT = preload("res://terrain/places/arbor/supports.gd")
var cam := Camera3D.new()
var folder=OS.get_environment("CAFE_OUT")
var failed=0

func _initialize():
	call_deferred("run")

func capture(tree, tag, eye, look):
	cam.look_at_from_position(tree.to_global(eye),tree.to_global(look),Vector3.UP)
	for i in 6:await RenderingServer.frame_post_draw
	var picture := root.get_texture().get_image()
	if picture.save_png(folder.path_join(tag+".png"))!=OK:failed+=1

func run():
	var scene=Node3D.new()
	root.add_child(scene)
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("87c1d3")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("c5e1ff")
	env.ambient_light_energy=.53
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(18,41,0)
	sun.light_color=Color("ffdead")
	sun.light_energy=1.38
	root.get_node("Quality").sun(sun,44.)
	scene.add_child(sun)
	var rim=DirectionalLight3D.new()
	rim.rotation_degrees=Vector3(-24,-115,0)
	rim.light_color=Color("ffa353")
	rim.light_energy=1.65
	scene.add_child(rim)
	cam.environment=env
	cam.near=.04
	cam.fov=60
	scene.add_child(cam)
	cam.current=true
	root.get_node("Quality").screen(root)
	DirAccess.make_dir_recursive_absolute(folder)
	var src=SUPPORT.new()
	var ids=src.rows.keys()
	src.free()
	var roots=0
	var samples=0
	for key in ids:
		var tree=SUPPORT.new()
		scene.add_child(tree)
		tree.build(int(key))
		var box=tree.get_child(0).mesh.get_aabb()
		for t in tree.row.roots:
			roots+=1
			if not box.has_point(tree.point(t[0])):failed+=1
		samples+=tree.row.paths
		if DisplayServer.get_name()!="headless" and key in ["1093","1122","1149"]:
			var t=tree.row.roots[0]
			var a=tree.point(t[0])
			var b=tree.point(t[1])
			await capture(tree,key+"-full",Vector3(7,3,-15),Vector3(0,6,2.))
			await capture(tree,key+"-top",b+Vector3(2,-6,-2.4),b-Vector3.UP*1.45)
			await capture(tree,key+"-join",a+Vector3(signf(a.x)*1.8,-.95,-1.45),a)
		tree.free()
	print("Validated assemblies ",ids.size()," roots ",roots," paths ",samples," errors ",failed)
	quit(0 if failed==0 else 1)

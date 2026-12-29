extends Node
## Load the actual pre-existing district. Static review timestamps do not
## replace the 540 second real-time mode in the controller.
var weather=preload("res://kit/thunder/storm.gd").new()
var frame_id:=0
var destination=OS.get_environment("CAFE_OUT").path_join("Storm")
var world


func capture(t:float,label:String,settle:=5):
	for n in settle:
		await get_tree().process_frame
		weather.elapsed=t
		await RenderingServer.frame_post_draw
	var picture=get_viewport().get_texture().get_image()
	var saved=picture.save_jpg(destination.path_join(label+".jpg"),.91)
	assert(saved==OK)
	frame_id+=1


func _ready():
	var args=OS.get_cmdline_user_args()
	var mill=args.has("--mill")
	var city=args.has("--star")
	var boat=args.has("--sail")
	var area="星川" if city else ("麦丘村" if mill else "海边小镇")
	var source="res://town/star.tscn" if city else ("res://wheat/village.tscn" if mill else "res://town/coast.tscn")
	if boat:
		source="res://town/brine.tscn"
		area="盐湾"
	var label="Star" if city else ("Mill" if mill else ("Sail" if boat else "Pier"))
	world=load(source).instantiate()
	add_child(world)
	if not boat:world.frame("CrossNight" if city else ("Mill" if mill else "Pier"))
	if boat:
		world.cam.look_at_from_position(Vector3(15644.,6.5,8646.),Vector3(15643.,5.5,8666.),Vector3.UP)
	if mill:
		var eye=Vector3(7329.,71.,8410.)
		world.cam.position=eye
		eye.y+=1.74-world.clearance()
		world.cam.look_at_from_position(eye,Vector3(7291,74.,8454),Vector3.UP)
	world.sky.hour=20.5 if city else 16.58
	world.sky.advance(0.)
	world.cam.fov=55.
	var forward=-world.cam.global_basis.z
	var direction=-Vector2(forward.x,forward.z).normalized()
	if mill:direction=direction.rotated(-.43)
	add_child(weather)
	weather.manual=args.has("--clips") or args.has("--shots") or args.has("--lapse") or args.has("--full")
	weather.reduced_flashes=args.has("--dim") or args.has("--reduced-flashes")
	var started=weather.start(world,area,741,direction)
	assert(started)
	var strikes=weather.forecast.strikes
	print("STORM_PANES ",weather._windows.size()," INCLUDING TRANSPARENT ",
		weather._windows.filter(func(row):return row[2].shader==preload("res://kit/thunder/glass.gdshader")).size())
	var gap=1.e5
	for i in range(1,strikes.size()):
		gap=minf(gap,strikes[i].start-strikes[i-1].start)
	print("STORM ",area," count ",strikes.size()," gap ",gap," first ",strikes[0].start)
	if not weather.manual:return
	DirAccess.make_dir_recursive_absolute(destination)
	for n in 8:await RenderingServer.frame_post_draw
	if args.has("--clips"):
		# Four five-second stretches of normal-speed simulation. Pair with
		# --fixed-fps 24. Let new materials and the cloud mask settle first.
		for start in [58.,129.,258.,458.]:
			weather.elapsed=start
			for j in 6:await RenderingServer.frame_post_draw
			for i in 120:
				weather.elapsed=start+i/24.
				await RenderingServer.frame_post_draw
				var saved=get_viewport().get_texture().get_image().save_jpg(destination.path_join(label+"%05d.jpg"%frame_id),.93)
				assert(saved==OK)
				frame_id+=1
	elif args.has("--full"):
		# One deterministic clock for climate, rain and shader TIME. Pair
		# with --fixed-fps 20, then encode the numbered images at 20 fps.
		for i in 10800:
			weather.elapsed=i/20.
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var saved=get_viewport().get_texture().get_image().save_jpg(destination.path_join("%05d.jpg"%i),.88)
			assert(saved==OK)
			frame_id+=1
	elif args.has("--lapse"):
		var schedule=[]
		for i in 541:schedule.append(float(i))
		for s in strikes:
			schedule.append(s.start+.06)
		schedule.sort()
		for t in schedule:await capture(t,"%04d"%frame_id,2)
	else:
		for t in [0.,60.,130.06,135.,260.,460.,540.]:
			await capture(t,label+str(int(t)))
	print("STORM_FRAMES ",frame_id)
	get_tree().quit()

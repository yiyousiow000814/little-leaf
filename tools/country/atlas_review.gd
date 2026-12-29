extends SceneTree
## Offline north-up views. Load the far tiers before moving the capture camera.
var world
var target: SubViewport
var eye: Camera3D
var out=OS.get_environment("CAFE_OUT")
var args=OS.get_cmdline_user_args()
var loaded_ok=false

func _initialize():call_deferred("run")

func shot(label,x,z,width,w,h,alt=4200.):
	target.size=Vector2i(w,h)
	eye.set_orthogonal(width,1.,64000.)
	eye.keep_aspect=Camera3D.KEEP_WIDTH
	eye.look_at_from_position(Vector3(x,alt,z),Vector3(x,0,z),Vector3.FORWARD)
	for frame in 2:
		target.render_target_update_mode=SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
	var photo=target.get_texture().get_image()
	var err=photo.save_jpg(out+"/"+label+".jpg",.95) if args.has("--streets") else photo.save_png(out+"/"+label+".png")
	if err!=OK:
		push_error(label)
		quit(1)
	print("Captured ",label," ",photo.get_size())

# Use the world's own camera and active weather. One frame per view.
var flight_ok=false
func from_air(all_loaded:bool):
	var places=world.get_node("places")
	var views=[
		["Islands",14004.,8802.,16000.,0.,60.,4608,2880],
		["Valley",9060.,8340.,4700.,940.,62.,2400,2800],
		["Lake",3440.,7800.,2050.,900.,54.,2520,2048],
		["Leaf",8930.,7160.,1780.,1190.,54.,2880,1920],
		["Riverside",8940.,7410.,540.,510.,55.,2400,1500],
		["Trees",3790.,8160.,450.,390.,54.,2400,1500]]
	if args.has("--low"):
		views=[
			["StationBridge",9012.,7350.,232.,112.,55.,2500,1600],
			["ForestBridge",3640.,7620.,238.,94.,55.,2500,1600],
			["LakeShore",3970.,8280.,242.,104.,54.,2500,1600]]
	for view in views:
		var aim=Vector3(view[1],world.height_at(view[1],view[2]),view[2])
		var here=aim+Vector3(0,view[3],view[4])
		target.size=Vector2i(view[6],view[7])
		eye.keep_aspect=Camera3D.KEEP_HEIGHT
		eye.set_perspective(view[5],clampf(here.y*.002,.3,40.),64000.)
		eye.look_at_from_position(here,aim,Vector3.FORWARD)
		if all_loaded:
			world.sky.advance(0.)
		else:
			world.update_lod(true)
			for frame in 6000:
				OS.delay_msec(3)
				for tick in 5:places._process(0.)
				await process_frame
				if frame>40 and places.active.size()>=places.wanted.size():break
			# At altitude an empty request set used to pass the count test.
			if view[0] in ["Lake","Leaf"]:
				var types={}
				for id in places.wanted:
					var k=int(id)
					if places.active.has(id):
						types[places.cells[~k if k<0 else k][1]]=true
				if not types.has_all([0,1,3]):
					push_error("Missing houses, streets or trees at "+str(view[0]))
					quit(1)
					return
			if places.active.size()<places.wanted.size():
				push_error("Missing district detail at "+str(view[0]))
				quit(1)
				return
		world.atmosphere(2.)
		print(view[0]," ",here," to ",aim," loaded ",places.active.size(),"/",places.wanted.size())
		for frame in 6:
			target.render_target_update_mode=SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
		var photo=target.get_texture().get_image()
		var err=photo.save_jpg(out+"/"+view[0]+".jpg",.97)
		if err!=OK:
			push_error(view[0])
			quit(1)
			return

	flight_ok=true

func run():
	var shell=args.has("--shell")
	world=load("res://shell/island.tscn" if shell else "res://terrain/world.tscn").instantiate()
	if args.has("--flight"):
		target=SubViewport.new()
		target.size=Vector2i(960,600)
		target.render_target_update_mode=SubViewport.UPDATE_DISABLED
		root.add_child(target)
		target.add_child(world)
		world.set_process(false)
		eye=world.cam
		if args.has("--preload"):
			eye.position=Vector3(14004,8200,8802)
			world.update_lod(true)
			await landscape()
			if not loaded_ok:
				target.free()
				return
		await from_air(args.has("--preload"))
		target.free()
		if flight_ok:quit()
		return
	root.add_child(world)
	world.set_process(false)
	world.cam.position=Vector3(5823,115,16014) if shell else Vector3(14004,8200,8802)
	world.update_lod(true)
	world.atmosphere(2.)
	target=SubViewport.new()
	target.msaa_3d=Viewport.MSAA_2X # quality: ok Offline capture only.
	target.render_target_update_mode=SubViewport.UPDATE_DISABLED
	world.add_child(target)
	eye=world.cam.duplicate()
	target.add_child(eye)
	eye.current=true
	if shell:
		world.pearl.hour=13.
		world.pearl.advance(world,1.)
		world.weather(3.)
		eye.environment.fog_enabled=false
		eye.environment.tonemap_exposure=.82
		await shot("Shell",5823,16014,672.,3840,3200,130.)
	elif args.has("--banks"):
		for row in [["Ferry",10013.,8376.],["North",3250.,7176.],["Lake",4050.,8370.],["Town",7970.,6060.],["Bend",9822.,7558.],["Old",9960.,9390.],["ForestRoad",2940.,7176.]]:
			await streets([row[0],row[1],row[2],304.])
	elif args.has("--streets"):
		var places=world.get_node("places")
		var index={}
		for key in places.districts:
			var district=places.districts[key]
			var count=-1
			var c
			for i in range(district[1],district[2]):
				var cell=places.cells[i]
				if cell[1]==0 and cell[4]>count:
					c=cell[0].get_center()
					count=cell[4]
			if key=="leaf":c=Vector3(8960,0,7120)
			if key=="star":c=Vector3(25450,0,10020)
			if key=="wheat":c=Vector3(7397,0,8589)
			if c==null:continue
			index[key]=[c.x,c.z]
			var location=[key,c.x,c.z,260.]
			await streets(location)
		FileAccess.open(out+"/index.json",FileAccess.WRITE).store_string(JSON.stringify(index))
	else:
		await landscape()
	world.free()
	quit()

func landscape():
	for i in world.patches.keys():world.patch_page(i,false)
	# Keep road cuts, shoulders and foundations even when the player is far away.
	# This dedicated scene never transitions back to a walking camera.
	world.cover.pages={}
	for i in world.tiles.size():
		world.tiles[i].mesh=world.close_grid if world.refresh_page(i,true) else world.grids[0]
	world.atmosphere(2.)
	world.get_node("places").atlas_crowns=true
	print("Survey relief ",world.loaded.size(),"/",world.pages.size())
	var focus=world.cam.position
	for layer in ["places","paving","rails","roadbridges","trainbridges"]:
		var branch=world.get_node(layer)
		branch.horizon_scale=26.
		branch.focus(focus)
		print("Loaded ",layer," ",branch.get_child_count())
	var forest=world.get_node("forest97")
	forest.horizon=18000.
	forest.crown_near=0.
	forest.crown_mid=0.
	forest.grass_start=0.
	forest.focus(focus+Vector3(10,0,0))
	print("Forest ",forest.active.size(),"/",forest.pages.size())
	var places=world.get_node("places")
	# The normal skyline does not request local street surfaces or town trees.
	places.lock.lock()
	for i in places.cells.size():
		if places.cells[i][1] in [1,3] and not places.wanted.has(i):
			places.wanted[i]=2400.
			places.work.append(i)
	places.lock.unlock()
	places.wake.post()
	var extras=[]
	for layer in ["cape","outland"]:
		var b=world.get_node(layer)
		b.scenery_scale=44.
		b.focus(focus)
		extras.append(b)
	var plots=world.get_node("meadows")
	for key in plots.pages:
		if not plots.active.has(key):
			plots.load_page(key,plots.pages[key])
	print("Fields ",plots.active.size())
	var deadline=Time.get_ticks_msec()+180000
	var frame=0
	while Time.get_ticks_msec()<deadline:
		frame+=1
		OS.delay_msec(4)
		for branch in extras:
			for step in 4:branch._process(0.)
		for tick in 6:places._process(0.)
		await process_frame
		if frame%100==0:print("Skyline ",places.active.size(),"/",places.wanted.size())
		if places.active.size()>=places.wanted.size() and extras.all(func(s):return s.active.size()>=s.wanted.size()):break
	for branch in extras:print(branch.name," ",branch.active.size(),"/",branch.wanted.size())
	print("Skyline final ",places.active.size(),"/",places.wanted.size())
	if places.active.size()<places.wanted.size() or extras.any(func(s):return s.active.size()<s.wanted.size()):
		push_error("Missing scenery, refusing to export a partial skyline")
		quit(1)
		return
	loaded_ok=true
	if args.has("--flight"):return
	eye.environment.fog_enabled=false
	eye.environment.tonemap_exposure=.76
	await shot("Forest",3411,7773,1958.,1536,1536)
	await shot("River",8757,7131,2810.,1536,1536)
	await shot("Road",9150.,6410.,6200.,2200,1320)
	await shot("Ferry",10080.,8650.,1330.,1250,1250)
	await shot("SouthRiver",9000.,8450.,4750.,1748,2240)
	if args.has("--check"):return
	await shot("World",14004,8802,28900.,5760,3648)
	await shot("Northeast",23457,6348,6800.,3600,2304)
	await shot("East",26292,10725,3680.,2304,3600)
	await shot("Southeast",22425,13332,5550.,3600,2304)
	await shot("South",7551,15777,4800.,3600,2520)
	await shot("West",1041,10902,906.,1900,2060)
	await shot("Mainland",10005,6960,19460.,5800,4250)
	await shot("Station",8960,7150,798.,3000,2100)
	await shot("Star",25460,9985,1830.,2700,2500)

func streets(place):
	var x=place[1]
	var z=place[2]
	var y=world.height_at(x,z,true)
	var places=world.get_node("places")
	world.cam.position=Vector3(x,y+33.,z)
	world.cam.rotation=Vector3(-PI*.5,0,0)
	world.update_lod(true)
	for frame in 3600:
		world.atmosphere(2.)
		if frame%75==74:places.focus(world.cam.position)
		for tick in 3:places._process(0.)
		await process_frame
		if frame>50 and places.active.size()>=places.wanted.size():break
	print(place[0]," ",places.active.size(),"/",places.wanted.size())
	eye.environment.fog_enabled=false
	eye.environment.tonemap_exposure=.76
	await shot(place[0],x,z,place[3],1800,1200,y+160.)

extends SceneTree
## Capture the standalone district. Only the show clock is scrubbed for repeatable shots.
const SHOWS=preload("res://town/star_shows.gd")
const PERIODS=[18.,13.26,18.,15.,12.]
# title, stage, time in loop, game hour, FOV, eye and target (or shared survey key)
const PICTURES=[
	["MallDay",0,1.,14.21,56.,Vector3(25414,16.05,10354),Vector3(25395,24,10337)],
	["MallNight",0,1.,20.05,56.,Vector3(25414,16.05,10354),Vector3(25395,24,10337)],
	["Ad",2,5.2,20.05,47.,Vector3(25408,18,10354),Vector3(25423.3,32,10336)],
	["Trailer",3,2.85,20.05,39.,Vector3(25368,17,10129),Vector3(25367.6,21,10139.35)],
	["Match",4,6.4,20.05,40.,Vector3(25222,18,10302),Vector3(25201.45,24,10303.1)],
	["StageNight",0,2.,20.05,48.,"StageNight"],
	["Street",4,5.,20.05,57.,Vector3(25208,15.4,10316),Vector3(25208,18,10290)],
	["Shops",0,5.,20.05,57.,Vector3(25700,14,9909),Vector3(25700,17,9874)],
	["Square",0,5.,20.05,57.,"SquareNight"],
	["Goose",1,5.,20.05,43.,Vector3(25699,17,10358),Vector3(25689,28,10340)],
]

func _initialize():
	capture.call_deferred()

func capture():
	var out=OS.get_environment("STAR_CAPTURES")
	var compat=OS.get_cmdline_user_args().has("--mall-compat")
	var method="gl_compatibility" if compat else "forward_plus"
	if out.is_empty() or RenderingServer.get_current_rendering_method()!=method:
		push_error("Set STAR_CAPTURES and run with --rendering-method "+method)
		quit(1)
		return
	if DirAccess.make_dir_recursive_absolute(out)!=OK:
		push_error("Cannot create "+out)
		quit(1)
		return
	var world=load("res://town/star.tscn").instantiate()
	root.add_child(world)
	world.preview=true
	var screens
	for child in world.get_children():
		if child.get_script()==SHOWS:screens=child
	if screens==null or screens.stages.size()!=5:
		push_error("Expected five screens")
		quit(1)
		return
	screens.set_process(false)
	var daylight=[]
	var checked={}
	for p in PICTURES:
		if compat and not p[0].begins_with("Mall"):continue
		if p.size()==6:world.frame(p[5])
		else:world.cam.look_at_from_position(p[5],p[6])
		world.sky.hour=p[3]
		world.sky.advance(0.)
		world.cam.fov=p[4]
		screens.elapsed=PERIODS[p[1]]+p[2]-p[1]*2.17
		screens._process(0.)
		for i in 8:await process_frame
		await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image()
		var err=img.save_jpg(out.path_join(p[0]+".jpg"),.96)
		if err!=OK or screens.stages[0].show!=null or (p[1]>0 and screens.stages[p[1]].show==null):
			push_error("Capture failed: "+p[0])
			quit(1)
			return
		print(p[0]," ",world.cam.position," ",img.get_size()," ",img.get_pixelv(img.get_size()/2).to_html(false))
		if p[0].begins_with("Mall"):
			var rgb=[]
			for u in [.35,.50,.70]:
				var c=img.get_pixel(roundi(u*img.get_width()),roundi(.44*img.get_height()))
				rgb.append(c)
				if p[0]=="MallNight" and c.get_luminance()>=daylight[rgb.size()-1].get_luminance():
					push_error("Mall is not dimmer at night")
					quit(1)
					return
			print(p[0]," left, middle, right ",rgb[0].to_html(false)," ",rgb[1].to_html(false)," ",rgb[2].to_html(false))
			if rgb[0].g-rgb[0].r<.08 or rgb[2].r-rgb[2].b<.08:
				push_error("Missing green or orange tint")
				quit(1)
				return
			daylight=rgb
		elif p[1]>0 and not checked.has(p[1]):
			var show=screens.stages[p[1]].show
			var previous=show.get_texture().get_image()
			screens._process(1.25)
			for i in 3:await process_frame
			await RenderingServer.frame_post_draw
			var now=show.get_texture().get_image()
			var changed=0
			for y in range(0,now.get_height(),8):
				for x in range(0,now.get_width(),8):
					if absf(now.get_pixel(x,y).get_luminance()-previous.get_pixel(x,y).get_luminance())>.04:changed+=1
			print(show.id," changed samples ",changed)
			if changed<10:
				push_error("Playback probe failed on "+p[0])
				quit(1)
				return
			checked[p[1]]=true
	quit(0 if compat or checked.size()==4 else 1)

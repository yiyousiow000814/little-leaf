extends SceneTree
## Run the five signs in the streamed atlas. Scrub the game clock and each
## performance to reproduce day, dusk, night and playback changes in 3D.
const SHOWS=preload("res://town/star_shows.gd")
const PERIODS=[18.,13.26,18.,15.,12.]
const STREET=Vector3(25414.,16.05,10354.)
const MALL=Vector3(25395.,24.,10337.)
const SHOTS=[
	["MallDay",0,1.,14.21,56.,STREET,MALL],
	["MallDusk",0,1.,18.,56.,STREET,MALL],
	["MallNight",0,1.,20.05,56.,STREET,MALL],
	["Plaza",0,1.,20.05,70.,Vector3(25408.,15.4,10360.),Vector3(25396.,19.,10336.)],
	["Rain",0,1.,20.05,70.,Vector3(25408.,15.4,10360.),Vector3(25396.,19.,10336.)],
	["Avenue",2,5.,20.05,68.,Vector3(25406.,15.4,10359.),Vector3(25421.,22.,10329.)],
	["Ad",2,5.2,20.05,47.,Vector3(25408,18,10354),Vector3(25423.3,32,10336)],
	["Umbrella",2,8.7,20.05,47.,Vector3(25408,18,10354),Vector3(25423.3,32,10336)],
	["Coat",2,16.8,20.05,47.,Vector3(25408,18,10354),Vector3(25423.3,32,10336)],
	["Trailer",3,2.85,20.05,44.,Vector3(25367.5,18,10131.5),Vector3(25367.6,21,10139.35)],
	["Match",4,6.2,20.05,57.,Vector3(25222,18,10302),Vector3(25201.45,24,10303.1)],
	["Street",4,5.,20.05,57.,Vector3(25208,15.4,10316),Vector3(25208,18,10290)],
	["Shop",0,5.,20.05,57.,Vector3(25456,15.5,10346),Vector3(25484,17,10339)],
	["Shops",0,5.,20.05,57.,Vector3(25700,14,9909),Vector3(25700,17,9874)],
	["Goose",1,7.1,20.05,43.,Vector3(25699,17,10358),Vector3(25689,28,10340)]]
var folder=OS.get_environment("STAR_CAPTURES")
var world
var signs
var shots={}
var passed=true
var previous=[]
func _initialize():
	call_deferred("run")

func run():
	if folder.is_empty() or DirAccess.make_dir_recursive_absolute(folder)!=OK:
		push_error("Set STAR_CAPTURES to a writable evidence directory")
		quit(1)
		return
	seed(765)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.sky.rate=0.
	var places=world.get_node("places")
	var prev=Vector3.INF
	var compat=RenderingServer.get_current_rendering_method()=="gl_compatibility"
	for s in SHOTS:
		if compat and not s[0].begins_with("Mall"):continue
		world.sky.hour=s[3]
		world.sky.rain=.8 if s[0]=="Rain" else 0.
		world.sky.target_rain=world.sky.rain
		world.cam.look_at_from_position(s[5],s[6])
		world.cam.fov=s[4]
		world.sky.advance(0.)
		if prev.distance_to(s[5])>50.:
			prev=s[5]
			world.update_lod(true)
			for i in 900:
				world.update_lod()
				world.atmosphere(5.)
				await process_frame
				if i%15==14:
					places.focus(world.cam.position)
					if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
			print("Loaded ",places.active.size(),"/",places.wanted.size())
			for node in places.city_marks.get_children():
				if node.get_script()==SHOWS:signs=node
			if not signs or signs.stages.size()!=5:
				push_error("Screens not loaded")
				quit(1)
				return
			signs.set_process(false)
		signs.elapsed=PERIODS[s[1]]+s[2]-s[1]*2.17
		signs._process(0.)
		for i in 18:await RenderingServer.frame_post_draw
		var frame=root.get_texture().get_image()
		if frame.save_jpg(folder.path_join(s[0]+".jpg"),.97)!=OK:passed=false
		var stage=signs.stages[s[1]]
		var samples=[]
		for u in [.35,.5,.70]:
			samples.append(frame.get_pixel(roundi(u*frame.get_width()),roundi(.44*frame.get_height())).to_html(false))
		print(s[0]," ",stage.a[0]," ",samples," ",stage.mat.emission_energy_multiplier," ",world.sky.day)
		shots[s[0]]={"id":stage.a[0],"time":s[3],"samples":samples,"power":stage.mat.emission_energy_multiplier}
		if s[0].begins_with("Mall"):
			var left=Color(samples[0])
			var right=Color(samples[2])
			if left.g-left.r<.08 or right.r-right.b<.08:passed=false
			for i in previous.size():
				if Color(samples[i]).get_luminance()>=Color(previous[i]).get_luminance():passed=false
			previous=samples
		if s[0] in ["Plaza","Rain"]:
			for light in stage.spill:light.visible=false
			for i in 12:await RenderingServer.frame_post_draw
			var unlit=root.get_texture().get_image()
			var total=0.
			var count=0
			for y in range(roundi(frame.get_height()*.70),roundi(frame.get_height()*.84),5):
				for x in range(roundi(frame.get_width()*.1),frame.get_width()/2,5):
					total+=frame.get_pixel(x,y).get_luminance()-unlit.get_pixel(x,y).get_luminance()
					count+=1
			shots[s[0]].road_light_delta=total/count
			if total/count<.005:passed=false
			print("Road delta ",total/count)
		if signs.stages[0].show!=null:
			push_error("Reserved screen must stay empty")
			quit(1)
			return
		if s[1]>0:
			if not stage.show:
				push_error("No playback")
				quit(1)
				return
			var before=stage.show.get_texture().get_image()
			signs._process(1.25)
			for i in 4:await RenderingServer.frame_post_draw
			var after=stage.show.get_texture().get_image()
			var changed=0
			for y in range(0,after.get_height(),8):
				for x in range(0,after.get_width(),8):
					if absf(before.get_pixel(x,y).get_luminance()-after.get_pixel(x,y).get_luminance())>.04:changed+=1
			print("Changes ",changed)
			shots[s[0]].changed=changed
			if changed<10:passed=false
	var f=FileAccess.open(folder.path_join("measurements.json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(shots,"  "))
	f.close()
	world.queue_free()
	for i in 5:await process_frame
	if not passed:push_error("Screen colour, light or motion checks failed")
	quit(0 if passed else 1)

extends Node3D
## Independent walk-through. 1/2 select a service at the station, mouse to look,
## In the connected world (--sakura-stop), 3/4 join a lakeside/coastal ride.
## WASD walk, E sit/stand, F vary wind, T change daylight. No cab controls.
const DIR="res://terrain/sleeper/"
var spacing=22.
var rig
var station
var world
var datum=Vector3.ZERO
var sky
var aerial_reach=0.
const GRID=.04
const FIRST=6
var climate
var effects=preload("res://terrain/sleeper/sounds.gd").new()
var eye=Camera3D.new()
var cars:=[]
var seats:=[]
var floors:=[]
var train=0
var foot=Vector3.ZERO
var yaw=0.
var pitch=0.
var seated=false
var opened=false
var target=Vector3.ZERO
var seat_yaw=0.
var breeze=.02
var capturing=false
var aisles=JSON.parse_string(FileAccess.get_file_as_string(DIR+"aisles.json"))

func _ready():
	if "--sakura-stop" in OS.get_cmdline_user_args():
		# Same survey and world stream as the walking preview.
		world=load("res://terrain/world.tscn").instantiate()
		world.manual=true
		add_child(world)
		world.set_process(false)
		world.set_process_unhandled_input(false)
		station=world.get_node("SakuraStop")
		datum=station.ORIGIN
		eye.free()
		eye=world.cam
		climate=world.sky
		climate.rate=0.
	else:
		add_child(eye)
		eye.current=true
		eye.far=2400.
		climate=preload("res://kit/climate.gd").new()
		add_child(climate)
		climate.hour=17.75
		climate.setup(eye)
		sky=climate
		station=preload("res://terrain/sakura_stop/main.gd").new()
		add_child(station)
		station.position=-station.ORIGIN
		station.focus(station.ORIGIN)
	# Resolve contact from tabletop props and the thin window dividers.
	# Keep the world shadow distance and lower quality presets intact.
	if climate.sun.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS:
		climate.sun.directional_shadow_split_1=.024
		climate.sun.directional_shadow_split_2=.082
		climate.sun.shadow_blur=.82
	eye.near=.038
	eye.fov=71.
	for i in 10:
		var code=("1_"+str(i+1)) if i<FIRST else "2_"+str(i-FIRST+1)
		cars.append(code)
		var data=JSON.parse_string(FileAccess.get_file_as_string(DIR+code+".json"))
		var heights=PackedFloat32Array()
		heights.resize(490*86)
		for b in data["方块"]:
			for x in range(maxi(0,roundi((b[0]+9.8)/GRID)),mini(490,roundi((b[3]+9.8)/GRID))):
				for z in range(maxi(0,roundi((b[2]+1.71)/GRID)),mini(86,roundi((b[5]+1.71)/GRID))):
					heights[x*86+z]=maxf(b[4],heights[x*86+z])
		var walls=aisles.walls[code].hex_decode()
		var gaps=aisles.open[code].hex_decode()
		for k in heights.size():
			if walls[k>>3] & (1<<(k%8)):heights[k]=4.
			if gaps[k>>3] & (1<<(k%8)):heights[k]=0.
		floors.append(heights)
		seats.append(layout(i,data["座位"]))
	add_child(effects)
	capturing=OS.get_environment("CABIN_QA")!=""
	board(0)
	if capturing:inspect()
	else:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func layout(i,source):
	var result=[]
	if i==1:
		for x in [-1.4,-.64,.12,.92,1.68]:
			result.append([Vector3(x,.75,-.47),0.])
	for row in source:
		if row["种"]!="坐":continue
		var p=Vector3(row.at[0],row.at[1],row.at[2])
		var angle=atan2(-row["向"][0],-row["向"][2])
		if i==6 and p.x< -5.:
			if absf(p.z)>.98 or absf(p.z)<.4:continue
			angle=PI*.5
		elif i==7:
			var centre=-6.33+4.32*roundf((p.x+6.33)/4.32)
			angle=atan2(p.x-centre,p.z-.74)
		elif i==8:
			angle=PI if p.z<.7 else 0.
		elif i>=6:
			if absf(p.z)>1.43:continue
			angle=0. if p.z>.6 else PI
		var free=true
		for s in result:
			if Vector2(p.x-s[0].x,p.z-s[0].z).length()<.6:free=false
		if free:result.append([p,angle])
	return result


func board(line,scenic:=false):
	datum=station.ORIGIN if world and not scenic else Vector3.ZERO
	if rig:
		rig.free()
	train=line
	rig=preload("res://terrain/sleeper/rig.gd").new()
	add_child(rig)
	rig.position=datum
	rig.prepare(line)
	if scenic:
		for sample in JSON.parse_string(FileAccess.get_file_as_string(DIR+"shore.json"))[line]:
			rig.shore.append(Vector3(sample[0],sample[1],sample[2]))
		rig.cycle.phase=rig.cycle.RUN
	elif not capturing:
		rig.cycle.cue.connect(effects.play)
		effects.play("brake")
	spacing=rig.spacing
	rig.refresh(0)
	rig.sync()
	seated=false
	foot=Vector3(rig.door_x,0.,-4.42)
	if scenic:foot=Vector3(0.,0.,.35 if line==0 else -.03)
	foot.y=floor_at(foot)
	yaw=-PI*.5 if scenic else PI
	pitch=-.04
	eye.position=viewpoint()
	eye.rotation=Vector3(pitch,yaw+heading(),0)
	climate.hour=17.55 if train==0 else (15.98 if scenic else 10.)
	climate.advance(0.)
	if world:world.update_lod(true)

func current():
	return rig.closest(foot.x)

func riding():
	return foot.z> -1.81

func local_pos(p):
	var i=rig.closest(p.x)
	var point=rig.get_child(i).transform*Vector3(p.x-i*spacing,p.y,p.z)
	if rig.shore.is_empty():return point
	# Blend both rigid transforms only on the flexible vestibule.
	var j=floori(p.x/spacing)
	if j<0 or j+1>=rig.count:return point
	var delta=p.x-(j+.5)*spacing
	if absf(delta)>=.85:return point
	var left=rig.get_child(j).transform*Vector3(p.x-j*spacing,p.y,p.z)
	var right=rig.get_child(j+1).transform*Vector3(p.x-(j+1)*spacing,p.y,p.z)
	return left.lerp(right,smoothstep(-.85,.85,delta))

func heading()->float:
	return rig.get_child(current()).rotation.y if not rig.shore.is_empty() else 0.

func door_space(door,where):
	var p=datum+local_pos(where)-door.global_position
	if rig.shore.is_empty():return p
	return rig.get_child(rig.closest(where.x)).global_basis.inverse()*p

func viewpoint():
	if not riding():
		var x=rig.anchor+foot.x-rig.cycle.distance
		return datum+Vector3(x,station.elevation(x,foot.z)+1.7,foot.z)
	return datum+local_pos(target if seated else foot+Vector3.UP*1.70)

func floor_at(p):
	var j=rig.closest(p.x)
	var x=p.x-j*spacing
	if not rig.shore.is_empty() and p.z< -1.48:return INF
	if p.z< -1.92:
		var at=local_pos(Vector3(p.x,0,p.z))
		if at.x< -64.4 or at.x>64.6 or p.z< -7.25:return INF
		return station.elevation(rig.anchor+p.x-rig.cycle.distance,p.z)-at.y
	if p.z< -1.48:
		if not rig.gate_at(p) or not rig.cycle.can_cross():return INF
		return 0.
	if p.z>1.49:return INF
	var end=(j==0 and x<0.) or (j==rig.count-1 and x>0.)
	if end and absf(x)>9.13:return INF
	if not end:
		if absf(x)>spacing*.5-.47:
			return 0. if absf(p.z)<.34 else INF
		if absf(x)>(8.48 if train==0 else 8.76):
			return INF if train==1 and p.z>.91 else 0.
	var cx=floori((x+9.8)/GRID)
	var cz=floori((p.z+1.71)/GRID)
	var cells=floors[j+FIRST*train]
	var h=0.
	for ix in range(maxi(0,cx-3),mini(490,cx+4)):
		for iz in range(cz-3,cz+4):
			h=maxf(h,cells[ix*86+iz])
	return h

func advance(v):
	var next=foot+v
	for door in rig.handles:
		var p=door_space(door,next)
		if absf(p.z)<.145 and p.x>-.1 and p.x<.92 and door.rotation.y<1.33:return false
	next.y=floor_at(next)
	if absf(next.y-foot.y)>.205:return false
	foot=next
	return true

func tick_train(dt):
	var waiting=not riding()
	var distance=rig.cycle.distance
	var occupied=rig.gate_at(foot) and absf(foot.z+1.82)<.36
	rig.cycle.advance(dt,occupied)
	if waiting:foot.x+=rig.cycle.distance-distance
	if not capturing:effects.mix_to(riding(),rig.cycle.slide,dt)
	rig.refresh(current())
	rig.sync()
	for door in rig.handles:
		var p=door_space(door,foot)
		var active=absf(p.x-.42)<.96 and p.z<.88 and p.z> -1.46
		door.rotation.y=move_toward(door.rotation.y,PI*.5 if active else 0.,dt*3.65)

func sit():
	if not riding() or foot.z< -1.1:return
	if seated:
		seated=false
		return
	var idx=current()
	var best=1.45
	for slot in seats[idx+FIRST*train]:
		var p=slot[0]+Vector3.RIGHT*(spacing*idx)
		var v=(p-foot)*Vector3(1,0,1)
		var cost=v.length()-.3*v.normalized().dot((-eye.basis.z).rotated(Vector3.UP,-heading()))
		if cost>=best:continue
		if idx+FIRST*train in [3,4] and foot.z>.29:continue
		var visible=true
		for step in range(1,12):
			var test_point=foot.lerp(p,step/12.)
			if floor_at(test_point)>1.81:
				visible=false
				break
		if visible:
			best=cost
			seated=true
			target=p+Vector3.UP*.84
			seat_yaw=slot[1]
	if seated:
		yaw=seat_yaw
		pitch=-.09

func _unhandled_input(event):
	if capturing:return
	if event is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		yaw-=event.relative.x*.002
		pitch=clampf(pitch-event.relative.y*.002,-1.23,1.22)
	if event is InputEventMouseButton:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1:board(0)
			KEY_2:board(1)
			KEY_3,KEY_4:
				if world:board(0 if event.keycode==KEY_3 else 1,true)
			KEY_E:sit()
			KEY_F:opened=not opened
			KEY_T:climate.hour=20. if climate.hour<19. else 10.
			KEY_ESCAPE:Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func _process(dt):
	var flow=climate.storm_wind if not climate.storm_wind.is_zero_approx() else climate.wind*(1.+climate.rain)
	breeze=move_toward(breeze,.08 if opened else .02,dt*.12)
	RenderingServer.global_shader_parameter_set("train_wind",Vector4(flow.x,0,flow.y,breeze))
	var sun=sin((climate.hour-6.)*PI/12.)
	RenderingServer.global_shader_parameter_set("train_lamp",1.-.75*smoothstep(.12,.50,sun))
	if capturing:return
	# Carry the camera with the car before smoothing passenger movement.
	var previous=viewpoint()
	tick_train(dt)
	if riding():eye.position+=viewpoint()-previous
	if world:world.update_lod()
	if not seated:
		var dir=Vector3(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),0,float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
		var v=dir.normalized().rotated(Vector3.UP,yaw)*1.68*minf(dt,.09)
		var steps=maxi(1,ceili(v.length()/.033))
		for j in steps:
			advance(Vector3.RIGHT*v.x/steps)
			advance(Vector3.BACK*v.z/steps)
		rig.refresh(current())
	var to=viewpoint()
	eye.position=eye.position.lerp(to,1.-exp(-dt*12.))
	eye.rotation=Vector3(pitch,lerp_angle(eye.rotation.y,yaw+heading(),1.-exp(-dt*17.)),0.)


func inspect():
	var out=OS.get_environment("CABIN_QA")
	var ok=cycle_check()
	print("CYCLE ",ok)
	for line in 2:
		if line:board(1)
		var n=str(line+1)
		var target_x=rig.anchor+rig.spacing*(2 if line==0 else 0)+(-rig.door_x if line==0 else rig.door_x)
		foot.x=target_x-rig.anchor
		rig.refresh(current())
		rig.sync()
		var y=rig.height(target_x)+1.12
		eye.fov=51.
		for state in ["closed","open","inside"]:
			if state=="open":tick_train(3.5)
			var p=Vector3(target_x+(-.39 if line==0 else .83),y+1.54,-5.42 if line==0 else -4.91)
			var focus=Vector3(target_x+(.46 if line==0 else -.45),y+1.03,-1.8)
			if state=="inside":
				p=Vector3(target_x,y+1.52,-.03)
				focus=Vector3(target_x+(4. if line==0 else -4.),y+1.25,0)
			eye.look_at_from_position(datum+p,datum+focus)
			if world:world.update_lod(true)
			for step in (165 if world and state=="closed" else 18):await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(out.path_join(n+state+".jpg"),.96)
			print(n,state,rig.portals.size()," ",rig.panels.size())
			if state=="open":
				var start=Time.get_ticks_usec()
				for frame in 120:
					tick_train(.016)
					if world:world.update_lod()
					await RenderingServer.frame_post_draw
				print("120 render FPS ",120000000./(Time.get_ticks_usec()-start))
		var walked=trial()
		print("ROUTE ",walked)
		ok=ok and walked
		var platform=foot
		var crossings=0
		for j in rig.count:
			for end in [-1.,1.]:
				if (j==0 and end<0) or (j==rig.count-1 and end>0):continue
				foot=Vector3(j*spacing+end*rig.door_x,0,-3.)
				foot.y=floor_at(foot)
				if move_to(foot.x,-.44) and move_to(foot.x,-3.):crossings+=1
		print("crossings ",crossings)
		ok=ok and crossings==2*(rig.count-1)
		foot=platform
		var original=viewpoint()
		tick_train(189.)
		var drift=viewpoint().distance_to(original)
		print("missed train drift ",drift," train moved ",rig.cycle.distance)
		ok=ok and drift<.002 and rig.cycle.distance>1. and not rig.cycle.can_cross()
		# Re-enter a reachable aisle, take a seat and test riding through departure.
		foot=Vector3(-4.34 if line==0 else -5.18,0.,.02)
		foot.y=floor_at(foot)
		rig.refresh(current())
		rig.sync()
		sit()
		var before=viewpoint()
		for j in 90:tick_train(1./60.)
		var progress=before.x-viewpoint().x
		print("riding ",seated," displacement ",progress)
		ok=ok and seated and progress>.5
	print("PASS ",ok)
	if world:
		world.queue_free()
		set_process(false)
		for i in 5:await get_tree().process_frame
	get_tree().quit(0 if ok else 1)

func move_to(x,z):
	var start=foot
	var delta=Vector3(x-foot.x,0,z-foot.z)
	var steps=ceili(delta.length()/.021)
	for i in steps:
		var v=(start+delta*((i+1.)/steps)-foot)*Vector3(1.,0.,1.)
		if not advance(v):
			print("BLOCKED ",foot," to ",x," ",z," height ",floor_at(foot+v))
			return false
	return true

func trial():
	foot=Vector3(rig.door_x,0.,-4.42)
	foot.y=floor_at(foot)
	if not move_to(foot.x,0.):return false

	for j in rig.count:
		rig.refresh(j)
		rig.sync()
		var code=cars[j+train*FIRST]
		var seat_ok=false
		if j==0:
			var reverse=aisles.walk[code].duplicate()
			reverse.reverse()
			if not move_to(9.78,-.01):return false
			for pair in reverse:
				if not move_to(pair[0]*GRID-9.78,pair[1]*GRID-1.69):return false
		for pair in aisles.walk[code]:
			var x=pair[0]*GRID-9.78+j*spacing
			var z=pair[1]*GRID-1.69
			if not move_to(x,z):return false
		var at=foot
		if j+train*FIRST in [3,4]:
			if not move_to(j*spacing+8.93,.92):return false
			if not move_to(j*spacing-.3,.92):return false
			tick_train(.5)
			if not move_to(foot.x,.05):return false
			sit()
			seat_ok=seated
			seated=false
			if not seat_ok:return false
			if not move_to(foot.x,.92):return false
			if not move_to(j*spacing+8.93,.92):return false
			if not move_to(j*spacing+8.93,at.z):return false
			if not move_to(at.x,at.z):return false
		print("through ",code)
		if j+1<rig.count:
			if not move_to((j+1)*spacing-9.78,-.01):return false
	var exit_x=(rig.count-1)*spacing-rig.door_x
	var path=aisles.walk[cars[train*FIRST+rig.count-1]].duplicate()
	path.reverse()
	for pair in path:
		if not move_to(pair[0]*GRID-9.78+(rig.count-1)*spacing,pair[1]*GRID-1.69):return false
	return move_to(exit_x,0.) and move_to(exit_x,-3.8)

func cycle_check():
	var cycle=preload("res://terrain/sleeper/cycle.gd").new()
	cycle.advance(.38+.3+.58,false)
	if cycle.slide!=0. or cycle.can_cross():return false
	cycle.advance(1.3,false)
	if cycle.step!=0. or cycle.can_cross():return false
	cycle.advance(.72,false)
	if not cycle.can_cross():return false
	cycle.advance(179.99,false)
	if cycle.phase!=cycle.WAIT:return false
	cycle.advance(.02,false)
	if not cycle.warning():return false
	cycle.advance(2.99,true)
	if cycle.phase!=cycle.RING or not cycle.can_cross():return false
	cycle.advance(4.2,false)
	if cycle.slide>=1. or cycle.step!=0.:return false
	cycle.advance(1.5,true)
	if not cycle.can_cross():return false
	cycle.advance(7.8,false)
	if cycle.phase!=cycle.RUN or cycle.slide!=0. or cycle.step!=0.:return false
	cycle.advance(4.,true)
	return cycle.distance>1. and cycle.outward==0. and not cycle.can_cross()

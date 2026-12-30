extends Node3D
## Independent walk-through. 1/2 board at a vestibule, mouse to look,
## WASD walk, E sit/stand, F open window, T change daylight. No cab controls.
const DIR="res://terrain/sleeper/"
const Finish=preload("res://terrain/sleeper/finish.gd")
const LENGTH=19.6
const GRID=.04
const FIRST=6
var climate=preload("res://kit/climate.gd").new()
var eye=Camera3D.new()
var cars:=[]
var seats:=[]
var floors:=[]
var levels:={}
var train=0
var last_car=-1
var foot=Vector3.ZERO
var yaw=0.
var pitch=0.
var seated=false
var opened=false
var target=Vector3.ZERO
var seat_yaw=0.
var breeze=.02
var capturing=false
var doors=[]
var cache={}
var aisles=JSON.parse_string(FileAccess.get_file_as_string(DIR+"aisles.json"))

func _ready():
	add_child(eye)
	eye.current=true
	eye.near=.038
	eye.fov=71.
	eye.far=2400.
	add_child(climate)
	climate.hour=17.75
	climate.setup(eye)
	var water=MeshInstance3D.new()
	water.mesh=PlaneMesh.new()
	water.mesh.size=Vector2(3600,3600)
	water.position.y=-5.
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://terrain/sleeper/sound.gdshader")
	water.material_override=mat
	add_child(water)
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

func board(line):
	train=line
	seated=false
	foot=Vector3(8.91,0.,0.)
	yaw=PI*.5
	pitch=-.05
	last_car=-1
	stream()
	eye.position=foot+Vector3.UP*1.70
	eye.rotation=Vector3(pitch,yaw,0)
	climate.hour=17.75 if train==0 else 10.
	climate.advance(0.)

func current():
	return floori(foot.x/LENGTH+.5)
func stream():
	var where=current()
	if last_car==where:return
	last_car=where
	var new_levels={}
	for j in (6 if train==0 else 4):
		var i=j+FIRST*train
		var lod=["near","mid","far"][mini(2,absi(j-where))]
		var key=cars[i]+"_"+lod
		if levels.has(key):
			new_levels[key]=levels[key]
			continue
		if cache.has(key):
			new_levels[key]=cache[key]
			cache[key].show()
			continue
		var doc=GLTFDocument.new()
		var state=GLTFState.new()
		var error=doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR+key+".bin"),DIR,state)
		if error!=OK:
			push_error(key+" "+error_string(error))
			continue
		var model=doc.generate_scene(state)
		Finish.装(model,train==1,Color(.80,.86,.95),Color(.55,.50,.48),i)
		passages(model,i)
		add_child(model)
		model.position=Vector3(j*LENGTH,0,0)
		new_levels[key]=model
		cache[key]=model
	for key in levels:
		if not new_levels.has(key):
			levels[key].hide()

	levels=new_levels
	doors.clear()
	for group in levels.values():
		doors.append_array(group.find_children("动_房门*","Node3D",true,false))

func floor_at(p:Vector3)->float:
	var j=floori(p.x/LENGTH+.5)
	var count=6 if train==0 else 4
	if j<0 or j>=count or absf(p.z)>1.50:return INF
	var x=p.x-j*LENGTH
	if (j==0 and x< -9.13) or (j==count-1 and x>9.16):return INF
	var vestibule=9.40 if j+FIRST*train in [3,4,7] else (8.22 if train==0 else 8.60)
	if ((j!=0 and x< -vestibule) or (j!=count-1 and x>vestibule)) and absf(p.z)>.35:return INF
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
	for door in doors:
		var p=next-door.global_position
		if absf(p.z)<.145 and p.x>-.1 and p.x<.92 and door.rotation.y<1.33:return false
	next.y=floor_at(next)
	if absf(next.y-foot.y)>.205:return false
	foot=next
	return true

func sit():
	if seated:
		seated=false
		return
	var idx=current()
	var best=1.45
	for slot in seats[idx+FIRST*train]:
		var p=slot[0]+Vector3.RIGHT*(LENGTH*idx)
		var v=(p-foot)*Vector3(1,0,1)
		var cost=v.length()-.3*v.normalized().dot(-eye.basis.z)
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
			KEY_E:sit()
			KEY_F:opened=not opened
			KEY_T:climate.hour=20. if climate.hour<19. else 10.
			KEY_ESCAPE:Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func _process(dt):
	var flow=climate.storm_wind if not climate.storm_wind.is_zero_approx() else climate.wind*(1.+climate.rain)
	breeze=move_toward(breeze,.08 if opened else .02,dt*.12)
	RenderingServer.global_shader_parameter_set("train_wind",Vector4(flow.x,0,flow.y,breeze))
	var sun=sin((climate.hour-6.)*PI/12.)
	RenderingServer.global_shader_parameter_set("train_lamp",1.-.75*smoothstep(-.16,.3,sun))
	animate_doors(dt)
	if capturing:return
	if not seated:
		var dir=Vector3(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),0,float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
		var v=dir.normalized().rotated(Vector3.UP,yaw)*1.68*minf(dt,.09)
		var steps=maxi(1,ceili(v.length()/.033))
		for j in steps:
			advance(Vector3.RIGHT*v.x/steps)
			advance(Vector3.BACK*v.z/steps)
		stream()
	var to=target if seated else foot+Vector3.UP*1.70
	eye.position=eye.position.lerp(to,1.-exp(-dt*12.))
	eye.rotation=Vector3(pitch,lerp_angle(eye.rotation.y,yaw,1.-exp(-dt*17.)),0.)


func liner(parent, pos, size, tint):
	var mesh=BoxMesh.new()
	mesh.size=size
	var m=MeshInstance3D.new()
	m.mesh=mesh
	var mat=StandardMaterial3D.new()
	mat.albedo_color=tint
	mat.emission_enabled=true
	mat.emission=tint*.34
	m.material_override=mat
	parent.add_child(m)
	m.position=pos

func passages(parent,i):
	var suite=i==3 or i==4
	var pale=i>=6
	var oak=Color("bd9973") if pale else Color("512931")
	var rim=Color("f7e4c6") if pale else Color("b98d59")
	for side in [-1.,1.]:
		if (side<0 and i in [0,6]) or (side>0 and i in [5,9]):continue
		var centre=1.03 if suite else (-1.06 if i==7 else 0.)
		var x=side*(8.52 if pale else (8.21 if suite else 9.56))
		var half=.40 if i==7 else .49
		for sign_z in [-1.,1.]:
			liner(parent,Vector3(x,1.06,centre+sign_z*half),Vector3(.28,2.12,.057),oak)
			liner(parent,Vector3(x,1.06,centre+sign_z*(half-.03)),Vector3(.29,2.12,.012),rim)
		liner(parent,Vector3(x,2.116,centre),Vector3(.28,.085,half*2.+.06),oak)
		if suite:
			liner(parent,Vector3(x,1.05,0.),Vector3(.13,2.1,1.035),oak)
		if pale:
			for sign_z in [-1.,1.]:
				liner(parent,Vector3(side*9.215,1.18,sign_z*1.615),Vector3(1.17,2.36,.065),rim)
			liner(parent,Vector3(side*9.215,2.37,0.),Vector3(1.17,.07,3.25),oak)
		var depth=1.17 if pale else .21
		liner(parent,Vector3(side*(9.8-depth*.5),-.027,0.),Vector3(depth,.05,3.21 if pale else 1.04),oak)
		for sign_z in [-1.,1.]:
			liner(parent,Vector3(side*9.72,1.07,sign_z*.505),Vector3(.16,2.14,.046),oak)
		liner(parent,Vector3(side*9.72,2.14,0.),Vector3(.16,.06,1.06),rim)

func animate_doors(dt):
	for door in doors:
		var p=foot-door.global_position
		var active=absf(p.x-.42)<.96 and p.z<.88 and p.z> -1.46
		door.rotation.y=move_toward(door.rotation.y,PI*.5 if active else 0.,dt*3.65)

func inspect():
	var out=OS.get_environment("CABIN_QA")
	var ok=true
	for i in 10:
		if i==6:board(1)
		var poses=[[-3.,1.5,0.,-9.,1.32,0.],[-7.,1.5,0.,-.8,1.1,-.52],[-2.7,1.49,.28,4.,1.27,-.04],[1.67,1.52,-.01,.16,.96,-.94],[-3.68,1.5,-.02,-5.36,1.00,-.98],[2.47,1.65,1.04,7.,1.05,-.5],[-5.08,2.08,.0,-9.,1.13,0.],[-7.85,1.61,.11,-5.5,.8,1.04],[-7.6,1.54,-.24,2.,1.15,.92],[-5.42,1.54,-.01,7.,1.15,1.]]
		var pose=poses[i]
		var offset=Vector3.RIGHT*LENGTH*(i-FIRST*train)
		var prior=foot
		foot=offset+Vector3(pose[0],0.,pose[2])
		stream()
		eye.look_at_from_position(foot+Vector3.UP*pose[1],offset+Vector3(pose[3],pose[4],pose[5]))
		opened=true
		for j in 14:await get_tree().process_frame
		var begin=Time.get_ticks_usec()
		for j in 12:await get_tree().process_frame
		print("WARM ",cars[i]," wall ms/frame ",(Time.get_ticks_usec()-begin)/12000.)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(out.path_join(cars[i]+".jpg"),.95)
		if i==0:
			for j in 45:await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(out.path_join("gust.jpg"),.95)
		if i in [3,7,8]:
			var z=[1.03,-1.06,0.][[3,7,8].find(i)]
			foot=offset+Vector3(-9.03,0.,z)
			eye.look_at_from_position(foot+Vector3.UP*1.62,offset+Vector3(-7.14,1.22,[1.2,-1.22,0.][[3,7,8].find(i)]))
			for j in 6:await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(out.path_join(cars[i]+"_link.jpg"),.94)
		foot=prior
		ok=verify_walk(i,offset) and ok
		print("CABIN ",cars[i]," seats ",seats[i].size()," groups ",levels.size())
	print("RESULT ",ok)
	get_tree().quit(0 if ok else 1)

func verify_walk(i,offset):
	var walked=0
	var sat=false
	for marker in aisles.walk[cars[i]]:
		var p=offset+Vector3(marker[0]*GRID-9.78,0.,marker[1]*GRID-1.69)
		if i==0 or i==6:
			if walked==0:
				foot=p
				foot.y=floor_at(foot)
				walked=1
		var delta=(p-foot)*Vector3(1,0,1)
		var steps=roundi(delta.length()/GRID)
		for j in steps:
			if not advance(delta/steps):
				push_error("blocked "+cars[i]+str(foot-offset)+" to "+str(p-offset))
				return false
			walked+=1
			if i in [3,4] and absf(foot.x-offset.x+.30)<.018:
				var back=foot
				animate_doors(.6)
				for dz in 18:
					if not advance(Vector3.FORWARD*.04):
						push_error("Suite entry "+str(foot-offset))
						return false
				sit()
				sat=seated
				if seated:sit()
				for dz in 18:
					if not advance(Vector3.BACK*.04):return false
				if foot.distance_to(back)>.01:return false
			if not sat and absf(foot.x-offset.x)<5.:
				sit()
				if seated:
					sat=true
					sit()
	print("WALK ",cars[i]," steps=",walked," sit/stand=",sat," curtains=",levels[cars[i]+"_near"].find_children("动_窗帘*","MeshInstance3D",true,false).size())
	return sat

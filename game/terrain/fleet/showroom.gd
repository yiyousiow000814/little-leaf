extends Node3D
## View the same meshes, plate script, LOD and finishes used in the world.
var fleet=preload("res://terrain/fleet/road.gd").new()
var codes=[]
var index=0
var camera=Camera3D.new()
var title=Label.new()
var sun=DirectionalLight3D.new()
var car:MeshInstance3D
var onboard=0
var yaw=.92
var pitch=.26
var zoom=1.
var lamps=Vector4.ZERO
var output=""
var night=false
var spin=0.
var rolling=false
var steer=0.
var phase=0.
var gate=0.
var open=false

func _process(delta):
	if not car or not output.is_empty():return
	var input=Input.get_axis("ui_up","ui_down")
	var old=steer
	steer=move_toward(steer,.19*input,delta*.8)
	var before=gate
	gate=move_toward(gate,1. if open else 0.,delta*1.1)
	if not rolling and old==steer and lamps.z==0. and before==gate:return
	if rolling:spin=fmod(spin-delta*2.9,TAU)
	phase=fmod(phase+delta,1.)
	drive()

func drive():
	var switches=lamps
	if phase>.5:switches.z=0.
	fleet.controls(car,spin,steer,switches,Vector2.ZERO,gate)


func _ready():
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("add2db")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("c7d5e1")
	env.ambient_light_energy=.78
	camera.environment=env
	camera.fov=34
	camera.near=.025
	add_child(camera)
	sun.shadow_enabled=true
	sun.light_angular_distance=.9
	var quality=preload("res://quality/access.gd").current()
	quality.sun(sun,36.)
	sun.light_color=Color("fff0d8")
	sun.rotation_degrees=Vector3(-47,33,0)
	add_child(sun)
	var ground=MeshInstance3D.new()
	ground.mesh=PlaneMesh.new()
	ground.mesh.size=Vector2(350,350)
	var matte=StandardMaterial3D.new()
	matte.albedo_color=Color("a8b8b9")
	matte.roughness=1.
	ground.material_override=matte
	add_child(ground)
	title.position=Vector2(20,16)
	title.add_theme_font_size_override("font_size",21)
	title.add_theme_constant_override("outline_size",5)
	add_child(title)
	for family in ["car","b","g","a","f","p"]:
		for code in fleet.records:
			if code.begins_with(family+"_"):codes.append(code)
	if "--terrain-tyres" in OS.get_cmdline_user_args():
		codes=["b_sha","b_dun","b_pass","b_yan"]
	if "--buses" in OS.get_cmdline_user_args():
		codes=codes.filter(func(k):return k.begins_with("b_"))
	night="--night" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--fleet-out="):output=arg.trim_prefix("--fleet-out=")
		if arg.begins_with("--model="):
			var requested=arg.trim_prefix("--model=")
			if requested in codes:
				index=codes.find(requested)
				if "--single" in OS.get_cmdline_user_args():
					codes=[requested]
					index=0
	quality.screen(get_viewport())
	title.visible=output.is_empty()
	select(index)
	get_viewport().size_changed.connect(orbit)
	if not output.is_empty():
		DirAccess.make_dir_recursive_absolute(output)
		var test_motion="--motion" in OS.get_cmdline_user_args()
		if test_motion:
			steer=.18
			spin=1.25
			lamps=Vector4(1.,1.,0.,1.)
			pitch=.14
			yaw=-.78
		for i in codes.size():
			select(i)
			if car.has_meta("passenger_seats"):
				if "--aisle" in OS.get_cmdline_user_args():onboard=1
				if "--detail" in OS.get_cmdline_user_args():onboard=2
				if "--front-tyres" in OS.get_cmdline_user_args():onboard=4
				if "--rear-tyres" in OS.get_cmdline_user_args():onboard=5
				orbit()
			for frame in 4:await RenderingServer.frame_post_draw
			var image=get_viewport().get_texture().get_image()
			var error=image.save_jpg(output.path_join(codes[i]+".jpg"),.96)
			if error!=OK:
				get_tree().quit(1)
				return
		print("FLEET PHOTOS ",codes.size())
		get_tree().quit()

func select(next:int):
	onboard=0
	if car:
		remove_child(car)
		car.queue_free()
	index=posmod(next,codes.size())
	var code=codes[index]
	open=code.begins_with("b_") and "--open" in OS.get_cmdline_user_args()
	gate=1. if open else 0.
	car=fleet.mount(self,code,Transform3D.IDENTITY,index+1)
	update_lights()
	orbit()

func orbit():
	var bounds=car.get_aabb()
	if onboard>=4:
		var data=fleet.records[codes[index]]
		var axle=data.axles[-1 if onboard==4 else 0]
		var at=Vector3(data.dimensions[0]*.422,axle[1]+.078,axle[2])
		camera.fov=36.
		var offset=Vector3(1.14,.022,1.46) if onboard==4 else Vector3(1.52,.034,-1.09)
		camera.look_at_from_position(at+offset,at)
		return
	if onboard>0:
		camera.fov=73.
		if onboard==1:
			camera.look_at_from_position(Vector3(0.,1.75,bounds.end.z-.607),Vector3(0.,1.59,-2.56))
		elif onboard==2:
			camera.look_at_from_position(Vector3(-.48,1.655,-.258),Vector3(.719,1.415,1.252))
		else:
			camera.look_at_from_position(Vector3(.15,1.72,0.),Vector3(0.,1.24,bounds.position.z))
		return
	camera.fov=34.
	var point=bounds.get_center()
	var view=Vector3(sin(yaw)*cos(pitch),sin(pitch),-cos(yaw)*cos(pitch))
	var distance=0.
	var right=Vector3.UP.cross(view).normalized()
	var up=view.cross(right)
	var extent=tan(deg_to_rad(camera.fov*.5))*.89
	var frame=get_viewport().get_visible_rect().size
	for i in 8:
		var corner=bounds.get_endpoint(i)-point
		var half=maxf(absf(corner.dot(up)),absf(corner.dot(right))*frame.y/frame.x)
		distance=maxf(distance,half/extent+corner.dot(view))
	camera.position=point+view*distance*zoom
	camera.look_at(point)

func update_lights():
	fleet.daylight(.08 if night else 1.)
	sun.light_energy=.075 if night else 1.
	camera.environment.ambient_light_energy=.11 if night else .78
	camera.environment.background_color=Color("27314a" if night else "add2db")
	drive()
	title.text="%03d / %d   %s    ← →   |   1–4 lights   N night   W spin   ↑ ↓ steer   R reset"%[index+1,codes.size(),codes[index]]

	if codes[index].begins_with("b_"):
		title.text+="   D doors   V inside   T tyres   "+("AUTO" if car.get_meta("automatic") else "DRIVER")
		if codes[index]=="b_feng":title.text+="   B passenger"

func _unhandled_input(event):
	if not output.is_empty():return
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		yaw-=event.relative.x*.008
		pitch=clampf(pitch+event.relative.y*.008,.035,1.48)
		orbit()
	if event is InputEventMouseButton and event.pressed:
		if event.button_index==MOUSE_BUTTON_WHEEL_UP:zoom=maxf(.23,zoom*.9)
		if event.button_index==MOUSE_BUTTON_WHEEL_DOWN:zoom=minf(6.,zoom*1.11)
		orbit()
	if event is InputEventKey and event.pressed:
		match event.keycode:
			KEY_T:
				if car.has_meta("passenger_seats"):
					onboard=5 if onboard==4 else (0 if onboard==5 else 4)
					orbit()
			KEY_V:
				if car.has_meta("passenger_seats"):
					onboard=(onboard+1)%4
					orbit()
			KEY_B:
				if codes[index]=="b_feng":
					var rider=car.get_node_or_null("Passenger")
					if rider:rider.queue_free()
					else:
						rider=preload("res://terrain/fleet/passenger_preview.gd").new()
						rider.name="Passenger"
						rider.place(car)
			KEY_D:
				if codes[index].begins_with("b_") and not rolling:open=not open
			KEY_W:
				if not open and gate==0.:rolling=not rolling
			KEY_RIGHT:select(index+1)
			KEY_LEFT:select(index-1)
			KEY_R:
				onboard=0
				zoom=1.
				spin=0.
				rolling=false
				drive()
				yaw=.92
				pitch=.26
				orbit()
			KEY_N:
				night=not night
				update_lights()
			KEY_1,KEY_2,KEY_3,KEY_4:
				var j=event.keycode-KEY_1
				lamps[j]=1.-lamps[j]
				update_lights()

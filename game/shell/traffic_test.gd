extends "res://shell/island.gd"
# Deterministic 30 Hz steering test in the playable island, without baked-in parked shadows.
func lighting_file():
	return "res://shell/drive_light.bin"

const Driver = preload("res://traffic/left_traffic.gd")
var garage={}
var misses=0

func equip(k,model):
	var car=get_node("Car_"+k)
	var arrays=car.mesh.surface_get_arrays(0)
	var uv=PackedVector2Array()
	uv.resize(arrays[Mesh.ARRAY_VERTEX].size())
	var hubs=PackedVector3Array()
	for wheel in model.wheels:
		hubs.append(Vector3(wheel[0][0],wheel[0][1],wheel[0][2]))
		for span in wheel[1]:
			for n in range(span[0],span[1]):
				uv[n]=Vector2(hubs.size(),0.)
	arrays[Mesh.ARRAY_TEX_UV]=uv
	car.mesh=ArrayMesh.new()
	car.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	car.material_override=car.material_override.duplicate()
	car.material_override.set_shader_parameter("driven",true)
	car.material_override.set_shader_parameter("pivots",hubs)
	garage[k]={"car":car,"rest":car.transform,"hubs":hubs,"spec":model}

func step_car(d,cmd,lane_pose=null):
	var ds=cmd[0]/30.
	var p=d.pose
	var curve=Driver.advance(p,ds,cmd[1],d.spec.B)
	if lane_pose!=null:
		p=lane_pose
		d.pose=p
	var h=[]
	var orient=Vector3(cos(p[2]),0,sin(p[2]))
	var side=Vector3(-orient.z,0,orient.x)
	var pt=Vector3(p[0],0,p[1])-orient*d.spec.rear
	var space=get_world_3d().direct_space_state
	var spin=PackedVector4Array()
	for j in 4:
		var w=d.hubs[j]
		var contact=pt+orient*w.x+side*w.z
		var ray=PhysicsRayQueryParameters3D.create(contact+Vector3.UP*10.,contact+Vector3.DOWN,4)
		ray.hit_back_faces=true
		var hit=space.intersect_ray(ray)
		if hit.is_empty():
			misses+=1
			h.append(0.)
		else:h.append(hit.position.y)
		var a=1.-curve*w.z
		var b=curve*d.spec.B if w.x>0 else 0.
		d.spin[j]=fposmod(d.spin[j]-ds*sqrt(a*a+b*b)/d.spec.r,TAU)
		spin.append(Vector4(d.spin[j],atan2(b,a),0,0))
	var pitch=(h[2]+h[3]-h[0]-h[1])/(2.*d.spec.B)
	var bank=(h[1]+h[3]-h[0]-h[2])/(4.*d.hubs[1].z)
	orient.y=pitch
	side.y=bank
	orient=orient.normalized()
	var up=side.cross(orient).normalized()
	side=orient.cross(up)
	pt.y=(h[0]+h[1]+h[2]+h[3])*.25+pitch*(-d.spec.rear-d.spec.B*.5)+.004
	var travel=0.
	for j in 4:
		var w=d.hubs[j]
		var lift=(h[j]+w.y-pt.y-orient.y*w.x-side.y*w.z)/up.y-w.y
		spin[j].z=lift
		travel=maxf(travel,absf(lift))
	d.car.transform=Transform3D(Basis(orient,up,side),pt)
	d.car.material_override.set_shader_parameter("wheel_pose",spin)
	var rear=d.car.position+Vector3(cos(p[2]),0,sin(p[2]))*d.spec.rear
	d.trace.append([rear.x,rear.z,atan2(d.car.basis.x.z,d.car.basis.x.x),pt.y,pitch,bank,travel]+h)

# Opening this scene normally runs two live lane followers through the west
# bend. The film harness below additionally exercises the other junctions,
# parking and suspension with reproducible speed and steering inputs.
func _ready():
	super._ready()
	var args = OS.get_cmdline_user_args()
	if not args.has("--film") and not args.has("--scout"):
		set_process(false)
		drive_live.call_deferred()

func drive_live():
	add_tyre_ground()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var driver = Driver.new()
	driver.load_map()
	var fleet = JSON.parse_string(FileAccess.get_file_as_string("res://traffic/fleet.json"))
	var paths = {}
	for k in ["Honey","Cherry"]:
		equip(k,fleet[k])
		paths[k] = driver.track("R09", k=="Cherry")
	var clock := 0.0
	var check := OS.get_cmdline_user_args().has("--live-test")
	while is_inside_tree():
		for k in paths:
			var d = garage[k]
			var road = paths[k]
			var start = 41.5 if k=="Honey" else 282.0
			var point = road.sample_baked(start)
			d.pose = [point.x,point.y,(road.sample_baked(start+.2)-point).angle()]
			d.spin = [0.,0.,0.,0.]
			d.trace = []
			d.speed = 4.0
		cam.near=.085
		cam.position=Vector3(5713,33,15914)
		cam.look_at(Vector3(5715,6,15905))
		cam.fov=57.
		update_lod(true)
		for tick in 660:
			await get_tree().physics_frame
			clock += 1./60.
			if tick%2:continue
			var distance = Vector2(garage.Honey.pose[0],garage.Honey.pose[1]).distance_to(Vector2(garage.Cherry.pose[0],garage.Cherry.pose[1]))
			for k in paths:
				var d = garage[k]
				var road = paths[k]
				var s = road.get_closest_offset(Vector2(d.pose[0],d.pose[1]))
				var heading = Driver.steering(d.pose,road.sample_baked(s+1.45),d.spec.B)
				var cruise = 3.05 if distance < 9. else 4.1
				d.speed = Driver.approach(d.speed,cruise,road.get_baked_length()-s,1./30.)
				step_car(d,[d.speed,heading])
			weather(clock)
		if check:
			var file = FileAccess.open(OS.get_environment("CAFE_OUT")+"/live.json",FileAccess.WRITE)
			file.store_string(JSON.stringify({"misses":misses,"traces": [{"Cherry":garage.Cherry.trace,"Honey":garage.Honey.trace}]},"",true,true))
			file.close()
			get_tree().quit()
			return

func add_tyre_ground():
	# Separate tyre layer uses the rendered paving. The walker's collision mesh
	# includes the original stationary vehicle bodies even after they move.
	for node in get_children():
		if node is MeshInstance3D and (node.name.get_slice("_",0) in ["Lane","Walk","Trim","Sill"] or node.name.begins_with("Drive") or node.name.begins_with("Setts")):
			var ground_body=StaticBody3D.new()
			ground_body.collision_layer=4
			var surface=CollisionShape3D.new()
			surface.shape=node.mesh.create_trimesh_shape()
			surface.shape.backface_collision=true
			ground_body.add_child(surface)
			add_child(ground_body)

func capture(scout):
	add_tyre_ground()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var folder=OS.get_environment("CAFE_OUT")+"/"
	var data=JSON.parse_string(FileAccess.get_file_as_string(folder+"inputs.json"))
	var frames=0
	var shots=0
	var audit=[]
	var detail=OS.get_cmdline_user_args().has("--flag-only")
	var fixed_camera=OS.get_cmdline_user_args().has("--fixed-camera")
	if detail:
		data.scenes=[]
		frames=3548
		shots=frames
	else:
		for k in data.fleet:equip(k,data.fleet[k])
	for scene in data.scenes:
		var report={}
		var total=0
		for k in scene.actors:
			var d=garage[k]
			d.pose=scene.actors[k].start.duplicate()
			d.spin=[0.,0.,0.,0.]
			d.trace=[]
			report[k]=d.trace
			total=scene.actors[k].cmd.size()+1
		var a=scene.camera[0]
		var b=scene.camera[1]
		cam.near=.085
		cam.fov=scene.camera[2]
		cam.position=Vector3(a[0],a[1],a[2])
		cam.look_at(Vector3(b[0],b[1],b[2]))
		update_lod(true)
		for n in total:
			for k in scene.actors:
				step_car(garage[k],[0.,0.] if n==0 else scene.actors[k].cmd[n-1])
			var base=Vector3(b[0],b[1],b[2])
			var eye=Vector3(a[0],a[1],a[2])
			var focal=base
			var phase=float(n)/(total-1)
			if fixed_camera:
				cam.position=eye
			elif data.get("district",false) and scene.actors.size()<3:
				var focus=garage[scene.actors.keys()[0]].car.position+Vector3.UP*.6
				var weight=.43 if scene.actors.size()==1 else .08
				focal=base.lerp(focus,weight)
				cam.position=eye+focal-base
				if scene.actors.size()==2:cam.position.y+=2.15
			elif scene.actors.size()==1:
				var car=garage[scene.actors.keys()[0]].car
				focal=base.lerp(car.position+Vector3.UP*.57,.80)
				cam.position=eye.lerp(focal,.20)+.51*(focal-base)
				if scene.actors.has("Pearl"):
					cam.position=focal+Vector3(-3.,11.,2.8)
				cam.fov=50.
			else:
				var focus=garage["Honey"].car.position
				var pass_by=smoothstep(.06,.29,phase)*(1.-smoothstep(.32,.54,phase))
				var circle=smoothstep(.38,.60,phase)
				focal=base+Vector3(-3.+pass_by*8.-circle*3.,0,0)
				focal=focal.lerp(focus+Vector3.UP*.55,circle*.79)
				cam.position=focal+Vector3(-5.,22.,10.).lerp(Vector3(-3.,14.,-.55),circle)+Vector3(4.,-9.,4.)*pass_by
				cam.fov=48.
			cam.look_at(focal)
			if not scout or n%64==0 or n==total-1:
				weather(frames/30.)
				if n==0:await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var shot=get_viewport().get_texture().get_image()
				if shot.save_jpg(folder+("s%05d.jpg" if scout else "f%05d.jpg")%shots,.957)!=OK:
					get_tree().quit(1)
					return
				shots+=1
			frames+=1
		audit.append(report)
		print("Test ",scene.actors.keys()," ",frames," ",shots)
		for k in scene.actors:
			var d=garage[k]
			d.car.transform=d.rest
			d.car.material_override.set_shader_parameter("wheel_pose",PackedVector4Array([Vector4.ZERO,Vector4.ZERO,Vector4.ZERO,Vector4.ZERO]))
	if not scout and not fixed_camera and not data.get("district",false):
		# The final shot is a separate storefront detail, outside the drive log.
		var from=Vector3(5867.83,10.1,15882.06)
		var to=Vector3(5869.87,11.30,15890.67)
		for n in 150:
			var u=smoothstep(0.,149.,n)
			cam.position=from.lerp(Vector3(5868.90,11.2,15884.65),u)
			cam.look_at(to.lerp(Vector3(5869.74,12.4,15890.30),u))
			cam.fov=lerpf(39.,31.,u)
			weather((frames+n)/30.)
			if n==0:update_lod(true)
			await RenderingServer.frame_post_draw
			if get_viewport().get_texture().get_image().save_jpg(folder+"f%05d.jpg"%(shots+n),.955)!=OK:
				get_tree().quit(1)
				return
	if detail:
		get_tree().quit()
		return
	var log_file=FileAccess.open(folder+"actual.json",FileAccess.WRITE)
	log_file.store_string(JSON.stringify({"misses":misses,"traces":audit},"",true,true))
	log_file.close()
	print("Frames ",frames," failed contacts ",misses)
	get_tree().quit()

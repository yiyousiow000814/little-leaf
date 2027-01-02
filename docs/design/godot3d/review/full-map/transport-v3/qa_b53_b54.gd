extends SceneTree
# UNEXECUTED QA FIXTURE: native Editor import was killed by shared cloud resource pressure.
# Run only against the exact isolated review game; verify import first. No production acceptance.
# Source-only headless test. No camera images, no FPS or full-world claim.
const ROOT = "res://terrain/leafcar/"
const LABELS = {"feng":"枫叶红","he":"鹤羽白"}
const COUNTS = {"feng":[267125,39982,9694],"he":[285983,39999,9699]}
const LEVELS = ["近","中","远"]
var bad := 0
var checks := 0

func _initialize():
	call_deferred("run")

func need(ok: bool, message: String):
	checks += 1
	if not ok:
		bad += 1
		print("FAIL ",message)

func faces(c:Dictionary) -> int:
	var n := 0
	for node in c["件"].values():
		for s in node.mesh.get_surface_count():
			var a:Array = node.mesh.surface_get_arrays(s)
			n += a[Mesh.ARRAY_INDEX].size()/3 if a[Mesh.ARRAY_INDEX] != null and a[Mesh.ARRAY_INDEX].size() > 0 else a[Mesh.ARRAY_VERTEX].size()/3
	return n

func inspect_collision(rootnode:Node3D) -> Array:
	var bodies = rootnode.find_children("*","AnimatableBody3D",true,false)
	var shapes = rootnode.find_children("*","CollisionShape3D",true,false)
	for b in bodies:
		b.collision_layer = 16
		b.collision_mask = 0
	return [bodies,shapes]

func run():
	var stage := Node3D.new()
	root.add_child(stage)
	var selected = Array(OS.get_cmdline_user_args())
	if selected.is_empty(): selected = ["feng","he"]
	for region in selected:
		need(COUNTS.has(region),"unknown region")
		var asm = load(ROOT+region+"/装车.gd")
		for lv in LEVELS:
			var path=ROOT+region+"/车_"+lv+".glb"
			need(ResourceLoader.exists(path) and load(path) is PackedScene,region+" native imported "+lv)
		for t in 3:
			var n := Node3D.new()
			stage.add_child(n)
			var c:Dictionary = asm.build(n,ROOT+region,LEVELS[t],LABELS[region])
			var count := faces(c)
			need(count == COUNTS[region][t],region + " " + LEVELS[t] + " face count")
			need(c["件"].size() == (12 if t == 2 else 13),region+" parts")
			asm.碰撞(c)
			var coll = inspect_collision(n)
			need(coll[0].size()==4 and coll[1].size()==18,region+" collision count")
			var j:Dictionary=c["数"]
			for label in j["颜色"]:
				asm.换颜色(c,label)
				need(c["色"].size()==8,region+" palette")
			asm.换颜色(c,LABELS[region])
			for side in ["左","右"]:
				var door:Node3D=c["件"]["门_"+side]
				var body:AnimatableBody3D=door.find_children("*","AnimatableBody3D",true,false)[0]
				var shape:CollisionShape3D=body.get_child(0)
				asm.开门(c,side,0.)
				await physics_frame
				await physics_frame
				var c0:=shape.global_position
				var signvalue:=1. if side=="右" else -1.
				var ray=PhysicsRayQueryParameters3D.create(c0+Vector3(signvalue*.15,0,0),c0-Vector3(signvalue*.15,0,0),16)
				var hit0=n.get_world_3d().direct_space_state.intersect_ray(ray)
				need(hit0.get("collider")==body,region+" closed door ray "+side)
				asm.开门(c,side,60.)
				await physics_frame
				await physics_frame
				var c1:=shape.global_position
				need(absf(door.rotation_degrees.y-signvalue*60.)<.001 and c1.distance_to(c0)>.1,region+" door transform "+side)
				var hit1=n.get_world_3d().direct_space_state.intersect_ray(ray)
				var opened_clear=hit1.get("collider")!=body
				need(opened_clear,region+" open door old centre ray "+side)
				asm.降玻璃(c,side,1.)
				var glass:Node3D=c["件"]["玻璃_门_"+side]
				need(glass.position.distance_to(asm.v3(j["玻璃降"][side]))<.0001,region+" window drop")
				asm.降玻璃(c,side,0.)
				asm.开门(c,side,0.)
				var seat:Node3D=c["件"]["座_"+side]
				asm.滑座椅(c,side,0.)
				var s0:=seat.position
				var boxdata:Array=j["碰撞"]["车身"][10 if side=="左" else 11]
				var seatbox:CollisionShape3D
				for shape_candidate in coll[1]:
					if shape_candidate.position.distance_to(asm.v3(boxdata[0]))<.0001 and shape_candidate.shape is BoxShape3D and shape_candidate.shape.size.distance_to(asm.v3(boxdata[1]))<.0001:
						seatbox=shape_candidate
				need(is_instance_valid(seatbox),region+" original seat box")
				var before_box:=seatbox.global_position
				var sit:Vector3=asm.v3(j["点"]["副驾座" if side=="左" else "驾驶座"])
				await physics_frame
				await physics_frame
				var down=PhysicsRayQueryParameters3D.create(n.to_global(sit+Vector3.UP*.2),n.to_global(sit-Vector3.UP*.2),16)
				var before_hit=n.get_world_3d().direct_space_state.intersect_ray(down)
				var before_seat:bool=false
				if before_hit.get("collider")==seatbox.get_parent():
					var bo=before_hit.collider
					before_seat=bo.shape_owner_get_owner(bo.shape_find_owner(before_hit.shape))==seatbox
				need(before_seat,region+" seat point ray original "+side)
				asm.滑座椅(c,side,.15)
				need(absf(seat.position.z-s0.z+.15)<.0001,region+" slide seat")
				await physics_frame
				await physics_frame
				down.from=n.to_global(sit+Vector3(0,.2,-.15));down.to=n.to_global(sit+Vector3(0,-.2,-.15))
				var after_hit=n.get_world_3d().direct_space_state.intersect_ray(down)
				var after_seat:bool=false
				if after_hit.get("collider")==seatbox.get_parent():
					var bo=after_hit.collider
					after_seat=bo.shape_owner_get_owner(bo.shape_find_owner(after_hit.shape))==seatbox
				need(after_seat,region+" seat point ray slid "+side)
				print("SEAT ",region," ",LEVELS[t]," ",side," slide_visual_m=",absf(seat.position.z-s0.z)," authored_box_shift_m=",seatbox.global_position.distance_to(before_box)," original_and_slid_center_hits=",before_seat and after_seat)
				asm.滑座椅(c,side,0.)
				print("DOOR ",region," ",LEVELS[t]," ",side," closed_hit=",hit0.get("collider")==body," open_clear=",opened_clear," displacement=",c1.distance_to(c0))
			for angle in [-32.,32.]:
				asm.转向(c,angle)
				for k in ["轮_前左","轮_前右"]:
					need(absf(c["件"][k].rotation_degrees.y-angle)<.001,region+" steer")
			asm.转向(c,0.)
			asm.灯(c,1.,1.,1.,1.)
			asm.灯(c,0.,0.,0.,0.)
			need(c["材质"].size()==c["件"].size(),region+" material assignments")
			# Author seat boxes are body children, not attached to sliding mesh.
			print("SOURCE ",region," ",LEVELS[t]," triangles=",count," parts=",c["件"].size()," bodies=",coll[0].size()," boxes=",coll[1].size()," palettes=",j["颜色"].size())
			n.queue_free()
			await process_frame
			await physics_frame
	# Test actual leaf_six wrapper with exact candidate registration for B53+B55.
	var wrapper=load("res://terrain/leafcar/leaf_six.gd")
	var driver=load("res://terrain/leafcar/driver.gd")
	var dims:Dictionary=driver.get_script_constant_map()["SIZES"]
	var fleet=load("res://terrain/fleet/road.gd").new()
	var wanted_kits={"car_yuan":"yuan","car_xing":"xing","car_dou":"v2","car_dun":"dun","car_jiu":"jiu","car_feng":"feng","car_he":"he"}
	need(fleet.get_script().get_script_constant_map()["FINISHED"]==wanted_kits,"7 exact finished mappings")
	need(wrapper.get_script_constant_map()["KITS"].size()==7,"7 preserved/new kit registrations")
	var camera:=Camera3D.new()
	stage.add_child(camera)
	camera.current=true
	for region in ["feng","he"]:
		if not region in selected: continue
		need(dims.has(region),region+" registered driver dimensions")
		camera.position=Vector3(0,0,5)
		var c=fleet.park(stage,["car_"+region,Transform3D.IDENTITY,5208,Color.TRANSPARENT],null)
		need(c is Node3D and c.get_script()==wrapper and c.origin_kit==region and c.get_meta("fleet_model")=="car_"+region,region+" actual Road.park routing")
		c.set_process(false)
		var wanted:Vector4=Vector4(1.85,1.62,3.93,1.00) if region=="feng" else Vector4(1.92,1.46,4.57,1.09)
		need(dims[region].is_equal_approx(wanted),region+" driver dims")
		need(c.target_level()==1,region+" parked mid")
		var palette=c.palette
		camera.position=Vector3(0,0,39.99)
		need(c.target_level()==1,region+" <40m middle")
		camera.position=Vector3(0,0,40)
		need(c.target_level()==2,region+" 40m far boundary")
		camera.position=Vector3(0,0,41)
		need(c.target_level()==2,region+" far")
		c.goal.y=1.
		need(c.target_level()==0,region+" pending door near at 41m")
		c.goal.y=0.
		c.occupied=true
		need(c.target_level()==0,region+" occupied near")
		for t in [1,2,0,1]:
			c.set_lod(t)
			var coll=inspect_collision(c)
			need(coll[0].size()==4 and coll[1].size()==18,region+" LOD owns only 18 boxes")
			need(c.origin_kit==region and c.palette==palette,region+" LOD origin and palette")
			print("WRAPPER ",region," lod=",t," faces=",faces(c.kit)," bodies=",coll[0].size()," boxes=",coll[1].size()," origin=",c.origin_kit)
			await process_frame
		c.queue_free()
		await process_frame
		await physics_frame
	await isolated_driver_checks(fleet,driver)
	print("HEADLESS_SOURCE_CHECKS=",checks," FAILURES=",bad)
	quit(bad)

# Real driver lifecycle on a flat isolated fixture. The full-world camera and
# terrain are deliberately NOT mocked as passing production acceptance.
class TestWalk extends RefCounted:
	const WALLS=1 | 8 | 16
	var enabled=true
	var sitting=null
	var holding=null
	var cast=PhysicsRayQueryParameters3D.new()
	var probe=PhysicsShapeQueryParameters3D.new()
	var foot=Vector3.ZERO
	var remainder=Vector3.ZERO
	var motion=Vector3.ZERO
	var spawn_retry=0.
	const EYE=1.65
	func refresh():pass
	func update_seat_hint(_flag):pass
	func ground(_at):return 0.
	func barrier(_at):return false
class TestWorld extends Node3D:
	var walk=TestWalk.new()
	var cam=Camera3D.new()
	func height_at(_x,_z):return 0.
	func update_lod():pass

func isolated_driver_checks(fleet,driver):
	var world=TestWorld.new()
	root.add_child(world)
	world.add_child(world.cam)
	world.cam.current=true
	world.cam.position=Vector3(0,2.,5.)
	var ground=StaticBody3D.new()
	ground.collision_layer=1
	var shape=CollisionShape3D.new()
	var box=BoxShape3D.new()
	box.size=Vector3(60,.2,60)
	shape.shape=box;ground.position.y=-.1;ground.add_child(shape);world.add_child(ground)
	await physics_frame
	await physics_frame
	for region in ["feng","he"]:
		world.cam.position=Vector3(0,2.,5.)
		var car=fleet.park(world,["car_"+region,Transform3D.IDENTITY,5208,Color.TRANSPARENT],null)
		car.set_process(false)
		var drv=driver.new(world)
		world.walk.foot=drv.stand(car)
		await physics_frame
		await physics_frame
		need(drv.nearby()==car,region+" actual driver nearby")
		drv.action()
		need(drv.phase==1 and car.occupied and car.tier==0 and car.goal.y==1. and drv.ignored.size()==4,region+" actual driver board accepted")
		car._process(1.)
		await physics_frame
		await physics_frame
		drv.tick(.04,Vector3.ZERO,false)
		need(drv.phase==2 and car.goal.y==0.,region+" actual door open -> shut")
		car._process(1.)
		await physics_frame
		await physics_frame
		drv.tick(.04,Vector3.ZERO,false)
		need(drv.phase==3,region+" actual door shut -> road")
		var before=car.global_position
		var result=drv.roll(.8)
		need(result and absf(car.global_position.distance_to(before)-.8)<.002 and absf(car.position.y)<.002,region+" actual flat-road 0.8m roll")
		drv.turn=deg_to_rad(15.)
		var rolled=drv.roll(.3)
		need(rolled and drv.distance>=1.09,region+" actual flat-road steering roll")
		drv.speed=0.;drv.action()
		need(drv.phase==4 and car.goal.y==1.,region+" actual alight action")
		car._process(1.);await physics_frame;await physics_frame
		drv.tick(.04,Vector3.ZERO,false)
		need(drv.phase==5 and car.goal.y==0.,region+" actual alight -> close")
		car._process(1.);await physics_frame;await physics_frame
		drv.tick(.04,Vector3.ZERO,false)
		need(drv.phase==0 and not car.occupied and drv.car==null,region+" actual driver return to foot")
		print("DRIVER_FIXTURE ",region," rolled=",result and rolled," distance=",drv.distance," exited=",drv.phase==0)
		car.queue_free()
		await process_frame
		await physics_frame
	world.queue_free()
	await process_frame

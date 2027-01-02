extends SceneTree
const EYES={
	"harbor":[Vector3(16315,30,5734),Vector3(16276,14,5704)],
	"mouth":[Vector3(16311,7,5688),Vector3(16275,10,5675)],
	"aurora":[Vector3(9693,31,1058),Vector3(9691,23,1098)],
	"inlet":[Vector3(9691,4,1061),Vector3(9681,10,1096)],
	"rail":[Vector3(9675,58,1117),Vector3(9687,52,1106)]
}
var world
func _initialize():run.call_deferred()
func run():
	var output=OS.get_environment("CAFE_OUT")
	var headless=DisplayServer.get_name()=="headless"
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.075
	world.cam.fov=60.
	world.sky.rate=0.
	world.sky.hour=14.
	var cliffs=world.get_node("cliffs")
	var places=world.get_node("places")
	for id in EYES:
		var view=EYES[id]
		world.cam.look_at_from_position(view[0],view[1])
		world.update_lod(true)
		for j in range(320):
			world.atmosphere(.015*j)
			world.update_lod()
			await process_frame
			if headless and j>=2:break
			if j%10==9:
				places.focus(view[0])
				if j>=29 and places.active.size()>=places.wanted.size():break
		await physics_frame
		await physics_frame
		print(id," ",cliffs.active.keys()," ",world.height_at(view[0].x,view[0].z))
		for key in cliffs.active:
			for c in cliffs.active[key].get_children():
				print(c.get_class()," ",c.mesh.surface_get_array_len(0)/3," ",c.get_child_count())
		if id in ["mouth","inlet"]:
			var bank=cliffs.active["oyster" if id=="mouth" else "aurora"]
			var ray=PhysicsRayQueryParameters3D.create(view[0],view[0]+(view[1]-view[0]).normalized()*80.,8)
			ray.hit_back_faces=true
			var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
			if not hit or hit.collider!=bank.get_child(0).get_child(0):
				push_error("Cliff face missing "+id)
				quit(1)
				return
			print("rockHit=",hit.position," normal=",hit.normal)
		if id=="rail":
			var file=FileAccess.open(get_script().resource_path.get_base_dir()+"/guards.csv",FileAccess.READ)
			file.get_csv_line()
			var space=world.get_world_3d().direct_space_state
			var guard=cliffs.active.aurora.get_child(1).get_child(0)
			var count=0
			var delta=0.
			while not file.eof_reached():
				var r=file.get_csv_line()
				if r.size()!=6:continue
				var p=Vector3(float(r[1]),float(r[2]),float(r[3]))
				var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*3.,p-Vector3.UP*4.,8)
				ray.exclude=[guard.get_rid()]
				ray.hit_back_faces=true
				var hit=space.intersect_ray(ray)
				var h=world.height_at(p.x,p.z)
				if hit:h=max(h,hit.position.y)
				var barrier=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.9+Vector3.BACK*.23,p+Vector3.UP*.9+Vector3.FORWARD*.23,8)
				var test=space.intersect_ray(barrier)
				if test and test.collider==guard:count+=1
				delta=max(delta,abs(p.y-h))
			print("guardHits=",count," maxPostDelta=",delta)
			if count!=15 or delta>.055:
				push_error("Guard verification failed")
				quit(1)
				return
		if not headless:
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(output+"/"+id+".jpg",.95)
	world.queue_free()
	for i in 6:await process_frame
	quit()

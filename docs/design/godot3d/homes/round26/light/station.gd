extends SceneTree
const STATION := [[8983.4,7090.5],[8965.5,7093.6],[8946.5,7095.7],[8927.6,7098.0],[8908.7,7100.3],[8889.7,7103.2],[8852.1,7109.5],[8833.4,7112.4],[8840.7,7111.1],[8936.1,7117.1]]
func _initialize():call_deferred("run")
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var lamps=world.sky.world_lamps
	if not lamps:
		push_error("Missing city lights")
		quit(1)
		return
	print("Street fixtures=",lamps.points.size()," pool=",lamps.pool.size()," separate sources=",world.sky.lights.size())
	var ok: bool = lamps.pool.size()==12
	for pos in STATION:
		var closest := []
		for i in lamps.points.size():
			var p: Vector3=lamps.points[i]
			if Vector2(p.x,p.z).distance_to(Vector2(pos[0],pos[1]))<.35:
				closest.append(i)
		if closest.size()!=1:
			push_error("Missing or double lamp at "+str(pos))
			ok=false
			continue
		var id: int = closest[0]
		world.cam.position=lamps.feet[id]+Vector3(2.,1.7,1.2)
		for entry in world.sky.lights:
			var p: Vector3=entry[0].global_position
			if Vector2(p.x,p.z).distance_to(Vector2(pos[0],pos[1]))<.35:
				push_error("Second source outside street pool")
				ok=false
		for t in [14.,18.8]:
			world.sky.hour=t
			world.sky.advance(0.)
			var n := 0
			var value := 0.
			for lamp in lamps.pool:
				if lamp.visible:
					n+=1
					if lamp.position.distance_to(lamps.points[id]-Vector3.UP*.37)<.01:value=lamp.light_energy
			if t==14.:
				ok=ok and n==0 and not lamps.dots.visible and lamps.visible_ground==0
			else:
				ok=ok and n<=12 and value>1. and lamps.nearby.has(id)
			print("lamp=",pos," hour=",t," energy=",snappedf(value,.001)," surrounding_beams=",n," ground=",lamps.visible_ground)
	world.queue_free()
	for i in 5:await process_frame
	print("Ten station locations verified=",ok)
	quit(0 if ok else 1)

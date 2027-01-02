extends SceneTree
## Probe the current shell layout in the island scene, not the legacy rectangular plans.
func _initialize():
	call_deferred("run")

func run():
	var island=load("res://shell/island.tscn").instantiate()
	root.add_child(island)
	island.set_process(false)
	island.set_physics_process(false)
	await physics_frame
	await physics_frame
	var output=FileAccess.open(OS.get_environment("CAFE_OUT").path_join("shell.jsonl"),FileAccess.WRITE)
	assert(island.pearl!=null)
	for record in island.pearl.records:
		var id=int(record.id)
		if id<=0:continue
		var pose=island.pearl.poses[id]
		var sill=pose[0]
		var outside=pose[2].normalized()
		var result=[str(int(record.map_id)),id,sill.x,sill.y,sill.z,record.name]
		for direction in [outside,-outside]:
			island.body.position=sill+direction*1.1+Vector3.UP*.11
			island.body.velocity=Vector3.ZERO
			await physics_frame
			var rise=0.
			var lateral=0.
			var unsupported=0
			for i in 78:
				var prev=island.body.position
				island.body.velocity=-direction*1.74+Vector3.DOWN*2.
				island.body.move_and_slide()
				rise=maxf(rise,island.body.position.y-prev.y)
				lateral=maxf(lateral,absf((island.body.position-sill).dot(pose[1])))
				if not island.body.is_on_floor():unsupported+=1
				await physics_frame
			var travel=1.1+(sill-island.body.position).dot(direction)
			result.append([travel,rise,lateral,unsupported])
		output.store_line(JSON.stringify(result))
		output.flush()
	output.close()
	island.free()
	quit()

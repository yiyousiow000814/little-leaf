extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	var doors=preload("res://terrain/elder/thresholds.gd").new()
	root.add_child(doors)
	var count:=0
	for id in doors.sites:
		var spec=doors.sites[id]
		var front:Vector3=spec[0]+Vector3.UP*1.51
		var step:=Vector3.BACK.rotated(Vector3.UP,spec[1])
		doors.follow(front-step*5.,1.,1.)
		var row=doors.live[id]
		assert(not row[2].disabled)
		for k in 120:
			var d:=float(k-60)/12.
			doors.follow(front+d*step,1./60.,1.)
			if absf(d)<.35:
				assert(row[2].disabled)
				for board in row[1]:
					var edge:float=absf(board.position.x)-absf(board.basis.x.x)*.075-.022
					assert(edge>.42)
		doors.follow(front+step*5.,1.,0.)
		assert(not row[2].disabled)
		count+=1
		if count%8==0:await process_frame
	doors.follow(Vector3.ZERO,.1,.5)
	await process_frame
	assert(doors.live.is_empty() and doors.get_child_count()==0)
	print("Thresholds: ",count," folded and closed, unloaded")
	doors.queue_free()
	quit()

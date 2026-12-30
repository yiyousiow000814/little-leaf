extends SceneTree
var world
func _initialize():
	go.call_deferred()
func go():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var eye:=Vector3(24820,21.45,7184)
	world.cam.position=eye
	world.update_lod(true)
	var p=world.get_node("places")
	for j in 320:
		await process_frame
		if j%10==9:
			p.focus(eye)
			if p.active.size()==p.wanted.size():break
	var w=world.walk
	w.enter(eye)
	w.refresh()
	for j in 4:await physics_frame
	print("entry ",w.foot," ",p.active.size(),"/",p.wanted.size())
	var count:=0
	for side in [1,-1]:
		for end in [11.9,20.5,28.9,37.5]:
			var start:=15.2 if end<25. else 31.3
			var edge:float=end+(.14 if end in [11.9,28.9] else -.14)
			var path:=[[0,-12],[0,-3],[8,-3],[8,6],[11,6],[11,12.25],[5.85,12.25],[5.85,10.75],[11,10.75],[35.2,10.75],
				[35.2,start+2.25],[29.45,start+2.25],[29.45,start+.75],[35.2,start+.75],[35.2,edge]]
			w.foot=Vector3(24820,19.25,7184)
			var good:=true
			var steps:=0
			var peak:=0.
			var boarding:=0.
			for direction in 2:
				if direction:path.reverse()
				for q in path:
					var target:=Vector3(24820+side*q[0],0,7196+q[1])
					var n:=ceili(((target-w.foot)*Vector3(1,0,1)).length()/.091)
					for j in n:
						if steps%32==0:
							world.cam.position=w.foot+Vector3.UP*1.51
							w.refresh()
							await physics_frame
						var step:Vector3=(target-w.foot)*Vector3(1,0,1)/(n-j)
						var y:float=w.foot.y
						if not w.advance(step):
							print("FAIL ",side," ",end," ",direction," ",w.foot," ground ",w.ground(w.foot+step)," target ",target)
							good=false
							break
						peak=maxf(peak,absf(w.foot.y-y))
						steps+=1
					if not good:break
				if not good:break
				if not direction:boarding=w.foot.y
			if good and absf(boarding-12.35)<.005 and absf(w.foot.y-19.25)<.005:
				count+=1
				print("MAPLE,",side,",",end,",",steps,",",snappedf(peak,.0001),",",snappedf(boarding,.001),",",snappedf(w.foot.y,.001))
	print("Maple station ",count,"/8 round trips")
	var deck_ok:=0
	w.foot=Vector3(24891.48,18.51,7208.5)
	w.refresh()
	await physics_frame
	w.foot.y=w.ground(w.foot)
	for j in range(1,301):
		if j%40==0:
			w.refresh()
			await physics_frame
		if not w.advance(Vector3(.0012,0.,.1)):
			print("deck failed ",j," ",w.foot)
			break
		deck_ok+=1
	print("East gallery ",deck_ok,"/300 ",w.foot)
	w.leave()
	world.queue_free()
	for j in 5:await process_frame
	quit(0 if count==8 and deck_ok==300 else 1)

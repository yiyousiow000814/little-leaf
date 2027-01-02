extends SceneTree
const ROUTES={
	"12183":[[-3.3,.81],[3.3,.81],[0.,.81],[0.,1.83],[0.,-1.01]],
	"12186":[[-2.65,.94],[.35,1.06],[3.65,1.1],[.25,1.08],[0.,1.41],[0.,-.95]],
	"2021":[[2.55,.475],[0.,.48],[0.,-1.17]],
	"12187":[[-1.20,3.32],[-1.20,.42],[0.,.42],[0.,-1.05]]
}
func _initialize():call_deferred("run")

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var walk=world.walk
	var cape=world.get_node("cape")
	var csv:=FileAccess.open(OS.get_environment("CAPE_OUT")+"/walk.csv",FileAccess.WRITE)
	csv.store_line("id,leg,to_x,to_z,frames,end_x,end_y,end_z,error_m,peak_step_m,door,gate")
	var failed=0
	var crossings=0
	var items:=FileAccess.open(OS.get_environment("CAPE_OUT")+"/items.csv",FileAccess.WRITE)
	items.store_line("id,part,x,y,z,local_left,local_right,local_back,local_front")
	for key in ROUTES:
		var row=cape.plans[key][0]
		var base:=Vector3(row[0],row[1],row[2])
		var r:=Vector3(cos(row[3]),0.,sin(row[3]))
		var out:=Vector3(-r.z,0.,r.x)
		var path:Array=ROUTES[key].duplicate()
		var start=base+out*path[0][1]+r*path[0][0]
		world.cam.look_at_from_position(start+Vector3.UP*1.5,start+Vector3.UP*1.5-out)
		walk.enter(start+Vector3.UP*1.51)
		for i in 115:await process_frame
		walk.refresh()
		await physics_frame
		await physics_frame
		for i in 12:walk.move(.06,Vector3.ZERO)
		var gate=world.get_node("crossings").find_child("CapeYard12187",true,false)
		if key=="12187":
			assert(gate!=null and gate.wings.size()==2)
			assert(absf((gate.global_position-base).dot(r)+1.20)<.002)
			print("gate ",gate.global_position)
			items.store_line("%s,gate,%.4f,%.4f,%.4f,,,,"%[key,gate.global_position.x,gate.global_position.y,gate.global_position.z])
		if cape.rooms.visible_yards.has(key+"_yard"):
			var yard=cape.rooms.visible_yards[key+"_yard"]
			for item in yard.get_children():
				if item is MeshInstance3D:
					var p:Vector3=item.global_position
					var b:AABB=item.transform*item.get_aabb()
					assert(item.get_instance_id() in walk.attached)
					if key=="12186" and item.get_index()==0:assert(absf(b.size.z-.50)<.001)
					items.store_line("%s,%d,%.4f,%.4f,%.4f,%.6f,%.6f,%.6f,%.6f"%[key,item.get_index(),p.x,p.y,p.z,b.position.x,b.end.x,b.position.z,b.end.z])
		print("start ",key," ",walk.foot)
		var return_path=path.duplicate()
		return_path.reverse()
		path.append_array(return_path.slice(1))
		for leg in range(1,path.size()):
			var to=path[leg]
			var target=base+out*to[1]+r*to[0]
			var frames:=0
			var step:=0.
			var err:=0.
			for i in 235:
				var delta:Vector3=target-walk.foot
				delta.y=0.
				err=delta.length()
				if err<.014 and walk.motion.length()<.1:break
				var prev:float=walk.foot.y
				var prev_z:float=(walk.foot-base).dot(out)
				walk.move(1./30.,(delta*4.5).limit_length(1.25))
				step=maxf(step,absf(walk.foot.y-prev))
				var curr_z:float=(walk.foot-base).dot(out)
				if prev_z*curr_z<0.:
					assert(cape.doors.gates[key][0][2]>.998)
					crossings+=1
				if key=="12187" and (prev_z-2.292)*(curr_z-2.292)<0.:
					assert(gate.amount>.998)
					assert(gate.wings[0].rotation.y< -1.56 and gate.wings[1].rotation.y>1.56)
					crossings+=1
				frames+=1
				await process_frame
			var at:Vector3=walk.foot
			csv.store_csv_line([key,str(leg),str(to[0]),str(to[1]),str(frames),"%.4f"%at.x,"%.4f"%at.y,"%.4f"%at.z,"%.4f"%err,"%.4f"%step,"%.3f"%cape.doors.gates[key][0][2],"%.3f"%gate.amount if key=="12187" else ""])
			if err>.025:
				print("FAIL ",key," ",leg," ",to," ",at, " ",Vector3((at-base).dot(r),at.y,(at-base).dot(out)))
				failed+=1
				break
		walk.leave()
	items.close()
	csv.close()
	print("open crossings=",crossings)
	assert(crossings==10)
	print("failed=",failed)
	world.queue_free()
	await process_frame
	quit(failed)

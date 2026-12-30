extends SceneTree
var bad:=0
func _initialize():run.call_deferred()

func point(site:Array,u:float,d:float,h:=0.) -> Vector3:
	var s:Array=site[3]
	var index:=clampi(s.bsearch(u)-1,0,s.size()-2)
	var row:=[]
	for j in [index,index+1]:
		var v:Array=site[1][j]
		var n:Array=site[2][j]
		row.append(Vector3(v[0]+n[0]*d,v[2]+h,v[1]+n[1]*d))
	return row[0].lerp(row[1],(u-s[index])/(s[index+1]-s[index]))

func move(world,goal:Vector3)->bool:
	var start:Vector3=world.walk.foot
	var n:=ceili(start.distance_to(goal)/.077)
	for j in range(1,n+1):
		var step:Vector3=start.lerp(goal,float(j)/n)-world.walk.foot
		step.y=0.
		if not world.walk.advance(step):
			print("Blocked at ",world.walk.foot," towards ",goal," height=",world.walk.ground(world.walk.foot+step))
			bad+=1
			return false
	return true

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/trainbridges/rescue.json"))
	var f:=FileAccess.open(OS.get_environment("RESCUE_QA")+"/walk.csv",FileAccess.WRITE)
	f.store_line("id,length_m,step_count,deck_pass,stairs_up,stairs_down,shelters,frame_lanes,doors,deck_error_m,ground_intrusion_m")
	for site in data:
		var length:float=site[3][-1]
		var stairs:Array=site[5]
		var u:float=stairs[0]
		var landing:=point(site,u,6.19+.30*stairs[1]+.17)
		world.walk.enter(landing+Vector3.UP*1.51)
		for i in 18:await process_frame
		world.walk.refresh()
		await physics_frame
		await physics_frame
		var foot=world.walk
		var start:=point(site,u,.80)
		var up:=move(world,start)
		foot.foot=start
		var down:=move(world,landing)
		var error:=0.
		var intrusion:=-100.
		for j in range(1,int(length*4)):
			var p:=point(site,j*.25,.42)
			error=maxf(error,absf(foot.ground(p)-p.y))
			for k in range(1,25):
				var q:=point(site,j*.25,.25*k)
				intrusion=maxf(intrusion,world.height_at(q.x,q.z)-q.y)
		foot.foot=point(site,.5,1.0)
		var lane:=true
		for j in range(1,ceili(length)):
			if not move(world,point(site,minf(j,length-.5),1.)):
				lane=false
				break
		var present:=0
		for key in site[6]:
			if world.get_node("outland").active.has(key):present+=1
		if present!=site[6].size():bad+=1
		var lanes:=0
		for lateral in ([-.36,0.,.36] if site[0]!=55 else [-.32,0.]):
			foot.foot=point(site,u+lateral,4.25)
			if move(world,point(site,u+lateral,1.5)):lanes+=1
		var probe:=point(site,u,.9)
		foot.enter(probe+Vector3.UP*9.)
		if absf(foot.foot.y-probe.y)>.01:bad+=1
		var doors:=0
		for j in 5:
			var p:=length*.5+(j-2)*19.6
			foot.foot=point(site,p,2.0)
			if move(world,point(site,p,.19)):doors+=1
		if error>.015 or intrusion>0.:bad+=1
		var row:="%d,%.3f,%d,%s,%s,%s,%d,%d,%d,%.6f,%.4f"%[site[0],length,stairs[1],lane,up,down,present,lanes,doors,error,intrusion]
		print(row)
		f.store_line(row)
		world.walk.leave()
	f.close()
	print("Failures ",bad)
	quit(1 if bad else 0)

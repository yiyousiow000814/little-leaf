extends SceneTree
## Run this probe in a fresh, empty physics world. Uses the production
## signal controller, not a simulated intersection or a recorded trajectory.
const Signals=preload("res://terrain/signals/controller.gd")
var failed:=false

func _initialize():
	run.call_deferred()

func expect(ok:bool,context:String):
	if not ok:
		failed=true
		push_error(context)

func lamp(bank,tag:String)->float:
	for a in bank.acts:
		if a[2]==tag:
			return a[0].get_shader_parameter("lit" if a[1]=="灯" else "on")
	return 0.

func occupied(space,probe,origin:Vector3)->bool:
	probe.transform=Transform3D(Basis.IDENTITY,origin+Vector3.UP*.966)
	return not space.intersect_shape(probe,1).is_empty()

func inspect(body:StaticBody3D,space,probe)->bool:
	var base:Vector3=body.get_child(0).position
	if body.collision_layer!=16 or body.get_child_count()<2:return false
	var plane:float=-.05
	for step:CollisionShape3D in body.get_children():
		var h:float=step.shape.height if step.shape is CylinderShape3D else step.shape.size.y
		if absf(step.position.y-h*.5-plane)>.00001:return false
		plane=step.position.y+h*.5
	if absf(plane-2.)>.00001:return false
	var foot:=body.to_global(Vector3(0.,0.,base.z))
	if not occupied(space,probe,foot):return false
	# Hit the actual physics shape, including the buried underside.
	var cast:=PhysicsRayQueryParameters3D.create(foot-Vector3.UP*.2,foot+Vector3.UP*2.2,16)
	var bottom:Dictionary=space.intersect_ray(cast)
	var top:Dictionary=space.intersect_ray(PhysicsRayQueryParameters3D.create(cast.to,cast.from,16))
	if bottom.is_empty() or top.is_empty():return false
	if absf(bottom.position.y-foot.y+.05)>.002 or absf(top.position.y-foot.y-2.)>.002:return false
	for d in [Vector3.RIGHT,Vector3.LEFT,Vector3.FORWARD,Vector3.BACK]:
		if occupied(space,probe,foot+d*.46):return false
	return true

func run():
	var args:=OS.get_cmdline_user_args()
	var folder:=args[0]
	var ctrl:=Signals.new()
	ctrl.set_process(false)
	root.add_child(ctrl)
	await physics_frame
	await physics_frame
	var space:=ctrl.get_world_3d().direct_space_state
	var probe:=PhysicsShapeQueryParameters3D.new()
	var capsule:=CapsuleShape3D.new()
	capsule.radius=.185
	capsule.height=1.27
	probe.shape=capsule
	probe.collision_mask=16
	var checked:=0
	var aligned:=0
	for source in ["/../../signal/move/phase.csv","/../width/phase.csv"]:
		var before:=FileAccess.open(folder+source,FileAccess.READ)
		before.get_csv_line()
		while not before.eof_reached():
			var row:=before.get_csv_line()
			if row.size()<9:continue
			var i:=int(row[0])-1
			ctrl.update(ctrl.positions[i],1.,3.)
			var bank=ctrl.visible_posts[i].bank
			var prefix:="车" if row[8]=="signal" else "人"
			var channel:=prefix+("绿" if row[7]=="green" else "红")
			if i+1==117:
				expect(channel=="人红" and lamp(bank,"人绿")==1.,"No. 117 uses the same crossing as 76")
			else:
				expect(lamp(bank,channel)==1.,"Initial phase mismatched %d"%(i+1))
				if lamp(bank,channel)==1.:aligned+=1
			checked+=1
	expect(checked==211 and aligned==210,"Incomplete snapshot")
	var report:=FileAccess.open(folder+"/posts.csv",FileAccess.WRITE)
	report.store_line("id,style,x,y,z,yaw,east_west,contact_39,contact_41,contact_hidden,near_tri,far_tri")
	for i in ctrl.positions.size():
		var p:=ctrl.positions[i]
		var data:Array=ctrl.sites[i]
		var body:StaticBody3D=ctrl.contacts[i]
		var line:=[i+1,data[4],data[0],data[1],data[2],data[3]]
		var tris:=[]
		var hits:=[]
		for dist in [39.,41.,40.,41.,500.]:
			ctrl.update(p+Vector3.RIGHT*dist,1. if dist<40. else 0.,3.)
			if dist<500.:
				var post:Dictionary=ctrl.visible_posts[i]
				expect(post.far==(dist>40.) and post.node.position==p,"LOD or position %d"%i)
				expect(absf(post.node.mesh.get_aabb().position.y+.05)<.001,"Missing embedded foot %d"%i)
				var n:int=2*post.halos.size()
				for j in post.node.mesh.get_surface_count():
					n+=post.node.mesh.surface_get_array_index_len(j)/3
					expect(post.node.get_surface_override_material(j)!=null,"Unpainted signal %d"%i)
				expect(not post.far or n<=2000,"Over budget %d: %d"%[i,n])
				if tris.size()<2:tris.append(n)
				expect(post.bank.solo or is_instance_valid(post.light)==(dist<=40.),"Light range %d"%i)
				for a in post.bank.acts:
					var lit:float=a[0].get_shader_parameter("lit" if a[1]=="灯" else "on")
					var expected:bool=a[2] in (["车绿","人红"] if post.bank.east_west!=(post.bank.place=="小叶镇") else ["车红","人绿"])
					expect(lit==float(expected),"Wrong LOD phase %d"%i)
				if line.size()==6:line.append(post.bank.east_west)
			else:expect(not ctrl.visible_posts.has(i),"Stale model %d"%i)
			var ok:=ctrl.contacts[i]==body and inspect(body,space,probe)
			if dist>100. or hits.size()<2:hits.append(ok)
			expect(ok,"Collision %d/%f"%[i,dist])
		report.store_csv_line(PackedStringArray((line+hits+tris).map(func(v):return str(v))))
	report.close()
	ctrl.update(Vector3.ZERO,1.,3.)
	expect(ctrl.get_child_count()==148 and ctrl.visible_posts.is_empty(),"Geometry not retired")
	var sample:=FileAccess.open(folder+"/timing.csv",FileAccess.WRITE)
	sample.store_line("seconds,ew_red,ew_amber,ew_green,ew_cross_green,ns_red,ns_amber,ns_green,ns_cross_green")
	var lenses:=FileAccess.open(folder+"/growth.csv",FileAccess.WRITE)
	lenses.store_line("seconds,style,color,pattern,lit,grow")
	var crossing=ctrl.banks["星川_横臂/ew"]
	var other=ctrl.banks["星川_横臂/ns"]
	var sand=ctrl.banks["沙漠绿洲/ew"]
	for tick in range(3601):
		var t:=tick*.01
		for bank in ctrl.banks.values():
			var cycle:=Signals.local_phase(t,bank)
			bank.pose(cycle[0],cycle[1],cycle[2],t,cycle[3],.5+.5*cos(t*.175))
			if bank.place in ["小叶镇","枫林城","灯河港"]:
				for act in bank.acts:
					var m:ShaderMaterial=act[0]
					var walker:bool=act[2].begins_with("人")
					var pattern:int=1 if walker else {"小叶镇":0,"枫林城":2,"灯河港":3}[bank.place]
					expect(m.get_shader_parameter("pattern")==pattern and m.get_shader_parameter("man")==walker,bank.place)
					var grow:float=m.get_shader_parameter("grow")
					if walker:
						expect(grow==1. and m.get_shader_parameter("figure")!=null,bank.place+" crossing")
					else:
						var opening:bool=act[2]==Signals.Faces.ON[cycle[0]][0] and act[2]!=Signals.Faces.ON[cycle[1]][0]
						var expected_growth:=smoothstep(.42,1.,cycle[2]) if opening else 1.
						expect(is_equal_approx(grow,expected_growth),bank.place+" grow at %f"%t)
						if tick>=1400 and tick<=1460 and tick%3==0 and bank.east_west!=(bank.place=="小叶镇"):
							lenses.store_csv_line(PackedStringArray([str(t),bank.place,act[2],str(pattern),str(m.get_shader_parameter("lit")),str(grow)]))
			var cars:=0
			for c in ["车红","车黄","车绿"]:
				if lamp(bank,c)>.00001:cars+=1
			if cars>1 or lamp(bank,"人绿")*lamp(bank,"人红")>.00001 or lamp(bank,"车绿")*lamp(bank,"人绿")>.00001:
				push_error("Conflict at %f"%t)
				quit(1)
				return
		var line:=[t]
		for bank in [crossing,other]:
			for tag in ["车红","车黄","车绿","人绿"]:line.append(lamp(bank,tag))
		expect(line[3]*line[7]==0. and line[4]*line[8]==0.,"Cross directions at %f"%t)
		if tick%10==0:sample.store_csv_line(PackedStringArray(line.map(func(v):return "%.4f"%v)))
		if tick in [100,1300]:
			var level:float=sand.materials["沙_车绿"].get_shader_parameter("move")
			expect(level>.75 if tick==100 else level<.39,"Sand countdown")
		if tick in [1760,3560]:
			expect(line[1]==1. and line[5]==1. and line[4]+line[8]==0.,"Clearance %f"%t)
		if tick in [1450,3250]:
			expect(line[2]+line[6]==1. and line[4]+line[8]==0.,"Amber %f"%t)
		if tick in [27,1427,1727,1827,3227,3527]:
			var j:=5 if tick>=1800 else 1
			expect(absf(line[j]+line[j+1]+line[j+2])<.00001,"No dark handoff %f"%t)
		if tick==33:
			for tag in ["星川/ew","白鹤城/ew","剧场街/ew"]:
				var actor=ctrl.banks[tag]
				for act in actor.acts:
					if act[2]!="车绿":continue
					var value:float=act[0].get_shader_parameter("move")
					expect(value>0. and value<1.,"Opening %s"%tag)
			var cloud=ctrl.banks["云端城市/ew"]
			expect(is_equal_approx(cloud.materials["块_车绿"].get_shader_parameter("t"),t),"Cloud rotation")
	lenses.close()
	sample.close()
	var n_banks:=ctrl.banks.size()
	var sites:=ctrl.positions
	ctrl.free()
	await physics_frame
	for foot in sites:expect(not occupied(space,probe,foot),"Stale collider")
	print("Snapshot ",checked,", aligned ",aligned,", sites ",sites.size(),", styles by axis ",n_banks,", 3601 samples, failed ",failed)
	quit(1 if failed else 0)

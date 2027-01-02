extends SceneTree
const Cabin=preload("res://terrain/boats/cabin.gd")
const Decks=preload("res://terrain/boats/decks.gd")
var checks:=0
var fail:Array=[]
var report:Array=[]
func _initialize():call_deferred("run")
func check(ok:bool,n:String):checks+=1;if not ok:fail.append(n)
func run():
	var catalog:Array=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/boats/catalog.json"))
	for id in [5,16,20]:
		var model:Node3D=load("res://terrain/boats/m%02d_0.scn"%id).instantiate()
		var mr:Node3D=load("res://terrain/boats/m%02d_1.scn"%id).instantiate()
		var boat:=Node3D.new()
		root.add_child(boat)
		boat.add_child(model)
		boat.add_child(mr)
		for mesh in mr.find_children("*","MeshInstance3D",true,false):mesh.layers=16384
		Decks.attach(boat,catalog[id]["船"])
		var c:=Cabin.new()
		var cloth:Dictionary={}
		c.fit(boat,cloth,id)
		c.approach(Vector3.ZERO)
		check(c.cabin!=null and not c.proxy.visible,"room %d mounted and proxy hidden"%id)
		check(c.doors.size()=={5:6,16:4,20:3}[id],"exact door controllers %d"%id)
		var leaves:Array=[]
		for d in c.doors:
			check(d.panels.size()==2,"primary and reflected door panel %d %s"%[id,d.group])
			var body:AnimatableBody3D=null
			for child in d.panels[0].get_children():
				if child is AnimatableBody3D:body=child
			check(body!=null and body.collision_layer==8 and body.get_child_count()>0,"primary moving collision %d %s"%[id,d.group])
			check(d.panels[1].find_children("*","CollisionShape3D",true,false).size()==0,"reflection no collision %d %s"%[id,d.group])
			leaves.append({"group":d.group,"collision_shapes":body.get_child_count() if body else 0,"angle":d.angle,"travel":[d.travel.x,d.travel.y,d.travel.z]})
			d.open=true
		for i in 100:c.step(.05,Vector3(0,50,80))
		for d in c.doors:
			check(absf(d.phase-1.)<.00001,"open phase %d %s"%[id,d.group])
			check(d.panels[0].transform.is_equal_approx(d.panels[1].transform),"open primary reflection transform %d %s"%[id,d.group])
			d.open=false
		for i in 100:c.step(.05,Vector3(0,50,80))
		for d in c.doors:
			check(absf(d.phase)<.00001,"closed phase %d %s"%[id,d.group])
			check(d.panels[0].transform.is_equal_approx(d.panels[1].transform),"closed primary reflection transform %d %s"%[id,d.group])
		c.approach(Vector3(100.,100.,100.))
		check(c.cabin==null and c.proxy.visible,"room %d released and proxy restored"%id)
		report.append({"id":id,"doors":leaves})
		boat.free()
		for i in 2:await process_frame
	FileAccess.open("res://room-native.json",FileAccess.WRITE).store_string(JSON.stringify({"checks":checks,"fail":fail,"rooms":report},"  "))
	print("ROOM controller checks ",checks-fail.size(),"/",checks," failures ",fail)
	quit(0 if fail.is_empty()else 1)

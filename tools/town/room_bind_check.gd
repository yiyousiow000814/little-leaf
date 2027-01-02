extends SceneTree
## godot --headless --path game --script ../tools/town/room_bind_check.gd
## One real packet per area, plus IDs with reused anchors and corrected sills.
class District extends Node3D:
	var homes := {}

func _initialize():
	call_deferred("run")

func run():
	var regions=JSON.parse_string(FileAccess.get_file_as_string("res://town/furnish/regions.json"))
	var selected=["4788","2006","11483","5401","5402","5403","2611","13308","41401","205","185","17062","10654","15606"]
	var report: FileAccess
	if OS.has_environment("BIND_REVIEW"):
		report=FileAccess.open(OS.get_environment("BIND_REVIEW"),FileAccess.WRITE)
		report.store_csv_line(["场景","编号","外观编号","门面X","门面Y","地板高","有地板碰撞","初始偏差米","移动后偏差米"])
	var checked=0
	var failures=0
	var anchors_checked=0
	for district in regions:
		var path="res://town/"+district+"/houses.json"
		if not FileAccess.file_exists(path):
			path="res://wheat/"+("" if district=="wheat" else district+"/")+"village.json"
		var sites=JSON.parse_string(FileAccess.get_file_as_string(path)).anchors
		var scene=District.new()
		root.add_child(scene)
		for key in sites:
			var data=sites[key]
			var anchor=Node3D.new()
			scene.add_child(anchor)
			anchor.position=Vector3(data[0],data[1],data[2])
			anchor.rotation.y=-data[5]
			scene.homes[key]=anchor
		var interior=preload("res://town/interiors.gd").new()
		interior.setup(scene,district)
		var sampled=false
		for row in interior.index:
			var id=row[0]
			var key=interior._anchor(id)
			if not scene.homes.has(key):
				print("MISSING ",district," ",id," ",key)
				failures+=1
				continue
			anchors_checked+=1
			if sampled and not selected.has(id):continue
			sampled=true
			var anchor=scene.homes[key]
			interior._bind(row,anchor)
			var instance=interior.occupants[id]
			var p=Vector3(row[1],row[2],row[3])
			var error=instance.global_position.distance_to(p)
			if error>.009:
				print("POSE ",district," ",id)
				failures+=1
			var deck=false
			for child in instance.get_children():
				if not child is StaticBody3D:continue
				var points=child.get_child(0).shape.get_faces()
				for i in range(0,points.size(),3):
					var a=points[i]
					var b=points[i+1]
					var c=points[i+2]
					if maxf(absf(a.y),maxf(absf(b.y),absf(c.y)))<.01 and absf((b-a).cross(c-a).y)>.02:
						deck=true
						break
			if not deck:
				print("NO_DECK ",district," ",id)
				failures+=1
			var step=Vector3(.25,.4,-.35)
			anchor.position+=step
			var drift=instance.global_position.distance_to(p+step)
			if report:
				report.store_csv_line([district,id,key,str(row[1]),str(row[3]),str(row[2]),str(deck),str(error),str(drift)])
			if drift>.01:
				print("MOTION ",district," ",id)
				failures+=1
			anchor.position-=step
			checked+=1
		scene.free()
	print("CHECK areas=",regions.size()," anchors=",anchors_checked," binds=",checked," failures=",failures)
	quit(int(failures>0))

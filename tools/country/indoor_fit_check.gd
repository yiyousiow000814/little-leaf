extends SceneTree
# Check real furniture and animated pivot transforms against unmodified room streams.
func _initialize():
	call_deferred("run")

func run():
	var seen:=0
	var flips:=0
	var moves:=0
	var houses:=0
	var exact:=0
	var regions=JSON.parse_string(FileAccess.get_file_as_string("res://town/furnish/regions.json"))
	for area in regions:
		if area=="outland":continue
		var scene:=Node3D.new()
		root.add_child(scene)
		var rooms=preload("res://town/interiors.gd").new()
		rooms.setup(scene,area)
		var best=-1
		var targets={}
		var row=[]
		for rec in rooms.index:
			var cfg=rooms.furniture._fit(area,rec[0])
			if cfg and cfg[1].any(func(m):return m.size()>6):targets[rec[0]]=rec
			var score=0 if not cfg else cfg[0].size()+cfg[1].size()
			if score>best:
				best=score
				row=rec
		if row.is_empty():
			quit(1)
			return
		if not targets.has(row[0]):targets[row[0]]=row
		for chosen in targets.values():
			row=chosen
			houses+=1
			rooms._bind(row,scene)
			var id=row[0]
			var fit=rooms.furniture._fit(area,id)
			if fit:
				var furniture=rooms.furniture
				var layout=JSON.parse_string(furniture._read(furniture.plans,furniture.homes[id]).get_string_from_utf8())[0]
				var pieces=rooms.occupants[id].get_children().filter(func(c):return c is MeshInstance3D)
				for m in fit[1]:
					var i=int(m[0])
					var correct=Vector3(layout[i][1]+m[1],layout[i][2],layout[i][3]+m[2])
					if pieces[i].position.distance_to(correct)>.0001:
						push_error("offset "+area+" "+id)
						quit(1)
						return
					if m.size()>6:
						var scales=Vector3(m[5],1.,m[4])
						var shape=pieces[i].mesh.create_trimesh_shape()
						var matches=pieces[i].scale.distance_to(scales)<.0001
						if m[6]=="flue":
							var target=layout[i][8]+layout[i][7]
							matches=matches and absf(pieces[i].get_aabb().end.y-target)<.001
						if not matches or not shape or not pieces[i].get_meta("use_geometry",false):
							push_error("mesh "+area+" "+id+" "+str(i))
							quit(1)
							return
						exact+=1
					moves+=1
				for m in fit[0]:
					var pivot=rooms.hinges[id][int(m[0])].get_parent()
					if (pivot.basis.determinant()<0)!=(m[1]!=1):
						push_error("pivot "+area+" "+id)
						quit(1)
						return
					flips+=1
		scene.free()
		seen+=1
		await process_frame
	print("Real placements checked, regions ",seen,", hinges ",flips,", moved furniture ",moves,", houses ",houses,", exact ",exact)
	quit(0 if seen==57 and exact==101 and flips>0 and moves>0 else 1)

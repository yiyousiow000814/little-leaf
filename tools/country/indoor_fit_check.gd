extends SceneTree
# Check real furniture and animated pivot transforms against unmodified room streams.
func _initialize():
	call_deferred("run")

func run():
	var seen:=0
	var flips:=0
	var moves:=0
	var regions=JSON.parse_string(FileAccess.get_file_as_string("res://town/furnish/regions.json"))
	for area in regions:
		var scene:=Node3D.new()
		root.add_child(scene)
		var rooms=preload("res://town/interiors.gd").new()
		rooms.setup(scene,area)
		var best=-1
		var row=[]
		for rec in rooms.index:
			var cfg=rooms.furniture._fit(area,rec[0])
			var score=0 if not cfg else cfg[0].size()+cfg[1].size()
			if score>best:
				best=score
				row=rec
		if row.is_empty():
			quit(1)
			return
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
	print("Real placements checked, regions ",seen,", hinges ",flips,", moved furniture ",moves)
	quit(0 if seen==57 and flips>0 and moves>0 else 1)

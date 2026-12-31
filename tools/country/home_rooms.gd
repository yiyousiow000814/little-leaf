extends SceneTree
## Instantiate the same plans and furniture as the game. Never infer a missing
## building from the absence of an indoor plan (e.g. an open vehicle shed).
func _initialize():
	call_deferred("run")

func run():
	var dir=OS.get_environment("CAFE_OUT")
	var pick=OS.get_cmdline_user_args()
	var fp=FileAccess.open(dir.path_join("rooms.jsonl" if pick.is_empty() else "extra.jsonl"),FileAccess.WRITE)
	for file in DirAccess.get_files_at(dir):
		if not file.ends_with(".geo"):continue
		var slug=file.get_basename()
		if pick and not pick.has(slug):continue
		var parent=Node3D.new()
		root.add_child(parent)
		var rooms=preload("res://town/interiors.gd").new()
		rooms.setup(parent,slug)
		for plan in rooms.index:
			rooms._bind(plan,parent)
			var house=rooms.occupants[plan[0]]
			var props=0
			var shapes=0
			var bad=0
			for child in house.get_children():
				if child is MultiMeshInstance3D:shapes+=child.multimesh.instance_count
				if child is MeshInstance3D and child.mesh in rooms.furniture.cache.values():
					props+=1
					if not child.global_transform.is_finite() or absf(child.global_transform.basis.determinant())<.000001:
						bad+=1
			fp.store_line(JSON.stringify([slug,plan[0],shapes,props,bad,rooms.hinges.get(plan[0],[]).size()]))
			house.free()
			rooms.occupants.clear()
			rooms.hinges.clear()
			rooms.layers.clear()
		parent.free()
		print(slug," ",rooms.index.size())
		fp.flush()
		await process_frame
	fp.close()
	quit()

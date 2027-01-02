extends SceneTree
## Measure the production terrain only. Paving meshes, decks and stairs may
## supersede this surface. These readings are for triage, not final grades.
const WalkBatch=preload("doorway_walk.gd")
func _initialize():
	call_deferred("run")

func run():
	var world=WalkBatch.TestWorld.new()
	root.add_child(world)
	var dir=OS.get_environment("CAFE_OUT")
	var input=FileAccess.open(dir.path_join("samples.jsonl"),FileAccess.READ)
	var output=FileAccess.open(dir.path_join("levels.jsonl"),FileAccess.WRITE)
	var count=0
	while input.get_position()<input.get_length():
		var batch=JSON.parse_string(input.get_line())
		var pages={}
		for entry in batch[1]:
			for ring in entry[1]:
				for p in ring:
					var key=Vector2i(floori((p[0]-3)/768.),floori((p[1]-3)/768.))
					pages[key]=[0,p[0],0,p[1]]
		world.select_pages(pages.values())
		for entry in batch[1]:
			var result=[batch[0],entry[0]]
			for ring in entry[1]:
				var heights=[]
				for p in ring:heights.append(world.height_at(p[0],p[1]))
				result.append(heights)
			output.store_line(JSON.stringify(result))
			count+=1
		output.flush()
	print("Samples grouped by object: ",count)
	world.free()
	output.close()
	quit()

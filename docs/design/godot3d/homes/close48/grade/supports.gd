extends SceneTree

# Trace the low edges of three existing stone footings independently of the
# review points, which can lie several metres away on a separate level.
func _initialize():
	run.call_deferred()

func run():
	var game = load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var out = OS.get_environment("CAFE_OUT")
	var dst = FileAccess.open(out.path_join("supports.csv"),FileAccess.WRITE)
	dst.store_csv_line(["building","x0","z0","x1","z1","base_m","samples","min_bedding_m","loaded"])
	var failed := false
	for edge in [
		[16960,22945.88,7014.56,22948.90,7013.50,53.82],
		[3956,24961.80,7057.05,24961.80,7073.55,19.891],
		[2675,21382.42,12592.50,21397.61,12595.56,39.67]
	]:
		var eye := Vector3(edge[1],edge[5]+2.,edge[2])
		game.cam.position=eye
		game.update_lod(true)
		var places=game.get_node("places")
		for i in 420:
			await process_frame
			places.focus(eye)
			if i>=6 and places.active.size()==places.wanted.size(): break
		var ready: bool = places.active.size()==places.wanted.size()
		var minimum := INF
		for i in range(120):
			var t := i/119.
			var x := lerpf(edge[1],edge[3],t)
			var z := lerpf(edge[2],edge[4],t)
			minimum = minf(minimum, game.height_at(x,z)-edge[5])
		dst.store_csv_line([str(edge[0]),str(edge[1]),str(edge[2]),str(edge[3]),str(edge[4]),str(edge[5]),"120","%.4f"%minimum,str(int(ready))])
		failed = failed or minimum < .03 or not ready
	dst.close()
	game.queue_free()
	await process_frame
	quit(int(failed))

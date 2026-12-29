extends SceneTree
## Move the in-world camera through each threshold and out again. Observe real pivots.
const PATH="res://../docs/design/godot3d/homes/station12/poses.json"
func _initialize():call_deferred("run")

func run():
	var poses=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path(PATH)))
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.near=.047
	cam.fov=72.
	var entries=world.get_node("places").entries
	var failures=0
	for key in poses:
		var p=poses[key]
		var door=Vector3(p[3],p[4]-.02,p[5])
		var into=(door-Vector3(p[0],door.y,p[2])).normalized()
		var start=Vector3(p[3],p[1]+.10,p[5])-into*3.54
		cam.look_at_from_position(start,start+into)
		world.update_lod(true)
		for j in (180 if key=="17655" else 42):await process_frame
		var gate=null
		for pivot in entries.leaves:
			if pivot.name=="Entry_"+key:gate=pivot
		if gate==null:
			push_error("Missing entry "+key)
			failures+=1
			continue
		var closed=gate.rotation.y
		var clearance=1.57
		var peak=0.
		var crossings=0
		for j in 201:
			var pos=absf(j-80.)*.064-1.58
			cam.position=door-into*pos
			cam.position.y=lerpf(door.y,start.y,smoothstep(.35,2.8,pos))
			if absf(pos)<.35 and absf(cam.position.y-entries.leaves[gate][0].y-1.70)>.025:failures+=1
			world.update_lod()
			await process_frame
			peak=maxf(peak,gate.rotation.y)
			if absf(pos)<.45:
				clearance=minf(clearance,gate.rotation.y)
				crossings+=1
			if j==48 or j==76 or j==173:
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT").path_join("%s-%d.jpg"%[key,j]),.95)
		print("Entry ",key," initial ",closed," peak ",peak," min at sill ",clearance," closed ",gate.rotation.y," samples ",crossings)
		if closed>.002 or peak<1.56 or clearance<1.5 or gate.rotation.y>.002 or crossings<20:failures+=1
	print("Failed ",failures," of ",poses.size())
	world.free()
	quit(1 if failures else 0)

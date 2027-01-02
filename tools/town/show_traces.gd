extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var folder := OS.get_environment("CAFE_OUT")
	if not folder:
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(folder)
	var remaining={"N/brolly":2,"A/linen":2,"W/gloves":2,"J/kettle":2,"Y/handles":2,"A/covered":2,"M/storage_sweets":2}
	for slug in ["fogport","maple","canopy","viaduct"]:
		if not remaining:break
		var scene=load("res://town/"+slug+".tscn").instantiate()
		root.add_child(scene)
		scene.preview=true
		var cam=scene.cam
		cam.fov=48.
		var inside=scene.rooms
		var traces=inside.furniture.traces
		traces._load_district(slug)
		for pl in inside.index:
			var uid=pl[0]
			for row in traces.plans.get(uid,[]):
				var kind=row[0]
				if not remaining.has(kind):continue
				inside._stream(Vector3(pl[1],pl[2]+1.4,pl[3]))
				var home=inside.occupants[uid]

				var candidate=null
				for child in home.get_children():
					if child is MeshInstance3D and child.mesh==traces.cache[kind]:
						candidate=child
						break
				assert(candidate)
				var t=candidate.global_transform
				var p=t*candidate.get_aabb().get_center()
				var step=Vector3(.28,.154,-.86)
				if kind in ["N/brolly","A/linen","W/gloves"]:step=Vector3(.22,.13,-1.35)
				for r in 2:
					if r:step.x-=.58
					cam.position=p+t.basis*step
					cam.look_at(p)
					scene.nearby()
					for i in 7:
						inside._lighting(cam.position,.08)
						await RenderingServer.frame_post_draw
					var shot="%s/%s_%s_%s_%s.jpg" % [folder,slug,uid,kind.get_slice("/",1),r]
					print(shot)
					root.get_texture().get_image().save_jpg(shot,.96)

				remaining[kind]-=1
				if not remaining[kind]:remaining.erase(kind)
				break
		scene.queue_free()
		await process_frame
	print("Not imaged: ",remaining)
	quit()

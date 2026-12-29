extends SceneTree



func _initialize():
	run.call_deferred()

func run():
	var folder := OS.get_environment("CAFE_OUT")
	if not folder:
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(folder)
	var remaining={"Z/grip_flour":2,"Z/fridge_view":2,"Y/vest":2,"A/fork":1,"K/open":3,"K/satchel":1,"J/coffee":2,"J/basket":2,"Y/skis":1,"J/pigeon":1,"J/mannequin":1,"J/azure":1,"J/letters":1}
	for slug in ["cloud","oldcity","coast","leaf","crane","kasa"]:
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
				if kind=="A/fork" and uid!="4723":continue
				if kind=="Y/skis" and uid!="262":continue
				var grip=kind.begins_with("Z/grip")
				inside._stream(Vector3(pl[1],pl[2]+1.4,pl[3]))
				var home=inside.occupants[uid]

				var candidate=null
				if grip:
					var leaf=inside.hinges[uid][int(row[1])]
					candidate=leaf.get_child(leaf.get_child_count()-1)
					assert(candidate.mesh==traces.cache[kind])
				else:
					for child in home.get_children():
						if child is MeshInstance3D and child.mesh==traces.cache[kind]:
							candidate=child
				assert(candidate)
				var t=candidate.global_transform
				var p=t*candidate.get_aabb().get_center()
				var step=Vector3(.28,.154,-.86)
				if grip:step=Vector3(.11,.174,-.31)
				if kind in ["Z/fridge_view","Y/skis"]:step=Vector3(.38,.42,-1.84)
				if kind=="K/open":step=Vector3(.71,.51,.97)
				if kind=="K/satchel":step=Vector3(-.31,.71,.56)
				if kind in ["J/pigeon","J/azure"]:step=Vector3(.13,.15,-1.32)
				if kind=="J/mannequin":step=Vector3(.55,.4,-2.23)
				if kind=="J/letters":step=Vector3(.12,.36,.17)
				if kind=="J/basket":step=Vector3(.046,.45,.47)
				if kind=="J/coffee":step=Vector3(.21,.47,-.39)
				for r in range(2 if grip or kind=="A/fork" else 1):
					if grip and r==1:
						candidate.get_parent().rotation.y=.69
						t=candidate.global_transform
						p=t*candidate.get_aabb().get_center()
						step.x-=.24
					elif r:step.x-=.58
					cam.position=p+t.basis*step
					cam.look_at(p)
					scene.nearby()
					if grip:candidate.get_parent().rotation.y=.69*r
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

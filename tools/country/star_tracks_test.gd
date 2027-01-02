extends SceneTree
## Run with a graphics device. The headless dummy backend cannot read MultiMesh transforms.
## Test closed / mid-slide / open / re-close in rotated local frames.
func _initialize():
	call_deferred("run")

func run():
	var manager = load("res://town/star_tracks.gd").new()
	var count := 0
	for id in manager.plans:
		var house := Node3D.new()
		root.add_child(house)
		house.position = Vector3(25217,12,9812)
		house.rotation.y = .71
		manager.mount(id,house)
		var row = manager.live[id]
		for i in row[1].size():
			var slot = row[1][i]
			var at := house.to_global(slot[0].origin)
			var away := at + Vector3.UP * 200.
			for phase in [[at,.23,.4945], [at,.3,1.], [away,.8,0.]]:
				manager.tick(id,house,phase[0],phase[1])
				if absf(slot[2]-phase[2])>.0001 or absf(slot[1])!=1.:
					printerr("Incorrect travel ",id," ",i," ",slot)
					quit(1)
					return
				for group in row[0]:
					var target: Vector3 = slot[0].origin + slot[0].basis.x*(.919*slot[1]*smoothstep(0.,1.,phase[2]))
					if group.get_instance_transform(i).origin.distance_to(target)>.001:
						printerr("Panel off track ",id," ",i," ",target," ",group.get_instance_transform(i).origin)
						quit(1)
						return
			count += 1
		house.free()
		manager.live.erase(id)
	print("Sliding doors checked ",count," across ",manager.plans.size()," buildings")
	quit(0 if count==7531 else 1)

extends SceneTree
## Loads production district geometry. Each sail can span two archive tiles.
func _initialize():
	call_deferred("exercise")


func exercise():
	var expected={"brine":618,"oldcity":1157,"oyster":89,"westbay":178,"fogport":88,"sail":356,"antler":0,"breeze":0,"canopy":0}
	for district in expected:
		var world=load("res://town/"+district+".tscn").instantiate()
		root.add_child(world)
		var rig=preload("res://kit/thunder/rigging.gd").new()
		rig.install(world)
		print(district," cloth: ",rig.faces," mill panels: ",rig.rotors.map(func(row):return row[2]))
		if rig.faces!=expected[district] or (district=="canopy" and rig.rotors.size()>0):
			quit(1)
			return
		if district in ["antler","breeze"]:
			# Each wheel may be split at tile boundaries, including a bare hub.
			var counts={}
			for row in rig.rotors:
				var hub=row[0][0].position
				counts[hub]=counts.get(hub,0)+row[2]
			if counts.size()!=(1 if district=="antler" else 34) or not counts.values().all(func(n):return n in [16,20,24]):
				quit(1)
				return
		var original=rig.cloth.duplicate()
		rig.furl(1.)
		await process_frame
		for item in original:
			assert(item[0].get_blend_shape_value(0)==1.)
		assert(rig.rotors.all(func(row):return row[0][2]==0.))
		rig.restore()
		for item in original:assert(item[0].mesh==item[1])
		world.queue_free()
		await process_frame
	print("Rigging restored.")
	quit()

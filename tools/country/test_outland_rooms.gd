extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var layer=preload("res://terrain/outland/main.gd").new()
	root.add_child(layer)
	var module=layer.rooms
	var indoor=module.rooms
	var count:=0
	var props:=0
	var doors:=0
	var roofs:=0
	var attachments={
		"13163":"Staves", "16592":"Drying", "13105":"Stargazers",
		"13840":"NightWater", "9881":"CopperPot", "9907":"CopperPot", "9921":"CopperPot"
	}
	var mats=["9855","9893","9925"]
	for r in indoor.index:
		var key=r[0]
		layer.wanted={key:0.}
		var origin=Vector3(r[1],r[2],r[3])
		var axis=Vector3(r[4],0.,r[5]).normalized()
		var inward=Vector3(r[5],0.,-r[4]).normalized()
		var eye=origin+inward+Vector3.UP*1.4
		module.focus(eye)
		var home=indoor.occupants.get(key)
		if not home or not indoor.furniture.homes.has(key) or home.global_position.distance_to(origin)>.01 or home.global_basis.x.distance_to(axis)>.002 or home.global_basis.z.distance_to(-inward)>.002:
			push_error("Bad anchor "+key)
			quit(1)
			return
		for item in home.get_children():
			if item is MeshInstance3D:
				assert(item.mesh!=null and item.mesh.get_surface_count()>0)
				count+=1
				for part in item.get_children():
					if part is MeshInstance3D and part.name in [&"Staves", &"Drying", &"Stargazers", &"NightWater", &"CopperPot"]:
						assert(attachments.get(key)==str(part.name) and part.mesh != null)
						attachments.erase(key)
				if item.material_overlay is ShaderMaterial and item.material_overlay.shader == preload("res://terrain/outland/lifeouter16.gdshader"):
					assert(key in mats)
					mats.erase(key)
		doors+=indoor.hinges[key].size()
		if module.yards.has(key+"_yard"):
			var yard=module.visible_yards[key+"_yard"]
			for item in yard.get_children():
				if item is MeshInstance3D:
					assert(item.mesh!=null and item.mesh.get_surface_count()>0)
					props+=1
		if r[19]>8.8:
			module.focus(eye+Vector3.UP*(r[19]-2.8))
			assert(indoor.occupants.has(key))
			roofs+=1
		await process_frame
	assert(attachments.is_empty() and mats.is_empty())
	layer.wanted.clear()
	module.focus(Vector3.ZERO)
	print("Outland ",indoor.index.size()," houses, ",count," inside, ",props," outside, ",doors," hinges, ",roofs," high roofs, ",indoor.occupants.size()," not unloaded")
	quit(0 if indoor.index.size()==546 and count==6196 and props==68 and doors==831 and indoor.occupants.is_empty() else 1)

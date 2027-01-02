extends SceneTree
## Exercise the production B35 street adapter without loading a district.
# The supplied medium and far wheels already have their final silhouettes.
# Check what the imported scene actually contains, including the glass.
# 小叶镇 (v2) carries its chosen front end as one more part.
const KIT_V4 = {
	"v2": [39783,9643],
	"dun": [39930,9662],
	"xing": [39972,9699],
	"yuan": [39999,9622],
	"jiu": [39999,9682],
}

func _initialize():
	call_deferred("check")

func check():
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.make_current()
	for region in preload("res://terrain/leafcar/leaf_six.gd").KITS:
		check_region(cam,region)
	quit()

func check_region(cam,region):
	var car = preload("res://terrain/leafcar/leaf_six.gd").new()
	car.configure(region,Color.TRANSPARENT)
	root.add_child(car)
	for distance in [1, 8, 40, 16, 5]:
		cam.position.z = distance
		car._process(.01)
		assert(car.tier == (0 if distance < 8 and region=="v2" else (1 if distance < 40 else 2)))
		assert(car.parts.size() == ((11 if region=="v2" else 12) if distance >= 40 else (14 if region=="v2" else 13)))
		assert(car.find_children("*","AnimatableBody3D",true,false).size() == 4)
		if car.tier > 0:
			var triangles := 0
			for part in car.parts.values():
				var mesh: ArrayMesh = part.mesh
				for surface in mesh.get_surface_count():
					triangles += mesh.surface_get_array_index_len(surface) / 3
			assert(triangles == KIT_V4[region][car.tier-1], "%s tier %d has %d triangles" % [region,car.tier,triangles])
		for color in car.kit["数"]["颜色"]:
			car.assembler.换颜色(car.kit, color)
		for angle in [-32, 32]:
			car.drive(.2, deg_to_rad(angle))
			var axle = Basis(Vector3.UP,deg_to_rad(angle)).x
			for name in ["轮_前右","轮_前左","轮_后右","轮_后左"]:
				var expected = axle if name.begins_with("轮_前") else Vector3.RIGHT
				assert(car.parts[name].basis.x.is_equal_approx(expected))
	car.occupied=true
	car._process(.01)
	assert(car.tier==0)
	for side in 2:
		var suffix = ["左", "右"][side]
		var door = car.parts["门_" + suffix]
		var glass = car.parts["玻璃_门_" + suffix]
		var body = door.find_children("*", "AnimatableBody3D", true, false)[0]
		var start = body.global_transform
		car.goal[side] = 1.0
		car.goal[side+2] = 1.0
		car._process(1.0)
		assert(is_equal_approx(absf(door.rotation_degrees.y),60.0))
		assert(glass.position.y < -.1 and not body.global_transform.is_equal_approx(start))
		car.goal = Vector4.ZERO
		car._process(1.0)
		assert(body.global_transform.is_equal_approx(start) and glass.position.is_zero_approx())
	print(region," PASS 3 levels 6 palettes 2 hinges + windows and +/-32 degrees")
	car.free()

extends RefCounted
## #740 A11. A world-space calibration wedge in the lower third of the
## 1200 × 675 frame. Each chip receives the game's real lights and shadows.
const HEX = ["ede0c4","c4b591","e06a3c","9dbd6c","7ea65a","2f6b52","b98f63","5a4636","c9d6e0","8a8f98","f3ead6","3a3a40"]

static func install(world, mode:String):
	var cam:Camera3D = world.cam
	var sky = world.sky
	print("chart ",mode," ",sky.sun.light_color," ",sky.sun.light_energy," ",sky.sun.shadow_enabled," ",sky.sun.global_basis.z," ",sky.env.ambient_light_color," ",sky.env.tonemap_exposure)
	var sh := Shader.new()
	sh.code = FileAccess.get_file_as_string(OS.get_environment("A11_CHART").path_join("t.gdshader" if mode=="light" else "c.gdshader"))
	var sunlight:Vector3 = sky.sun.global_basis.z
	var side := Vector3(sunlight.x,0,sunlight.z).normalized()
	var normals := [Vector3.UP,side,-side]
	var step := 2.*tan(deg_to_rad(cam.fov*.5))*1.5/675.
	var holder:=Node3D.new()
	world.add_child(holder)
	for r in 3:
		for i in HEX.size():
			var st:=SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for p in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
				st.set_normal(normals[r])
				st.add_vertex(cam.global_transform*Vector3((i+p.x-6)*60*step,(-125.5-(r+p.y)*60)*step,-1.5))
			var mi:=MeshInstance3D.new()
			mi.mesh=st.commit()
			var m:=ShaderMaterial.new()
			m.shader=sh
			m.set_shader_parameter("c",Color(HEX[i]))
			mi.material_override=m
			mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(mi)
	return holder

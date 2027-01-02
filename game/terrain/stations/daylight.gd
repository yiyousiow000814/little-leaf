# A daylight transition around each station. Start from the current
# weather palette on every tick, including the frame leaving the area.
extends RefCounted
const Survey=preload("res://terrain/stations/trim.gd")
const HAZE=["c2d3e5","c0d6de","b9dce6"]
const FILL=["cfc3ba","acb8ce","cfc7bb"]

static func apply(sky,eye,altitude,clear_day):
	# The base palette caches sky uniforms between hours. Always restore
	# the unmodified row first to avoid cumulative tint and cloud changes.
	var palette=sky.palette
	var coastal=1.-smoothstep(115.,295.,Vector2(eye.x-6149.55,eye.z-10849.54).length())
	var weight=coastal*clear_day*(1.-smoothstep(60.,200.,altitude))
	if RenderingServer.get_current_rendering_method()=="forward_plus":
		sky.sun.shadow_bias=lerpf(.16,.052,weight)
		sky.sun.shadow_normal_bias=lerpf(1.15,.48,weight)
		sky.sun.shadow_blur=lerpf(1.35,.83,weight)
	var clouds=1.
	if palette.local!="":clouds=lerpf(1.,palette.PLACES[palette.local][13],palette.strength)
	sky.sky_mat.set_shader_parameter("amount",clouds)
	sky.sky_mat.set_shader_parameter("mid_col",palette.row[1])
	sky.sky_mat.set_shader_parameter("rim_col",palette.row[2])
	var here=Vector2(eye.x,eye.z)
	for k in Survey.ORIGINS.size():
		var origin=Survey.ORIGINS[k]
		var distance=here.distance_to(Vector2(origin.x,origin.z))
		if distance>=295.:continue
		var influence=(1.-smoothstep(115.,295.,distance))*(1.-smoothstep(60.,200.,altitude))
		var clear=clear_day*influence
		if clear<=0.:return
		var env=sky.env
		var sun=sky.sun
		# A lower west sun grazes the arch reveals, stair treads and porch.
		# Preserve the east/west sign of the live solar cycle.
		var ray=sun.global_basis.z
		var oblique=Vector3(ray.x*1.36,ray.y*(.93 if k==0 else .83),ray.z+.44 if k>0 else ray.z+.32)
		if k==2:
			# On the west front, let the projecting cornice shade the upper
			# windows and carry the tree shadows across the square.
			oblique=Vector3(ray.x*1.21,ray.y*.97,ray.z+.23)
		ray=ray.lerp(oblique,clear).normalized()
		sun.look_at(sun.global_position-ray,Vector3.UP)
		for receiver in sky.receivers:receiver.set_shader_parameter("sun_dir",ray)
		sun.light_color=sun.light_color.lerp(Color("ffe1ad"),.58*clear)
		sun.light_energy*=lerpf(1.,[.84,1.03,1.27][k],clear)
		env.ambient_light_color=env.ambient_light_color.lerp(Color(FILL[k]),clear*.54)
		env.ambient_light_energy*=1.+(-.32 if k==2 else .05)*clear
		env.fog_light_color=env.fog_light_color.lerp(Color(HAZE[k]),clear)
		env.fog_density*=1.+clear*(.085 if k==1 else .21)
		env.tonemap_exposure*=1.+clear*.01
		sky.sky_mat.set_shader_parameter("mid_col",sky.palette.row[1].lerp(Color("79b9e0"),.72*clear))
		sky.sky_mat.set_shader_parameter("rim_col",sky.palette.row[2].lerp(Color(HAZE[k]),clear*.65))
		sky.sky_mat.set_shader_parameter("amount",lerpf(clouds,.66,clear))
		return

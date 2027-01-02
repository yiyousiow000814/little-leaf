extends RefCounted
## Shared by the standalone island and the streaming world.
static func animate(host,t):
	for material in host.shop_materials:
		material.set_shader_parameter("seconds",t)
	for lamp in host.atelier_lights:
		if lamp[0].omni_range==4.25:
			host.flame_level=(.912+.061*sin(t*6.72)+.039*cos(t*11.47)+.031*sin(t*17.21))
			lamp[0].light_energy=lamp[1]*host.flame_level
	for pair in host.pulleys:
		var travel=smoothstep(.15,.84,.5-.5*cos(t*.57))
		pair[0].position=pair[1]*travel
	for spec in host.mechanisms:
		var item=spec[0]
		var pivot=spec[1]
		var yaw=spec[2]
		var axis=Vector3(cos(yaw),0,sin(yaw))
		var theta=t*.46
		if spec[3]=="carousel":
			axis=Vector3.UP
			theta=host.tray_angle
			if host.tray_cue>=0.:theta=smoothstep(host.tray_cue+.17,host.tray_cue+2.81,t)*PI/3.
		if spec[3].begins_with("wheel"):
			axis=Vector3(-sin(yaw),0,cos(yaw))
			theta=0. if spec[3]=="wheel2" else t*TAU*.75
		if spec[3].begins_with("drum"):theta=t*(.61 if spec[3]=="drum0" else .53)
		if spec[3] in ["left","right"]:
			axis=Vector3.UP
			var approach=host.cam.global_position.distance_to(pivot)
			if "body" in host:approach=minf(approach,host.body.global_position.distance_to(pivot))
			theta=(1.-smoothstep(1.95,3.42,approach))*1.49*(1. if spec[3]=="left" else -1.)
		var spin=Basis(axis,theta)
		item.transform=Transform3D(spin,pivot-spin*pivot)
static func apply(host,item,retail):
	var parts=str(item.name).split("_")
	var site=retail.sites[parts[0]]
	var mode=parts[1]
	var m=ShaderMaterial.new()
	m.shader=preload("res://shell/shops.gdshader")
	m.set_shader_parameter("grain",host.fields[5])
	m.set_shader_parameter("base",Vector3(site[0][0],site[0][2],site[0][1]))
	m.set_shader_parameter("angle",site[1])
	m.set_shader_parameter("site_id",int(parts[0].trim_prefix("Shop").trim_prefix("Home")))
	m.set_shader_parameter("kind",["body","reed","lit","flag","beads","fire","pearl","nacre","coral","plank","hull","tiles","stucco","gravel","basalt","hood","punch","ember","tile","boards","cloth","paint","metal","ceramic","stone","mirror","wood","shade","numbers"].find("cloth" if mode.begins_with("hen") else mode))
	item.material_override=m
	if mode in ["lit","shade"]:item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if parts[0]=="Shop12108" and mode in ["lit","reedBeam"]:item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode=="stern":
		m.shader=preload("res://shell/stern.gdshader")
		m.set_shader_parameter("grain",host.fields[5])
		m.set_shader_parameter("base",Vector3(site[0][0],site[0][2],site[0][1]))
		m.set_shader_parameter("angle",site[1])
	if mode=="seaGlass":
		m.shader=preload("res://shell/clearglass.gdshader")
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode.begins_with("basket"):
		host.pulleys.append([item,Vector3(cos(site[1]),0,sin(site[1]))*(1.22 if mode=="basket0" else -.91)])
		item.extra_cull_margin=1.4
	if mode=="flag":
		if host.pearl:m.set_shader_parameter("flag_offset",2.505)
		# Thin translucent cloth cannot self-shadow reliably at street scale.
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode=="water":m.shader=preload("res://shell/rinse.gdshader")
	if mode=="fire":
		m.shader=preload("res://shell/charcoal.gdshader")
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		item.extra_cull_margin=.3
	if mode=="smoke":
		m.shader=preload("res://shell/plume.gdshader")
		if host.pearl:m.set_shader_parameter("outlet",site[0][2]+6.24)
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode in ["smoke","flag","lit","fire","water","ember","beads","punch","hood","nacre"]:host.shop_materials.append(m)
	if retail.parts.has(str(item.name)):
		var spec=retail.parts[str(item.name)]
		host.mechanisms.append([item,Vector3(spec[0][0],spec[0][2],spec[0][1]),spec[1],mode])
		item.extra_cull_margin=2.

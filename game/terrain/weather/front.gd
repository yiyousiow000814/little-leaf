extends "res://kit/thunder/storm.gd"
## Shared atlas materials and streamed interior footprints, instead of
## the separate district scenes' per-house MeshInstance3Ds.
var sampled=Vector2.INF
var refresh_ms=0

func _install():
	if not furl.is_connected(set_canvas):furl.connect(set_canvas)
	var places=host.get_node("places")
	for mat in places.materials:
		if mat is ShaderMaterial and mat.shader in [preload("res://town/shell.gdshader"),preload("res://terrain/places/street_stone.gdshader")]:
			register_surface(mat)
			_roads.append(mat)
	sampled=Vector2.INF
	_roof_centre=Vector2.INF

func _shelter():
	var cam:Vector3=rig.camera.global_position
	var eye=Vector2(cam.x,cam.z)
	var now=Time.get_ticks_msec()
	if eye.distance_to(sampled)>6.:
		sampled=eye
		var samples=PackedFloat32Array()
		for z in range(-26,27,2):
			for x in range(-26,27,2):
				samples.append(host.height_at(eye.x+x,eye.y+z,true))
		var image=Image.create_from_data(27,27,false,Image.FORMAT_RF,samples.to_byte_array())
		rig.drops.set_terrain(ImageTexture.create_from_image(image),Rect2(eye-Vector2(27,27),Vector2(54,54)))
	if eye.distance_to(_roof_centre)>10. or (_roofs.is_empty() and now>=refresh_ms):
		refresh_ms=now+1300
		_roof_centre=eye
		for roof in _roofs:
			rig.drops.shelter(roof,Vector2.ZERO,0.)
			rig.drops.eaves(roof,0.,0.,0.)
			roof.queue_free()
		_roofs.clear()
		for district in host.get_node("rooms").active.values():
			for plan in district.plans:
				if plan.size()<19 or absf(plan[1]-eye.x)>60. or absf(plan[3]-eye.y)>60.:continue
				var size=Vector2(plan[17]-plan[15],plan[18]-plan[16])
				if size.x<=0. or size.y<=0.:continue
				var axis=Vector3(plan[4],0,plan[5]).normalized()
				var roof=Node3D.new()
				rig.add_child(roof)
				roof.basis=Basis(axis,Vector3.UP,axis.cross(Vector3.UP))
				roof.position=Vector3(plan[1],plan[2],plan[3])+roof.basis*Vector3(
					(plan[15]+plan[17])*.5,0.,-(plan[16]+plan[18])*.5)
				var high=maxf(1.,plan[11])*4.
				rig.drops.shelter(roof,size,high)
				if size.x<32. and size.y<32.:rig.drops.eaves(roof,high,size.x*.5,size.y*.5)
				_roofs.append(roof)
	indoors=false
	for roof in _roofs:
		var q=roof.to_local(cam)
		var cover=rig.drops._covers[roof]
		if absf(q.x)<cover.x and absf(q.z)<cover.z and q.y<cover.y and q.y>-.2:
			indoors=true
			break

func _lighting(t,state):
	super._lighting(t,state)
	var lamps=rig.world_lamps
	var level=state["灯"]
	if level>0.:
		var baseline=clampf((absf(rig.hour-12.)-6.)*3600.,-1080.,600.)
		lamps.follow(rig.last_eye,lerpf(baseline,-240.,level))
	var pools=PackedVector4Array()
	for slot in lamps.nearby:
		var p=lamps.emitters[slot]
		if rig.camera.is_position_in_frustum(p):
			pools.append(Vector4(p.x,p.y,p.z,lamps.level(lamps.owner_index[slot])))
			if pools.size()==8:break
	for mat in _roads:
		mat.set_shader_parameter("wet_light_count",pools.size())
		if pools.size()>0:
			var lights=pools.duplicate()
			lights.resize(8)
			mat.set_shader_parameter("wet_lights",lights)
	rig.repaint_ground()

func set_canvas(amount):
	if is_instance_valid(host):host.set_meta("storm_furl",amount)

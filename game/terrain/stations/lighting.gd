extends RefCounted
# Emit from each physical luminaire, including the lamps grouped into a
# single GLB surface. Keep this in site space so the station can unload.
var pools=[]

func add(site,point,tint,energy,reach):
	var lamp=OmniLight3D.new()
	lamp.position=point
	lamp.light_color=tint
	lamp.omni_range=reach
	lamp.omni_attenuation=1.5
	lamp.light_specular=.28
	lamp.visible=false
	site.add_child(lamp)
	pools.append([lamp,energy])

func shades(site,node,surface):
	var clusters=[]
	var local=site.global_transform.affine_inverse()*node.global_transform
	for v in node.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
		var p=local*v
		var found=false
		for group in clusters:
			if group[0].distance_squared_to(p)<.52:
				group[1]+=1.
				group[0]+=(p-group[0])/group[1]
				found=true
				break
		if not found:clusters.append([p,1.])
	for group in clusters:
		add(site,group[0]-Vector3.UP*.19,Color("ffd6a2"),5.4,8.)

func posts(site,frames,bulbs):
	for frame in frames:
		for bulb in bulbs:
			var p=bulb.p
			add(site,frame*Vector3(p[0],p[1],p[2]),Color(bulb.c),bulb.e*1.5,bulb.r)

func update(eye,night):
	for entry in pools:
		var lamp=entry[0]
		var fade=night*(1.-smoothstep(48.,83.,eye.distance_to(lamp.global_position)))
		lamp.visible=fade>.001
		lamp.light_energy=entry[1]*fade

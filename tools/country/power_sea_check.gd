extends SceneTree
## Independent scene test, no viewport capture required.
class Site extends Node3D:
	var horizon_scale:=1.
	var sky:={"day":1.,"rain":0.,"wind":Vector2(.85,.53),"storm_wind":Vector2.ZERO}

func _initialize():
	call_deferred("_verify")

func _verify():
	var site:=Site.new()
	root.add_child(site)
	var crossings=preload("res://terrain/crossings/main.gd").new()
	crossings.name="crossings"
	site.add_child(crossings)
	var sea=preload("res://terrain/power/sea/main.gd").new()
	site.add_child(sea)
	sea.setup(site)
	assert(crossings.world_owns_grid)
	var old_count:=0
	var old_pages:=0
	for key in crossings.index.pages:
		var ref:Array=crossings.index.pages[key]
		crossings.pages.seek(int(ref[0]))
		var data:Dictionary=JSON.parse_string(crossings.pages.get_buffer(int(ref[1])).get_string_from_utf8())
		var count:=0
		for k in data:
			if k in ["mast","turbine","turbase"] or k.begins_with("footing_") or k.begins_with("wire_"):
				count+=data[k].size()
		if count==0:continue
		old_pages+=1
		old_count+=count
		var page:Node3D=crossings.read_page(key,true)
		page.queue_free()
		if old_pages%20==0:await process_frame
	assert(crossings.rotors.is_empty())
	for key in crossings.catalogue:
		assert(key not in ["mast","turbine","turbase","rotor"] and not key.begins_with("footing_") and not key.begins_with("wire_"))
	print("Legacy OK: ",old_count," placements omitted on ",old_pages," pages")
	var focus:=Vector3(27437.,1.7,12773.)
	sea.tick(focus,0.)
	assert(sea.farm.get_child_count()==13 and sea.rotors.size()==13)
	var seen:={}
	for i in sea.rotors.size():
		var rotor:Node3D=sea.rotors[i]
		var hub:Vector3=rotor.global_position
		var p:=Vector3(sea.anchors[i][0],80.,sea.anchors[i][1])
		assert((hub-p-rotor.global_basis.z*4.9).length()<.003)
		assert(absf(hub.y-80.)<.001)
		assert(rotor.global_basis.z.dot(Vector3(-.85,0,-.53).normalized())>.999)
		assert(sea.materials.band.get_shader_parameter("beacon")==0.)
		var nacelle=rotor.get_parent().get_node("white")
		var turn:Vector2=nacelle.material_override.get_shader_parameter("head_turn")
		var shaft:Vector3=nacelle.to_global(Vector3(3.6*turn.y,80.,3.6*turn.x))
		assert(shaft.distance_to(rotor.to_global(Vector3(0.,0.,-1.3)))<.004)
		seen[rotor.basis.x]=true
	assert(seen.size()==13)
	site.sky.wind=Vector2.ZERO
	site.sky.day=0.
	sea.tick(focus,4.)
	var bright:float=sea.materials.band.get_shader_parameter("beacon")
	assert(is_equal_approx(sea.rpm,6.))
	var previous:float=sea.phase
	site.sky.storm_wind=Vector2(3.,-.7)
	sea.tick(focus,6.)
	var dark:float=sea.materials.band.get_shader_parameter("beacon")
	assert(is_equal_approx(sea.rpm,13.))
	assert(is_equal_approx(fposmod(sea.phase-previous,TAU),13.*TAU/30.))
	sea.tick(focus,8.)
	assert(bright>dark and is_equal_approx(sea.materials.band.get_shader_parameter("beacon"),bright))
	for tower in sea.farm.get_children():
		assert(tower.get_node("band").material_override==sea.materials.band)
	await physics_frame
	await physics_frame
	var ray:=PhysicsRayQueryParameters3D.create(focus+Vector3(-7,16,-11),focus+Vector3(-7,-6,-11),8)
	var hit:=site.get_world_3d().direct_space_state.intersect_ray(ray)
	assert(not hit.is_empty() and hit.collider==sea.farm.get_child(0))
	for tower in sea.farm.get_children():
		var top:Vector3=tower.to_global(Vector3(5.,6.,0.))
		var concrete:=site.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(top,top-Vector3.UP*8.,8))
		assert(not concrete.is_empty() and concrete.collider==tower)
		assert(absf(concrete.position.y-3.1)<.002)
	print("EastSea OK: 13 phased hubs at 80 m, wind direction, 6/13 rpm, deck collision, beacon powers ",[bright,dark,bright])
	var checked:={}
	var towers:={}
	var sag_max:=0.
	var socket_max:=0.
	for i in sea.positions.size():
		sea.tick(sea.positions[i],i+10.)
		assert(sea.active.has(i))
		var node:StaticBody3D=sea.active[i]
		assert(node.global_basis.y.is_equal_approx(Vector3.UP) and node.position==sea.positions[i])
		assert(node.get_shape_owners().size()==8)
		towers[i]=true
		for k in sea.cables:
			if checked.has(k):continue
			var a:=int(sea.spans[k][0])
			var b:=int(sea.spans[k][1])
			var p:Vector3=sea.positions[a]
			var q:Vector3=sea.positions[b]
			var sag:=Vector2(q.x-p.x,q.z-p.z).length()*.03
			var wire:MeshInstance3D=sea.cables[k]
			var verts:PackedVector3Array=wire.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			assert(verts.size()==6*4*25)
			var sign_x:=1. if sea.active[a].basis.x.dot(sea.active[b].basis.x)>=0. else -1.
			for index in 6:
				var s:Array=sea.sockets[index]
				var v0:Vector3=sea.active[a].to_global(Vector3(s[0],s[1],0))
				var v1:Vector3=sea.active[b].to_global(Vector3(sign_x*s[0],s[1],0))
				for j in [0,12,24]:
					var start:int=index*100+j*4
					var center:Vector3=wire.to_global((verts[start]+verts[start+2])*.5)
					if j==12:sag_max=maxf(sag_max,absf(center.y-(v0.y+v1.y)*.5+sag))
					else:socket_max=maxf(socket_max,center.distance_to(v0 if j==0 else v1))
			checked[k]=true
		if i%25==0:await process_frame
	assert(checked.size()==225 and towers.size()==227 and socket_max<.005 and sag_max<.001)
	print("Grid OK: ",towers.size()," towers, ",checked.size()*6," lines. Max socket distance (m) ",socket_max,", midpoint sag error (m) ",sag_max)
	sea.tick(Vector3(100,1,100),300.)
	await process_frame
	await process_frame
	assert(sea.get_child_count()==0)
	print("Unload OK")
	site.queue_free()
	await process_frame
	quit()

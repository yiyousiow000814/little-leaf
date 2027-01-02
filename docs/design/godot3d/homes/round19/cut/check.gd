extends SceneTree
## Probe the coarse-shell trimesh, including the former water gap. No renderer.
const Cut = preload("res://terrain/outland/southcut.gd")
func _initialize():
	call_deferred("test")

func test():
	var cut:=Cut.new()
	root.add_child(cut)
	cut.focus(60.)
	await physics_frame
	await physics_frame
	var query:=cut.get_world_3d().direct_space_state
	var hits:=0
	var gap:=0.
	var slope:=0.
	for st in 81:
		var t:=st/80.
		var base:=Vector3(6371.958,62.932,10581.146).lerp(Vector3(6368.297,62.140,10588.410),t)
		for across in [.45,1.13,1.88]:
			var p:Vector3=base+Vector3(.85,0,.53)*across
			var sample:=query.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.3,p-Vector3.UP*.18))
			if sample.is_empty():
				push_error("Missing step at "+str(p))
				quit(1)
				return
			hits+=1
			gap=maxf(gap,absf(sample.position.y-p.y))
			slope=maxf(slope,Vector3.UP.angle_to(sample.normal))
	var walls:=0
	for k in range(1,15):
		var t:=k/15.
		var p:=Vector3(6373.,62.7,10596.6).lerp(Vector3(6358.5,59.8,10621.),t)
		var face:=query.intersect_ray(PhysicsRayQueryParameters3D.create(p,p+Vector3(.85,0,.53)*12.))
		if not face.is_empty():walls+=1
	print("Ramp samples=",hits," max vertical residual=",gap," max pitch (deg)=",rad_to_deg(slope)," retaining face hits=",walls)
	quit(0 if hits==243 and gap<.03 and slope<.15 and walls==14 else 1)

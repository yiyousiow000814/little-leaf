extends RefCounted
## 13211's boardwalk sits above the surveyed soil. At spawn only, check
## the actual planks against their loaded collision before placing the feet.
static func on_boardwalk(walker, places:Node3D) -> bool:
	var foot:Vector3=walker.foot
	if not Rect2(7989.72,7802.28,10.84,3.86).has_point(Vector2(foot.x,foot.z)):
		return false
	if foot.y<65.4 or foot.y>66.32:return false
	var fp:=FileAccess.open("res://town/leaf/earth00.bin",FileAccess.READ)
	fp.seek(8225074)
	var deck:=preload("res://terrain/places/lookout.gd").block(fp).to_vector3_array()
	var origin:=Vector3(foot.x,66.4,foot.z)
	for i in range(0,deck.size(),3):
		var at=Geometry3D.ray_intersects_triangle(origin,Vector3.DOWN,deck[i],deck[i+1],deck[i+2])
		if at==null:continue
		var lift:float=at.y-foot.y
		if lift<.17 or lift>.60:return false
		var ray:=PhysicsRayQueryParameters3D.create(origin,at-Vector3.UP*.015,8)
		var hit:=places.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty() or hit.normal.y<.94 or not places.is_ancestor_of(hit.collider):return false
		if hit.position.distance_to(at)>.005 or walker.barrier(hit.position):return false
		walker.foot=hit.position
		walker.world.cam.position=walker.foot+walker.EYE*Vector3.UP
		walker.spawn_retry=0.
		return true
	return false

extends SceneTree
var records:Array=[]
var missing:Array=[]
func _initialize():call_deferred("run")
func shape(parent:StaticBody3D,path:String,offset:=Vector3.ZERO):
	var tri:=FileAccess.get_file_as_bytes(path).to_vector3_array()
	assert(not tri.is_empty() and tri.size()%3==0)
	var s:=ConcavePolygonShape3D.new();s.backface_collision=true;s.set_faces(tri)
	var n:=CollisionShape3D.new();n.position=offset;n.shape=s;parent.add_child(n)
func hit(p:Vector3,layer:int)->Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.55,p-Vector3.UP*.55,layer)
	q.hit_back_faces=true
	var r:=root.get_world_3d().direct_space_state.intersect_ray(q)
	if r.is_empty():return {}
	return {"y":r.position.y,"normal_y":r.normal.y,"shape":r.shape}
func run():
	# Exactly mirror the production road_kit collision transform:
	# authored local mesh, absolute clipped-road bridge at -site.
	var site:=Vector3(14750.,0.,6870.)
	var c:=StaticBody3D.new();c.collision_layer=8;c.collision_mask=0
	c.position=site
	shape(c,"res://author-collision-local.bin")
	shape(c,"res://walk-absolute.bin",-site)
	root.add_child(c)
	var v:=StaticBody3D.new();v.collision_layer=16;v.collision_mask=0
	# Independent diagnostic layer only, source visual road faces converted
	# to world coordinates (never added to production collision).
	shape(v,"res://bore-asphalt-world.bin")
	shape(v,"res://paving-asphalt-world.bin")
	root.add_child(v)
	for i in 3:await physics_frame
	var center:=Vector2(14556.695,6790.571)
	var along:=Vector2(.8021,.5972).normalized()
	var perp:=Vector2(-along.y,along.x)
	var max_gap:=0.;var max_step:=0.;var max_vis_step:=0.
	for u in [-2.6,-1.8,0.,1.8,2.6]:
		var prev:Variant=null;var prev_v:Variant=null
		for i in 641:
			var s:float=-8.+i*.025
			var xz:=center+along*s+perp*float(u)
			var p:=Vector3(xz.x,133.097+s*.1035,xz.y)
			var a:=hit(p,8);var b:=hit(p,16)
			var valid:bool=not a.is_empty() and not b.is_empty() and absf(a.normal_y)>.48 and absf(b.normal_y)>.48
			if not valid:missing.append({"s":s,"u":u,"actual":a,"visual":b})
			else:
				max_gap=maxf(max_gap,absf(a.y-b.y))
				if prev!=null:max_step=maxf(max_step,absf(a.y-prev))
				if prev_v!=null:max_vis_step=maxf(max_vis_step,absf(b.y-prev_v))
				prev=a.y;prev_v=b.y
			records.append({"s":s,"u":u,"physical":a,"visual":b})
	FileAccess.open("res://native-rays.json",FileAccess.WRITE).store_string(JSON.stringify({"samples":records.size(),"misses":missing,"max_vis_phys_m":max_gap,"max_adjacent_physical_step_m":max_step,"max_adjacent_visual_step_m":max_vis_step,"rows":records}))
	print("NATIVE source road support ",records.size()-missing.size(),"/",records.size()," missing ",missing.size()," max vis/phys ",max_gap," max 25mm physical delta ",max_step," visual delta ",max_vis_step)
	quit(0 if missing.is_empty() else 1)

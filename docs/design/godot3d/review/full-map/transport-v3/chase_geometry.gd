extends SceneTree
# Diagnostic only: original production tree model, actual survey transform,
# stock chase rod; no live camera/physics/vehicle/shader change.
const Grove = preload("res://look/grove_town.gd")
const Crops = preload("res://wheat/crops.gd")
const STEM := Vector3(24562.55,28.279,6491.9)
const CAR := Vector3(24557.35,28.31133,6492.05)
const BACK := Vector3(.99995,-.010004,.000387)
const WIND_CENTER_BOUND := .20*sqrt(1.+.32*.32)
var rigid := PackedVector3Array()
var centres := PackedVector3Array()
var sizes := PackedFloat32Array()
var spins := PackedFloat32Array()
func _initialize():
	call_deferred("run")
func prep(mesh: ArrayMesh, pose: Transform3D):
	for s in mesh.get_surface_count():
		var a := mesh.surface_get_arrays(s)
		var p:PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var c = a[Mesh.ARRAY_CUSTOM0]
		if c==null or c.size()==0:
			var ids=a[Mesh.ARRAY_INDEX]
			if ids==null or ids.size()==0:
				for v in p:rigid.append(pose*v-CAR)
			else:
				for id in ids:rigid.append(pose*p[id]-CAR)
			continue
		assert(p.size()%6==0)
		for k in range(0,p.size(),6):
			assert(p[k].distance_to(p[k+5])<.0001)
			var rx:=absf(c[k*4])*pose.basis.x.length()
			var ry:=absf(c[k*4+1])*pose.basis.x.length()
			assert(is_equal_approx(rx,ry))
			centres.append(pose*p[k]-CAR)
			sizes.append(rx)
			spins.append(c[k*4+3])
func wood_hit(a:Vector3,b:Vector3)->float:
	var t:=INF
	for j in range(0,rigid.size(),3):
		var h=Geometry3D.segment_intersects_triangle(a,b,rigid[j],rigid[j+1],rigid[j+2])
		if h!=null:t=minf(t,a.distance_to(h))
	return t
func envelope_hit(a:Vector3,b:Vector3,pad:float)->float:
	var d:=b-a
	var l:=d.length()
	var u:=d/l
	var t:=INF
	for i in centres.size():
		var m:=a-centres[i]
		var r:=sizes[i]*sqrt(2.)+pad
		var c:=m.length_squared()-r*r
		if c<=0.:return 0.
		var v:=m.dot(u)
		var disc:=v*v-c
		if disc<0.:continue
		var e:float=-v-sqrt(disc)
		if e>=0. and e<=l:t=minf(t,e)
	return t
func quads_hit(a:Vector3,b:Vector3,basis:Basis,im:Image)->Dictionary:
	# Camera-facing calm cards in the exact original main-camera basis.
	# Shader expands vertices with custom offsets+spin; texture sampled
	# nearest here (not a substitute for real mipmapped GPU output).
	var t0:=INF
	var t1:=INF
	var hit0:=0
	var hit1:=0
	var n:=basis.z
	var d:=b-a
	var denom:=d.dot(n)
	var length:=d.length()
	for i in centres.size():
		var t:float=(centres[i]-a).dot(n)/denom
		if t<0. or t>1.:continue
		var p:=a+d*t-centres[i]
		var local:=Vector2(p.dot(basis.x),p.dot(basis.y)).rotated(-spins[i])
		var r:=sizes[i]
		if absf(local.x)>r or absf(local.y)>r:continue
		hit0+=1
		t0=minf(t0,t*length)
		var uv:=Vector2(.5+.5*local.x/r,.5-.5*local.y/r)
		var px:=Vector2i(clampi(int(uv.x*im.get_width()),0,im.get_width()-1),clampi(int(uv.y*im.get_height()),0,im.get_height()-1))
		if im.get_pixelv(px).a>=.42:
			hit1+=1
			t1=minf(t1,t*length)
	return {"quad_hits":hit0,"first_quad_m":finite(t0),"alpha_nearest_hits":hit1,"first_alpha_nearest_m":finite(t1)}
func finite(t:float):
	return t if is_finite(t) else null
func median(v:Array)->float:
	v.sort()
	return float(v[v.size()/2])
func quant(v:Array,q:float)->float:
	v.sort()
	return float(v[mini(v.size()-1,int((v.size()-1)*q))])
func route(a:Vector3,b:Vector3,pad:float)->Dictionary:
	return {"wood_m":finite(wood_hit(a,b)), "cards_conservative_m":finite(envelope_hit(a,b,pad))}
func run():
	var crops=Crops.new()
	var g=Grove.new()
	var variant=posmod(hash(Vector2(24513.77,6514.57)),4)
	var begin:=Time.get_ticks_usec()
	var mesh=Grove.fit(g.model(crops,"round",variant,false))
	var build:=Time.get_ticks_usec()-begin
	var xform:=Transform3D(Basis(Vector3.UP,3.544).scaled(Vector3(1.48,3.9,1.48)),STEM)
	var stage:=Node3D.new()
	root.add_child(stage)
	var m:=MultiMesh.new()
	m.transform_format=MultiMesh.TRANSFORM_3D
	m.instance_count=1
	m.mesh=mesh
	m.set_instance_transform(0,xform)
	var node:=MultiMeshInstance3D.new()
	node.multimesh=m
	stage.add_child(node)
	var renderer_readback:=node.global_transform*m.get_instance_transform(0)
	# Headless dummy renderer exposes identity despite set_instance_transform.
	# For this diagnostic use exact CPU source pose without claiming readback.
	var actual:=node.global_transform*xform
	begin=Time.get_ticks_usec()
	prep(mesh,actual)
	var prep_us:=Time.get_ticks_usec()-begin
	print("SOURCE POSE ",actual," HEADLESS MMI READBACK ",renderer_readback)
	var target:=CAR+Vector3.UP*1.02
	var eye:=target+BACK*5.65+Vector3.UP*1.53
	var aim:=target-BACK*.45
	var basis:=Transform3D(Basis.IDENTITY,eye).looking_at(aim,Vector3.UP).basis
	var a:=target-CAR
	var b:=eye-CAR
	var im:=Image.load_from_file("res://look/leaf.png")
	var ray:=PhysicsRayQueryParameters3D.create(target,eye,25)
	await physics_frame
	await physics_frame
	var space:=stage.get_world_3d().direct_space_state
	var phys25:=space.intersect_ray(ray).is_empty()
	ray.collision_mask=0xffffffff
	var physall:=space.intersect_ray(ray).is_empty()
	# Measure the original fixed rod, not a suggested final camera pose.
	var calm:=route(a,b,0.)
	var windy:=route(a,b,WIND_CENTER_BOUND)
	var miss:=route(a+Vector3(0,0,4),b+Vector3(0,0,4),WIND_CENTER_BOUND)
	var samples:=[]
	var sample_checks:=0.
	for i in 1000:
		var t:=Time.get_ticks_usec()
		var h:=minf(wood_hit(a,b),envelope_hit(a,b,WIND_CENTER_BOUND))
		samples.append(Time.get_ticks_usec()-t)
		if is_finite(h):sample_checks+=h
	var data:={
		"variant":variant,"wood_triangles":rigid.size()/3,"cards":centres.size(),
		"model_build_us":build,"prepared_arrays_us":prep_us,"prepared_bytes":rigid.size()*12+centres.size()*12+sizes.size()*4+spins.size()*4,
		"rod_length_m":a.distance_to(b),"eye_from_car_m":b.length(),
		"headless_mmi_transform_readback_matches_source":renderer_readback.is_equal_approx(actual),
		"raw_camera_mask25_empty":phys25,"raw_camera_all_mask_empty":physall,
		"actual_bodies":node.find_children("*","CollisionObject3D",true,false).size(),
		"calm_exact_billboard_intersections":quads_hit(a,b,basis,im),
		"calm_sphere_envelope":calm,"conservative_max_wind_sphere_envelope":windy,"wind_center_pad_bound_m":WIND_CENTER_BOUND,
		"shifted_4m_lateral_nohit_control":miss,
		"query_1000_us_p50":median(samples),"query_1000_us_p95":quant(samples,.95),"query_1000_checksum":sample_checks,
		"scope":"isolated single actual model/instance; no full map acceleration or native frame-time claim"
	}
	print("CHASE_GEOMETRY ",JSON.stringify(data))
	var ok:bool=variant==0 and rigid.size()/3==334 and centres.size()==544 and phys25 and physall and miss.wood_m==null and miss.cards_conservative_m==null and calm.cards_conservative_m!=null and windy.cards_conservative_m!=null and windy.cards_conservative_m<=calm.cards_conservative_m
	print("CHASE_CHECK ",ok)
	stage.queue_free()
	crops.free()
	g=null
	mesh=null
	Grove.Cards.release()
	await process_frame
	quit(0 if ok else 1)

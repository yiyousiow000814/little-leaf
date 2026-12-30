extends RefCounted
## The aft and wheelhouse doors both open towards the stern (-X).
## Local hinge pivots are supplied by the GLB. Door motion, including
## reflected meshes and collision, inherits pitch and roll from the boat.
const RANGE := 15.
var root:Node3D
var shell:Node3D
var cabin:Node3D
var proxy:Node3D
var doors:Array=[]
var cloth:Dictionary
var fabrics:Array=[]

func fit(parent:Node3D,mats:Dictionary):
	root=parent
	shell=root.get_child(0)
	cloth=mats
	proxy=shell.get_node("里面_简")
	for key in ["门_左","门_右","门_后","门_驾驶室"]:
		var panel:MeshInstance3D=shell.get_node(key)
		var box:=panel.get_aabb()
		var body:=AnimatableBody3D.new()
		body.collision_layer=8
		body.collision_mask=0
		body.sync_to_physics=false
		# The handle projects 40 mm beyond the panel only at waist height.
		# Expanding the entire leaf to its depth blocks a 75 degree opening.
		for surface in panel.mesh.get_surface_count():
			var points:PackedVector3Array=panel.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
			var bounds:=AABB(points[0],Vector3.ZERO)
			for point in points:bounds=bounds.expand(point)
			var hit:=CollisionShape3D.new()
			var shape:=BoxShape3D.new()
			shape.size=bounds.size.max(Vector3.ONE*.002)
			hit.position=bounds.get_center()
			hit.shape=shape
			body.add_child(hit)
		panel.add_child(body)
		var copies:=root.find_children(key+"*","MeshInstance3D",true,false)
		doors.append({"panels":copies,"origin":panel.position,"centre":panel.position+box.get_center(),
			"slide":box.size.x>box.size.z,"phase":0.,"open":false})

func approach(eye:Vector3):
	var dist:=eye.distance_to(root.global_position)
	if cabin:
		if dist<RANGE+2.:return
		for mat in fabrics:cloth.erase(mat)
		fabrics.clear()
		cabin.queue_free()
		cabin=null
		proxy.show()
	elif dist<=RANGE:
		cabin=load("res://terrain/boats/cabin.scn").instantiate()
		root.add_child(cabin)
		proxy.hide()
		for m in cabin.find_children("*","MeshInstance3D",true,false):
			for i in m.mesh.get_surface_count():
				var mat=m.mesh.surface_get_material(i)
				if mat.resource_name=="cloth":
					cloth[mat]=true
					fabrics.append(mat)

func toggle(eye:Vector3,direction:Vector3)->bool:
	if not cabin:return false
	var at:=root.to_local(eye)
	var best:=2.45
	var chosen:Dictionary={}
	for d in doors:
		var delta:Vector3=root.global_basis*(d.centre-at)
		var dist:=delta.length()
		var facing:=direction.dot(delta.normalized())
		if facing<.32 or dist>2.:continue
		var score:=dist+.65*(1.-facing)
		if score<best:
			chosen=d
			best=score
	if chosen.is_empty():return false
	chosen.open=not chosen.open
	return true

func step(dt:float,eye:Vector3):
	var local:=root.to_local(eye)
	for d in doors:
		var target:=1. if d.open else 0.
		if d.phase==target:continue
		if not d.open:
			var gap:Vector3=local-d.centre
			if absf(gap.y)<1.4 and (absf(gap.z)<.43 and absf(gap.x)<.86 if d.slide else gap.x> -1.24 and gap.x<.34 and absf(gap.z)<.8):
				d.open=true
				continue
		d.phase=move_toward(d.phase,target,dt/(.82 if d.slide else .67))
		var f:=smoothstep(0.,1.,d.phase)
		for panel in d.panels:
			if d.slide:panel.position=d.origin+Vector3.RIGHT*1.07*f
			else:panel.rotation.y=deg_to_rad(-77.5)*f

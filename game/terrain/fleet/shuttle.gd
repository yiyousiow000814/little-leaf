extends StaticBody3D
## Only attached inside the walking radius. Parked buses elsewhere share the
## original closed mesh and materials. Keep the step wells in both colliders.
var seats:Array
var amount:=0.
var car:MeshInstance3D
var shell:CollisionShape3D
var closed:Shape3D
var opened:Shape3D
var finishes=[]

func _ready():
	car=get_parent()
	seats=car.get_meta("passenger_seats")
	shell=get_child(0)
	closed=shell.shape
	add_to_group("walkable_shuttles")

func _exit_tree():
	if is_instance_valid(car) and not car.is_queued_for_deletion():release_paint()

func release_paint():
	for i in finishes.size():
		if car.get_surface_override_material(i)==finishes[i]:car.set_surface_override_material(i,null)
	finishes.clear()

func open_shape():
	if opened:return opened
	var mesh=car.mesh
	if mesh.has_meta("shuttle_open"):return mesh.get_meta("shuttle_open")
	var faces=PackedVector3Array()
	for i in mesh.get_surface_count():
		var arrays=mesh.surface_get_arrays(i)
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var joints:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
		for j in vertices.size():
			var joint=joints[j]
			if joint.x<-.5:
				vertices[j]+=Vector3(-.162+.135*(joint.x+1.),0.,joint.y)
		for j in arrays[Mesh.ARRAY_INDEX]:faces.append(vertices[j])
	var shape=ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(faces)
	mesh.set_meta("shuttle_open",shape)
	return shape

func approach(foot:Vector3,delta:float):
	var p=car.to_local(foot)
	var distance=INF
	for gate in car.get_meta("shuttle_gates"):
		distance=minf(distance,absf(p.z-(gate[0]+gate[1])*.5))
	var nearby=p.x<.45 and p.x> -3.2 and absf(p.y)<1.12 and distance<1.69
	if amount==0. and not nearby:return
	amount=move_toward(amount,1. if nearby else 0.,delta*1.25)
	if amount==0.:
		release_paint()
		return
	if finishes.is_empty():
		for i in car.mesh.get_surface_count():
			var finish=car.mesh.surface_get_material(i).duplicate()
			car.set_surface_override_material(i,finish)
			finishes.append(finish)
	for i in finishes.size():
		var base=car.mesh.surface_get_material(i)
		for key in ["day_sky","day_ground","evening"]:
			finishes[i].set_shader_parameter(key,base.get_shader_parameter(key))
		finishes[i].set_shader_parameter("gate_open",amount)
	# Hold the closed collision until the leaves are clear of both doorways.
	if amount==1. and shell.shape==closed:
		opened=open_shape()
		shell.shape=opened
	elif amount<1. and shell.shape!=closed:shell.shape=closed

func closest(foot:Vector3):
	var p=car.to_local(foot)
	if absf(p.x)>.53 or absf(p.y-.511)>.135:return null
	var best=null
	var score=1.06
	for seat in seats:
		var d=Vector2(seat[0]-p.x,seat[2]-p.z).length()
		if d<score:
			score=d
			best=seat
	return best

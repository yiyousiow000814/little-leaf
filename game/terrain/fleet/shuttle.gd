extends StaticBody3D
## Only attached inside the walking radius. Parked buses elsewhere share the
## original closed mesh and materials. Keep the deck active while doors move.
var seats:Array
var amount:=0.
var linger:=0.
var car:MeshInstance3D
var shell:CollisionShape3D
var closed:Shape3D
var opened:Shape3D
var finishes=[]

func _ready():
	car=get_parent()
	seats=car.get_meta("passenger_seats")
	var mesh=car.mesh
	if not mesh.has_meta("shuttle_shapes"):
		mesh.set_meta("shuttle_shapes",build_shapes(mesh))
	var shapes=mesh.get_meta("shuttle_shapes")
	get_child(0).shape=shapes[0]
	closed=shapes[1]
	opened=shapes[2]
	var door_body=StaticBody3D.new()
	door_body.collision_layer=collision_layer
	door_body.collision_mask=collision_mask
	shell=CollisionShape3D.new()
	shell.shape=closed
	door_body.add_child(shell)
	add_child(door_body)
	add_to_group("walkable_shuttles")

func _exit_tree():
	if is_instance_valid(car) and not car.is_queued_for_deletion():release_paint()

func release_paint():
	for i in finishes.size():
		if car.get_surface_override_material(i)==finishes[i]:car.set_surface_override_material(i,null)
	finishes.clear()

func build_shapes(mesh:Mesh):
	var fixed=PackedVector3Array()
	var shut=PackedVector3Array()
	var slid=PackedVector3Array()
	for i in mesh.get_surface_count():
		var arrays=mesh.surface_get_arrays(i)
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var joints:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		for j in indices:
			var joint=joints[j]
			if joint.x<-.5:
				shut.append(vertices[j])
				slid.append(vertices[j]+Vector3(-.162+.135*(joint.x+1.),0.,joint.y))
			else:fixed.append(vertices[j])
	var shapes=[]
	for faces in [fixed,shut,slid]:
		var shape=ConcavePolygonShape3D.new()
		shape.backface_collision=true
		shape.set_faces(faces)
		shapes.append(shape)
	return shapes

# The grip point is local to the bus. Measure reach from the nearer shoulder.
func grip_at(foot:Vector3,height:float):
	var p=car.to_local(foot)
	if absf(p.x)>.53 or absf(p.y-.517)>.11:return null
	var shoulder=p+Vector3.UP*(height*.81)
	var best=null
	var reach=height*.43
	for loop in car.get_meta("shuttle_grips"):
		var target=Vector3(loop[0],loop[1],loop[2])
		var distance=arm_span(shoulder,target)
		if distance<reach:
			best=target
			reach=distance
	# A door pillar is also usable in the high-clearance cabin without loops.
	for pair in car.get_meta("shuttle_gates"):
		for z in pair:
			var target=Vector3(car.get_meta("pole_x"),clampf(p.y+height*.685,1.6,1.84),z)
			var distance=arm_span(shoulder,target)
			if distance<reach:
				best=target
				reach=distance
	return best

func arm_span(shoulder:Vector3,target:Vector3)->float:
	var delta=target-shoulder
	delta.x=absf(delta.x)-.17
	return delta.length()

func approach(foot:Vector3,delta:float):
	var p=car.to_local(foot)
	var distance=INF
	for gate in car.get_meta("shuttle_gates"):
		distance=minf(distance,absf(p.z-(gate[0]+gate[1])*.5))
	# Dwell after a passenger steps off. Re-entering the landing while
	# closing reverses the slide at its current position.
	var nearby=p.x<.34 and p.x> -3.2 and absf(p.y)<1.12 and distance<1.39
	linger=.84 if nearby else maxf(linger-delta,0.)
	if amount==0. and linger==0.:return
	var previous=amount
	amount=move_toward(amount,1. if linger>0. else 0.,delta*(1.25 if nearby else .91))
	if previous==1. and amount<1.:shell.shape=closed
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
		shell.shape=opened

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

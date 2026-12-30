extends RefCounted
## Only nearby collision groups are cooked. The visual meshes also contain
## light fixtures and portal stonework that walkers never touch.
var groups: Array = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/walk.json"))
var bodies := {}
var last := Vector3.INF

func focus(parent: Node3D, eye: Vector3):
	if eye.distance_squared_to(last)<16.:
		return
	last=eye
	for i in groups.size():
		var row: Array=groups[i]
		var center := Vector3(row[0],row[1],row[2])
		var d := eye.distance_squared_to(center)
		if bodies.has(i):
			if d>46.*46.:
				bodies[i].queue_free()
				bodies.erase(i)
		elif d<30.*30.:
			var volume := ConcavePolygonShape3D.new()
			volume.backface_collision=true
			volume.set_faces(PackedFloat32Array(row[3]).to_byte_array().to_vector3_array())
			var collision := CollisionShape3D.new()
			collision.shape=volume
			var body := StaticBody3D.new()
			body.position=center
			body.collision_layer=8
			body.collision_mask=0
			body.add_child(collision)
			parent.add_child(body)
			bodies[i]=body

extends "res://terrain/leafcar/occupant.gd"
## QA only. Reuse the town sample bear at its native scale. Bend the
## forearms from the driving pose to the lap. Let the lower legs hang below the knees.
func _ready():
	super()
	var part=get_node("Seated")
	var arrays=part.mesh.surface_get_arrays(0)
	var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var colors:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
	for i in points.size():
		var p=points[i]
		if p.z<-.296 and p.y<.729 and colors[i].r<.42:
			var knee=Vector3(.34,.633,-.392)
			var lower=Basis(Vector3.RIGHT,-.587*smoothstep(.303,.494,-p.z))
			points[i]=knee+lower*(p-knee)
			normals[i]=lower*normals[i]
			continue
		if colors[i].r<.85 or p.z>-.19:continue
		var side=signf(p.x-.34)
		var amount=smoothstep(.19,.35,-p.z)
		var elbow=Vector3(.34+side*.186,.793,-.222)
		var bend=Basis(Vector3.UP,side*.281*amount)*Basis(Vector3.RIGHT,-.615*amount)
		points[i]=elbow+bend*(p-elbow)
		normals[i]=bend*normals[i]
	arrays[Mesh.ARRAY_VERTEX]=points
	arrays[Mesh.ARRAY_NORMAL]=normals
	part.mesh=ArrayMesh.new()
	part.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)

func place(bus):
	var seat=bus.get_meta("passenger_seats")[4]
	position=Vector3(seat[0]-.34,seat[1]-.515,seat[2]-.108)
	bus.add_child(self)

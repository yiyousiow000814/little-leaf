extends RefCounted
## 3547. Fold the two existing leaves back along the inside of the wall.
## The archive starts each leaf in the middle of its masonry pier. Hang
## it off the courtyard face instead. Keep the latch, braces and boards
## together, and rotate their normals in the same frame as the collision.
static func fold(packet:Array):
	var v:PackedVector3Array=packet[0].to_vector3_array()
	var n:PackedVector3Array=packet[1].to_vector3_array()
	if v.size()!=6480 or absf(v[366*3].distance_to(v[442*3])-3.29)>.01:
		push_error("Check 3547 gate bank")
		return
	var inward=Vector3(.2173,0.,.9761).normalized()
	for first in [366*3,442*3]:
		var pivot=v[first]
		var turn=Basis(Vector3.UP,-1.34 if first==366*3 else 1.34)
		for i in range(first,first+40*3):
			v[i]=pivot+inward*.196+turn*(v[i]-pivot)
			n[i]=turn*n[i]
	packet[0]=v.to_byte_array()
	packet[1]=n.to_byte_array()

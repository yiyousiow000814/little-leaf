extends RefCounted
## The original coastal archives baked a second, triangular skin over the
## lime. Remove it after the indexed door cuts, including fragments assigned
## to a leaf. The plaster itself keeps the trowel finish from surface_life.
const CHIP = 0xc4ae88

# The legacy cut left the bottom 31 mm of some 1 m doors on the fixed
# wall. Keep the triangle indices used by the facade finish, recess the
# remnant and bridge the gap with a bevelled stone threshold.
static func threshold(data:Array, gate:Array) -> bool:
	if gate[6]!=1. or gate[8]!=0 or data[0].is_empty():return false
	var at:=Vector3(gate[1],gate[2],gate[3])
	var x:=Vector3(gate[4],0,gate[5]).normalized()
	var z:=x.cross(Vector3.UP)
	var pts:PackedVector3Array=data[0].to_vector3_array()
	var marks:=PackedInt32Array()
	var low:=1.
	var high:=-1.
	for i in pts.size():
		var d:=pts[i]-at
		if d.y<.0307 or d.y>.034 or absf(d.dot(z)+.105)>.034:continue
		var u:=d.dot(x)
		if absf(u)>.49:continue
		marks.append(i)
		low=minf(low,u)
		high=maxf(high,u)
	if low>-.48 or high<.48 or marks.size()<12:return false
	for i in marks:pts[i].y=at.y+.012
	data[0]=pts.to_byte_array()
	var section:=[Vector2(.014,-.025),Vector2(.014,.021),Vector2(.005,.028),Vector2(-.158,.028),Vector2(-.167,.021),Vector2(-.167,-.025)]
	var positions:=PackedVector3Array()
	var normals:=PackedVector3Array()
	var colors:=PackedColorArray()
	for i in range(1,section.size()):
		var a:Vector2=section[i-1]
		var b:Vector2=section[i]
		var n:Vector3=(z*(b.y-a.y)-Vector3.UP*(b.x-a.x)).normalized()
		for j in [0,2,1,1,2,3]:
			var p:Vector2=a if j<2 else b
			positions.append(at+x*(.501 if j%2 else -.501)+z*p.x+Vector3.UP*p.y)
			normals.append(n)
			colors.append(Color("ae9272"))
	for i in 3:data[i].append_array([positions,normals,colors][i].to_byte_array())
	return true


static func remove_chips(data:Array) -> int:
	if data.is_empty() or data[0].is_empty():
		return 0
	var colors:PackedColorArray = data[2].to_color_array()
	var keep = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start := 0
	var removed := 0
	for i in range(0,colors.size(),3):
		if colors[i].to_rgba32() >> 8 != CHIP:
			continue
		if colors[i+1] != colors[i] or colors[i+2] != colors[i]:
			continue
		if start < i:
			for c in 3:
				var stride := 16 if c==2 else 12
				keep[c].append_array(data[c].slice(start*stride,i*stride))
		start = i+3
		removed += 1
	if removed:
		for c in 3:
			var stride := 16 if c==2 else 12
			keep[c].append_array(data[c].slice(start*stride))
			data[c] = keep[c]
	return removed

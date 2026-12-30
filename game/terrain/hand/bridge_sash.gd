extends RefCounted
## Joinery records for 11735–11744. The export capped every sash with a
## solid white quad, 20 mm behind the outer pane. Keep the outer returns
## and both muntins, opening the centre on both sides of the timber.
const BANKS={
	1355943:[3126,28],1387020:[1566,16],1422548:[3246,30],
	1456501:[1896,16],1483005:[1506,15],1508416:[1884,14],
	1537065:[2121,17],1573091:[3396,27],1606652:[1887,16],1634329:[1566,16]
}

static func open_frames(key:int,packet:Array):
	if not BANKS.has(key):return
	var bank=BANKS[key]
	var v:PackedVector3Array=packet[0].to_vector3_array()
	var n:PackedVector3Array=packet[1].to_vector3_array()
	var c:PackedColorArray=packet[2].to_color_array()
	var tail=v.size()
	var total=tail+bank[1]*(4*3-1)*6
	v.resize(total)
	n.resize(total)
	c.resize(total)
	for index in bank[1]:
		var k:int=bank[0]+90*index
		var side:Vector3=v[k+1]-v[k]
		var up:Vector3=v[k+5]-v[k]
		if side.length()<.91 or side.length()>1.05 or up.y<.87 or up.y>1.34 or v[k+2]!=v[k+4]:
			push_error("Recheck Bridge Lane sash "+str(key))
			return
		var outer=[v[k],v[k+1],v[k+2],v[k+5]]
		var normal=n[k]
		var shade=c[k]
		var back=normal*.05
		var inset=[]
		for i in 4:
			inset.append(outer[i]+side.normalized()*(.09 if i in [0,3] else -.09)+Vector3.UP*(.09 if i<2 else -.09))
		for i in 4:
			var j=(i+1)%4
			var a:Vector3=outer[i]
			var b:Vector3=outer[j]
			var p:Vector3=inset[i]
			var q:Vector3=inset[j]
			var toward:Vector3=(outer[(i+3)%4]-a).normalized()
			for face in [[a,b,q,p,normal],[p,q,q+back,p+back,toward],[p+back,q+back,b+back,a+back,-normal]]:
				var start:int=tail
				if i==0 and face[4]==normal:
					start=k
				else:
					tail+=6
				for corner in [0,1,2,0,2,3]:
					v[start]=face[corner]
					n[start]=face[4]
					c[start]=shade
					start+=1
	assert(tail==total)
	packet[0]=v.to_byte_array()
	packet[1]=n.to_byte_array()
	packet[2]=c.to_byte_array()

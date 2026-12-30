extends RefCounted

# Existing lobby shell is 830 mm high relative to both the western
# concourse and #740. Adjust its top without moving the feet of the piers.
const HALL := [32858442,32859898,32862719]
const EAST := [32872332,32874489]
const WEST := [32357297,32356118,32354864,32356643]

static func fit(source:String,offset:int,g:Array,moving:Dictionary):
	# The uphill exit of the railway leaves 8 mm between the contact
	# line and the soffit. Thin the deck locally, without moving the road.
	if source=="town/fogport/town_traffic00.bin" and offset==2092717:
		var xyz:PackedVector3Array=g[0].to_vector3_array()
		for i in xyz.size():
			var pt:=xyz[i]
			if pt.y<20. or pt.y>20.6:continue
			var v:=pt.x-24468.+.19*(pt.z-13479.)
			xyz[i].y+=.25*(1.-smoothstep(3.,6.5,absf(v)))
		g[0]=xyz.to_byte_array()
		return
	# A pair of complete parapet skirts below the harbour overpass
	if source=="town/fogport/fixtures00.bin" and offset==2951138:
		var xyz:PackedVector3Array=g[0].to_vector3_array()
		for i in xyz.size():
			var pt:=xyz[i]
			if absf(pt.z-13485.)>9.:continue
			if absf(pt.x-24468.4+.13*(pt.z-13479.))<4.4 and pt.y<20.85:
				xyz[i].y=20.85
		g[0]=xyz.to_byte_array()
		return
	if source!="town/leaf/houses00.bin":return
	if offset==32859509:
		var deck:=FileAccess.open("res://terrain/places/leafhall.bin",FileAccess.READ)
		for i in 3:
			var size:=deck.get_32()
			g[i]=deck.get_buffer(deck.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
		return
	if offset in HALL:
		moving.erase("leaf:1550")
		moving.erase("leaf:1550:right")
		var p:PackedVector3Array=g[0].to_vector3_array()
		for i in p.size():
			if p[i].y>70.1:p[i].y-=.83
		g[0]=p.to_byte_array()
	if offset in EAST or offset in HALL:
		opening(g,Vector3(9353.04,68.65,7107.9),Vector3(9355.61,71.72,7110.65))
	if offset in WEST or offset in HALL:
		opening(g,Vector3(9310.56,70.04,7105.1),Vector3(9311.85,73.06,7112.9))

# Cut the doorway in the finished wall, keeping detached doors, frames and
# window materials intact. Each split interpolates the full vertex record.
static func opening(g:Array,lo:Vector3,hi:Vector3):
	var p:PackedVector3Array=g[0].to_vector3_array()
	var n:PackedVector3Array=g[1].to_vector3_array()
	var c:PackedColorArray=g[2].to_color_array()
	var out:=[PackedVector3Array(),PackedVector3Array(),PackedColorArray()]
	for j in range(0,p.size(),3):
		var l:=p[j].min(p[j+1]).min(p[j+2])
		var r:=p[j].max(p[j+1]).max(p[j+2])
		if r.x<=lo.x or r.y<=lo.y or r.z<=lo.z or l.x>=hi.x or l.y>=hi.y or l.z>=hi.z:
			for k in range(j,j+3):
				out[0].append(p[k])
				out[1].append(n[k])
				out[2].append(c[k])
			continue
		var poly:=[[p[j],n[j],c[j]],[p[j+1],n[j+1],c[j+1]],[p[j+2],n[j+2],c[j+2]]]
		for i in 6:
			if poly.size()<3:break
			var axis:=i%3
			var sign:=1. if i<3 else -1.
			var plane:float=lo[axis] if i<3 else hi[axis]
			var a=poly[-1]
			var last:float=sign*(a[0][axis]-plane)
			var inside:=[]
			var outside:=[]
			for b in poly:
				var d:float=sign*(b[0][axis]-plane)
				if last*d<0.:
					var t:=last/(last-d)
					var edge:=[a[0].lerp(b[0],t),a[1].lerp(b[1],t),a[2].lerp(b[2],t)]
					inside.append(edge)
					outside.append(edge)
				if d<=0.:outside.append(b)
				if d>=0.:inside.append(b)
				a=b
				last=d
			for k in range(2,outside.size()):
				for vertex in [outside[0],outside[k-1],outside[k]]:
					for ch in 3:out[ch].append(vertex[ch])
			poly=inside
	for i in 3:g[i]=out[i].to_byte_array()

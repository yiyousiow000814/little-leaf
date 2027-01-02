extends RefCounted
## A hall is built once in the terrain worker, before platforms.bin adds the
## independently surveyed platform lips. No second collision object is needed.
const FILES := {
	"town/oldcity/town_traffic00.bin": {1223748:"oldcity",1289321:""},
	"town/coast/town_traffic00.bin": {351321:"coast",565802:"bridge"},
	"town/fogport/town_traffic00.bin": {892463:"fogport"},
}

# Move the complete assembly out of the centre of the approach, in the
# station frame. The glass and night emitter use the same translation.
const LAMP_MOVE:=Vector3(-.9394*2.7-.3429*1.55,.012,.3429*2.7-.9394*1.55)

static func align_lamps(rows:Dictionary):
	for row in rows["old"]:
		if int(row[10]) in [10952,10955]:
			for k in [0,7]:
				row[k]+=LAMP_MOVE.x
				row[k+1]+=LAMP_MOVE.y
				row[k+2]+=LAMP_MOVE.z

static func shift(geometry:Array,spans:Array,axis:Vector3):
	var xyz:PackedVector3Array=geometry[0].to_vector3_array()
	for pair in spans:
		for i in range(pair.x,pair.y):
			xyz[i]+=axis
	geometry[0]=xyz.to_byte_array()

static func fit(source:String,offset:int,geometry:Array):
	# Move shade, globe, brackets and foot together onto the flat landing.
	if source=="town/oldcity/town_traffic00.bin" and offset in [6460,1474923]:
		var spans:=[Vector2i(72,108), Vector2i(144,180)] if offset==6460 else [Vector2i(2826,3600),Vector2i(4374,5148)]
		shift(geometry,spans,LAMP_MOVE)
		return
	if source=="town/coast/fixtures00.bin" and offset==51685:
		shift(geometry,[Vector2i(324,648)],Vector3(.1205*2.65,.15,.9927*2.65))
		return
	if source=="town/coast/town_traffic00.bin" and offset==759549:
		# Clear the middle back arch without cutting the little service hut.
		shift(geometry,[Vector2i(6138,6390)],Vector3(-.1205*3.05,.145,-.9927*3.05))
		return
	if source=="town/coast/earth00.bin" and offset==92613:
		# The old hardscape patch covered part of the left arch's landing.
		var xyz:PackedVector3Array=geometry[0].to_vector3_array()
		for i in xyz.size():
			var p:=Vector2(xyz[i].x-6131.18,xyz[i].z-10851.77)
			var u:=p.dot(Vector2(.1205,.9927))
			var v:=p.dot(Vector2(.9927,-.1205))
			if absf(u)<8.4 and v > -6.95 and v < 1.:xyz[i].y=minf(xyz[i].y,12.852)
		geometry[0]=xyz.to_byte_array()
		return
	if source=="town/fogport/houses00.bin" and offset==11775787:
		# Both centre supports divided the harbour entrance. Keep the outer
		# brackets and uprights, and put the new stair in the porch's own cell.
		var porch:=FileAccess.open("res://terrain/places/halls_porch.bin",FileAccess.READ)
		assert(geometry[0].size()==552*12)
		for i in 3:
			var stride:=16 if i==2 else 12
			var row:PackedByteArray=geometry[i]
			var trimmed:=row.slice(0,108*stride)
			trimmed.append_array(row.slice(156*stride,336*stride))
			trimmed.append_array(row.slice(408*stride,480*stride))
			var size:=porch.get_32()
			trimmed.append_array(porch.get_buffer(porch.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE))
			geometry[i]=trimmed
		return
	# Station 91 also carried a second bridge, three low edges and a post
	# right in the central arch in the older exterior additions. Keep the
	# dressed portal, cupola, wings and moving leaves of the original hall.
	if source=="town/oldcity/houses00.bin" and offset==518056:
		assert(geometry[0].size()==20064*36)
		# Retain the clock pavilion and the ground-floor stone. Only the
		# upper wings were painted with the stone colour instead of brick.
		var xyz=geometry[0].to_vector3_array()
		var colors=geometry[2].to_color_array()
		for j in range(0,14102*3,3):
			if not colors[j].is_equal_approx(Color("b3a78f")):continue
			var p=(xyz[j]+xyz[j+1]+xyz[j+2])/3.-Vector3(9881.99,88.3,9859.27)
			var u=p.x*.9394-p.z*.3429
			if p.y<=3.16 or (u>=-6.41 and u<=6.61):continue
			for k in 3:colors[j+k]=Color("b9674d")
		geometry[2]=colors.to_byte_array()
		for i in 3:
			var stride:=48 if i==2 else 36
			var row:PackedByteArray=geometry[i]
			var trimmed:=row.slice(0,14102*stride)
			trimmed.append_array(row.slice(14238*stride,15200*stride))
			trimmed.append_array(row.slice(19976*stride))
			geometry[i]=trimmed
		return
	if not FILES.has(source) or not FILES[source].has(offset):return
	var hall:String=FILES[source][offset]
	if hall.is_empty():
		for i in 3:geometry[i]=PackedByteArray()
		return
	var f:=FileAccess.open("res://terrain/places/halls_"+hall+".bin", FileAccess.READ)
	for i in 3:
		var bytes:=f.get_32()
		geometry[i]=f.get_buffer(f.get_32()).decompress(bytes,FileAccess.COMPRESSION_DEFLATE)

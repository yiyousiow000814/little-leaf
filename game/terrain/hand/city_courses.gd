extends RefCounted
## Match the exact material keys baked by tools/town/facades5.py. Each
## original triangle goes to one draw pass. Keep its position, winding and
## normals, even after the door and window cutters have changed the indices.
const LININGS = preload("res://terrain/hand/canopy_linings.gd").WALLS
const PANELS = preload("res://terrain/hand/snowgate.gd")
# Station Street (pending design) and the hand-built bend shops.
const KEEP_LEAF = [17885, 17879, 17852, 17846, 17399, 17778, 17785, 17730, 17727, 17655, 17400, 17370, 17402, 17374, 17405, 17377, 17408, 17380, 17642, 17385, 17411, 17388, 17391, 17396, 864, 852, 17650, 17649, 17648, 426]
const PALETTES = {
	"canopy": [
		[["Timber"],[0xb0855a,0xa2764c,0x8c8068,0x5d4633,0x8a6340],0],
		[["Timber","Walls"],[0x96693f,0xa67a4e,0x7d5a3a],1],
		[["Roofs"],[0x776650,0x61703f,0x83705a,0x6d6a4c],2],
		[["Timber"],[0xe8ddc5],3],
	],
	"leaf": [
		[["Roofs"], [0xc47a5a,0xb95f45,0xc98f62,0x8f9aa0,0xc96f4f,0xb0705a,
			0x7f8d98,0xa9553f,0xa86a55,0xc0704f,0xd98a5f], "200_280_12_000000"],
		[["Stone"], [0xb3a994], "600_300_30_8f8776"],
	],
	"oldcity": [
		# g0..2, h0..2, br0 and ro..3. Dimensions in millimetres.
		[["Stone","Walls"], [0xb3a78f,0xa89d88,0xbcae92], "750_360_25_7d725f"],
		[["Stone","Walls"], [0xd3bf98,0xc8b48f,0xdccaa6], "420_200_18_a08e6e"],
		[["Stone","Walls"], [0xa8694f], "240_80_14_c4ac90"],
		[["Roofs"], [0x8a5f4c,0x7a6354,0x96705a,0x6f675c], "170_200_12_4f4238"],
	],
	"maple": [[["Roofs"], [0x4e5d7a,0x66789a,0x7383a2,0x5f7194], "340_360_50_43526f"]],
	"fogport": [[["Roofs"], [0x5f7f8c,0x6c8792,0x577283,0x5d7480,0x587680,0x3f555d,0x3a4c57,0x485a61,0x4c5863], "280_220_10_3d5059"]],
	"breeze": [[["Roofs"], [-1], "160_300_20_5f5748"]],
	"cloud": [[["Roofs"], [-1], "200_200_12_55606e"]],
	"snow": [[["Roofs"], [0x6a6c72], "400_260_12_4a4c50"]],
	"star": [[["Roofs"], [0x7c4a3c,0x54606a,0x6b5a4a,0x4f6a5e,0x5b6672], "330_250_20_3c4046"]],
	"cherry": [[["Roofs"], [0xa3c9bd,0x93bdb2,0xb6d3c6], "950_9000_50_7aa59b"]],
	"viaduct": [[["Roofs"], [0xcf6a54,0xda806a,0xb45c4c,0xab5745], "550_9000_35_b4553f"]],
	"coast": [
		[["Roofs"], [0xb5714a,0xa96a4a,0xc08560], "240_340_30_7d472c"],
		[["Stone"], [0xb3a994], "600_300_30_857c6a"],
	],
}
var books:Dictionary = {}
var plaster:Dictionary = {}

func reserve(materials:Array, maps:Texture2DArray) -> void:
	for district in PALETTES:
		var lookup = {}
		for entry in PALETTES[district]:
			var slot = materials.size()
			var panel:ShaderMaterial
			if district=="canopy":
				panel=ShaderMaterial.new()
				panel.shader=preload("res://terrain/hand/cedar.gdshader")
				panel.set_shader_parameter("maps",maps)
				panel.set_shader_parameter("cut",entry[2])
			else:panel=PANELS.panel_material("Panel_"+entry[2], maps, true)
			if district=="leaf" and entry[0].has("Roofs"):
				panel.set_shader_parameter("round_lip",true)
			materials.append(panel)
			for name in entry[0]:
				var shades = lookup.get_or_add(name, {})
				for code in entry[1]:
					shades[code] = slot
		var path = "town/"+district+"/houses"
		var info = JSON.parse_string(FileAccess.get_file_as_string("res://"+path+".json"))
		for part in info.streams.size():
			var source = path+("%02d.bin"%part)
			var file = FileAccess.open("res://"+source, FileAccess.READ)
			var records = {}
			for row in info.streams[part]:
				var name = row[0]
				if district=="coast" and name=="Walls":
					plaster.get_or_add(source,{})[file.get_position()]=true
				var owner = int(row[1])
				var surveyed = info.anchors.has(str(owner))
				if district=="leaf" and owner in KEEP_LEAF:surveyed = false
				if surveyed and district=="canopy":
					surveyed=info.anchors[str(owner)][6]=="cabin" and LININGS.has(str(owner))
				if surveyed and lookup.has(name):
					var a = info.anchors[str(int(row[1]))]
					records[file.get_position()] = [lookup[name], Vector3(a[0],a[1],a[2]), a[5], name=="Roofs", LININGS.get(str(owner),[]) if district=="canopy" else []]
				for channel in 4:
					file.get_32()
					var length = file.get_32()
					file.seek(file.get_position()+length)
			books[source] = records

static func emit_run(data:Array, points:PackedVector3Array, first:int, end:int, batch:Array, rec:Array, lining:bool):
	for channel in 3:
		var stride = 16 if channel==2 else 12
		var chunk=data[channel].slice(first*stride,end*stride)
		if lining and channel==2:
			# Recolour only the cut shell, respecting the floor of each triangle.
			var colors:PackedColorArray=chunk.to_color_array()
			for i in range(first,end,3):
				var mid=(points[i].y+points[i+1].y+points[i+2].y)/3.-rec[1].y
				var level=int(rec[4].size()>1 and mid>2.95)
				var tint=Color.hex((int(rec[4][level])<<8)|255)
				for corner in range(i-first,i-first+3):
					tint.a=colors[corner].a
					colors[corner]=tint
			chunk=colors.to_byte_array()
		batch[channel].append_array(chunk)
	if batch.size()==3:
		return
	var plan:PackedVector2Array = batch[3]
	var elevation:PackedVector2Array = batch[4]
	for i in range(first,end):
		var p:Vector3 = points[i]-rec[1]
		plan.append(Vector2(p.x,p.z))
		elevation.append(Vector2(p.y,rec[2]))

func split(source:String, offset:int, data:Array, batches:Dictionary):
	if data.is_empty() or not books.has(source):
		return
	var rec = books[source].get(offset)
	if rec == null:
		return
	var faces:Dictionary = rec[0]
	var colors:PackedColorArray = data[2].to_color_array()
	var points:PackedVector3Array = data[0].to_vector3_array()
	var normals:PackedVector3Array = data[1].to_vector3_array()
	var keep = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var lining_slot=faces.get(0xe8ddc5,-2)
	var first = 0
	var last = -1
	var batch = keep
	for i in range(0,points.size(),3):
		var slot:int = faces.get(colors[i].to_rgba32() >> 8,faces.get(-1,-1))
		if slot>=0:
			# No seams on the underside, cap or horizontal reveal.
			if (normals[i].y < .05 if rec[3] else absf(normals[i].y) > .01):
				slot = -1
		if slot>=0 and not rec[4].is_empty():
			# The balcony rails, window returns and log ends already have
			# geometric joints. Limit the finish to broad wall fields.
			var a=points[i]
			var b=points[i+1]
			var c=points[i+2]
			var span=a.max(b).max(c)-a.min(b).min(c)
			if rec[3]:
				if normals[i].y>.998:slot=-1
			elif span.y<.26 or Vector2(span.x,span.z).length()<.445:
				slot=-1
		if slot == last:
			continue
		if i>first:
			emit_run(data,points,first,i,batch,rec,last==lining_slot)
		first = i
		last = slot
		batch = keep
		if slot>=0:
			if not batches.has(slot):
				batches[slot] = [PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedVector2Array(),PackedVector2Array()]
			batch = batches[slot]
	if first==0 and last<0:
		return
	emit_run(data,points,first,points.size(),batch,rec,last==lining_slot)
	for channel in 3:
		data[channel] = keep[channel]

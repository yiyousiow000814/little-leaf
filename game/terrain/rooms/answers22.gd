extends RefCounted

## #740 4e1b9fef. The old room entries still anchor scenery, lighting and props.
## Keep the facade elevation for the already raised exterior platforms.
const LEVELS := {"kasa":{"2409":207.9},"canopy":{"2314":93.7}}
const CHANGES := {"snow":"4644","cloud":"4829","onsen":"16681"}
static var index:Dictionary={}
static var bank:FileAccess
static var start:int

static func levels(region:String,plans:Array):
	if not LEVELS.has(region):return
	for row in plans:
		if LEVELS[region].has(row[0]):
			row[2]=LEVELS[region][row[0]]

static func row(region:String,id:String) -> Array:
	if CHANGES.get(region,"")!=id:return []
	if not bank:
		bank=FileAccess.open("res://terrain/rooms/answers22.bin",FileAccess.READ)
		index=JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
		start=bank.get_position()
	return index[region+"/"+id]

static func payload(region:String,id:String) -> PackedByteArray:
	var patch:=row(region,id)
	if patch.is_empty() or patch[3]==0:return PackedByteArray()
	bank.seek(start+int(patch[1]))
	return bank.get_buffer(int(patch[2])).decompress(int(patch[3]),FileAccess.COMPRESSION_DEFLATE)

extends RefCounted
## Keyed by the survey ID. The fixed jamb and hinges share a translation,
## after the rotating leaf vertices have been placed in hinge-local space.
const BASE = "res://terrain/places/porch/"
static var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BASE+"index.json"))
var walls = preload("res://terrain/places/entries.gd").new()
var trim = preload("res://terrain/places/entries.gd").new()

func _init():
	for slug in plan:
		walls.load_bank(BASE+slug+".cuts")
		trim.load_bank(BASE+slug+".trim")

func patch(source:String, at:int, geo:Array, edges:Array):
	if walls.banks.has(source) and walls.banks[source][3].has(at):
		var result=walls.patch(source,at,geo,{},0)
		for i in 3:geo[i]=result[i]
	if not edges.is_empty() and trim.banks.has(source) and trim.banks[source][3].has(at):
		var result=trim.patch(source,at,edges,{},0)
		for i in 3:edges[i]=result[i]

static func door(slug:String, gate:Array) -> Array:
	if not plan.has(slug):return gate
	var row=plan[slug].get(str(gate[0]))
	if not row:return gate
	var leaf=gate.duplicate()
	leaf[2]=row[1]
	return leaf

static func room(slug:String,key:String)->PackedByteArray:
	var row=plan[slug][key]
	var file=FileAccess.open(BASE+slug+".rooms",FileAccess.READ)
	file.seek(int(row[6]))
	return file.get_buffer(int(row[7])).decompress(int(row[8]),FileAccess.COMPRESSION_DEFLATE)

static func grade(world, origin:Vector2i, im:Image):
	# Cut only below the landing. The connected terrain shares this lift
	# image with the walker's fallback, including overlapping tile edges.
	var area=Rect2i(origin,Vector2i(769,769))
	for slug in plan:
		for row in plan[slug].values():
			var center=Vector2(row[0],row[2])
			if not area.grow(7).has_point(Vector2i(center)):continue
			var axis=Vector2(row[3],row[4]).normalized()
			var into=Vector2(axis.y,-axis.x)
			for x in range(int(center.x)-6,int(center.x)+7):
				for z in range(int(center.y)-6,int(center.y)+7):
					if not area.has_point(Vector2i(x,z)):continue
					var diff=Vector2(x,z)-center
					var depth=diff.dot(into)
					# Cover the complete interpolation cell at the new hedge returns.
					var limit=2.37 if slug=="plum" and depth<=.55 else 1.56
					if absf(diff.dot(axis))>limit or depth< -1.1 or depth>row[5]+1.:continue
					var u=(x-3.)/6.
					var v=(z-3.)/6.
					var i=floori(u)
					var j=floori(v)
					var dem=world.dem
					var base=lerpf(lerpf(dem.get_pixel(i,j).r,dem.get_pixel(i+1,j).r,u-i),lerpf(dem.get_pixel(i,j+1).r,dem.get_pixel(i+1,j+1).r,u-i),v-j)
					var at=Vector2i(x,z)-origin
					var cap=row[1]-.105+maxf(0.,depth-1.66)*.49
					if base+im.get_pixelv(at).r>cap:im.set_pixelv(at,Color(cap-base,0.,0.))

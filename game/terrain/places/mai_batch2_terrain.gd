extends RefCounted
## Exact authored MQG2 survey bridge. Read once on the main thread, then use
## immutable bytes in per-page Grass workers. No loaded-page height queries.
const DATA := "res://terrain/places/mai_batch2_terrain.bin"
const DATA_SHA256 := "602723ab894b1ed82a9916d76028f990b7dc7f38efa9ea00e6d88e3fe5fc58b7"
const PAGE := 768
const OFFSET := 3
const HEADER := 32
const RECORD := 16
var _attempted := false
var _valid := false
var _raw := PackedByteArray()
var _width := 0
var _height := 0
var _ox := 0.
var _oz := 0.
var _grass := 0
var _paved := 0
var _pages := {}
var record_count := 0
var a12_count := 0
var a16_count := 0

func is_valid() -> bool:
	return _valid

func _invalid(reason: String) -> bool:
	_raw=PackedByteArray()
	_pages.clear()
	push_error("Maiqiu MQG2 not enabled: " + reason)
	return false

func load_data(path := DATA) -> bool:
	if _attempted:return _valid
	_attempted=true
	# Reject incomplete or altered candidate files before author scenes mount.
	if FileAccess.get_sha256(path)!=DATA_SHA256:return _invalid("survey hash mismatch")
	var file:=FileAccess.get_file_as_bytes(path)
	if file.size()<8 or file.decode_u32(0)!=6401773:return _invalid("invalid length")
	_raw=file.slice(4).decompress(file.decode_u32(0),FileAccess.COMPRESSION_DEFLATE)
	if _raw.size()!=6401773 or _raw.slice(0,4).get_string_from_ascii()!="MQG2":return _invalid("invalid header")
	_width=_raw.decode_u32(4)
	_height=_raw.decode_u32(8)
	_ox=_raw.decode_double(12)
	_oz=_raw.decode_double(20)
	record_count=_raw.decode_u32(28)
	if _width!=1317 or _height!=1235 or record_count!=95141:return _invalid("unexpected dimensions/count")
	_grass=HEADER+record_count*RECORD
	_paved=_grass+_width*_height*2
	if _paved+_width*_height!=_raw.size():return _invalid("incomplete grid")
	# Index the exact metre vertices. A terminal vertex belongs to both
	# adjacent tiles, including the shared row/column; never double-cut a row.
	var previous:=Vector2i(-2147483648,-2147483648)
	for row in record_count:
		var at:=HEADER+row*RECORD
		var x:=_raw.decode_s32(at)
		var z:=_raw.decode_s32(at+4)
		var kind:=_raw.decode_u32(at+12)
		if not is_finite(_raw.decode_float(at+8)) or (kind!=1 and kind!=2):return _invalid("invalid surveyed vertex")
		if x<previous.x or (x==previous.x and z<=previous.y):return _invalid("duplicate or unsorted vertex")
		previous=Vector2i(x,z)
		if kind==1:a12_count+=1
		else:a16_count+=1
		var start:=Vector2i(floori(float(x-OFFSET)/PAGE)*PAGE+OFFSET,floori(float(z-OFFSET)/PAGE)*PAGE+OFFSET)
		var xs:=[start.x]
		var zs:=[start.y]
		if x==start.x:xs.append(start.x-PAGE)
		if z==start.y:zs.append(start.y-PAGE)
		for px in xs:
			for pz in zs:
				var page:=Vector2i(px,pz)
				if not _pages.has(page):_pages[page]=[]
				_pages[page].append(at)
	if a12_count!=94834 or a16_count!=307:return _invalid("unexpected type counts")
	for page in _pages.keys():_pages[page]=PackedInt32Array(_pages[page])
	_valid=true
	return true

# The main thread passes this same immutable object only to intersecting pages
# while the source pair is actually mounted and verified. The workers never
# inspect the world Node or mutate the data.
func snapshot(origin: Vector2i):
	if not _valid:return null
	if origin.x+PAGE<=_ox or origin.x>=_ox+_width*.5 or origin.y+PAGE<=_oz or origin.y>=_oz+_height*.5:return null
	return self

# Connected-mode world.height_at() DEM interpolation, before any loaded-page
# lifts. Deliberately read the base Image directly, not world.height_at().
static func base_height(dem: Image, x: float, z: float) -> float:
	var u:=clampf((x-3.)/6.,0.,dem.get_width()-1.0001)
	var v:=clampf((z-3.)/6.,0.,dem.get_height()-1.0001)
	var i:=floori(u)
	var j:=floori(v)
	var a:=u-i
	var b:=v-j
	return lerpf(lerpf(dem.get_pixel(i,j).r,dem.get_pixel(i+1,j).r,a),lerpf(dem.get_pixel(i,j+1).r,dem.get_pixel(i+1,j+1).r,a),b)

# Invoke only after the existing page foundations and grading helpers. A12
# lowers by at least 1 m from the existing finished surface and never above
# the source-1 m cap. A16 can only lower to its authored road datum-0.20 m.
func apply_caps(origin: Vector2i, dem: Image, lift: Image) -> int:
	if not _valid or not _pages.has(origin):return 0
	if lift.get_size()!=Vector2i(769,769) or lift.get_format()!=Image.FORMAT_RF:return 0
	var applied:=0
	for at in _pages[origin]:
		var x:=_raw.decode_s32(at)
		var z:=_raw.decode_s32(at+4)
		var cap:=_raw.decode_float(at+8)
		var kind:=_raw.decode_u32(at+12)
		var local:=Vector2i(x,z)-origin
		var base:=base_height(dem,x,z)
		var old:=lift.get_pixelv(local).r
		var current:=base+old
		var target:=minf(current-1. if kind==1 else current,cap)
		if target<current:lift.set_pixelv(local,Color(target-base,0.,0.))
		applied+=1
	return applied

func _cell(x: float,z: float) -> int:
	# Keep source origin as float64, not a rounded Vector2 at map coordinates.
	var i:=floori((x-_ox)*2.)
	var j:=floori((z-_oz)*2.)
	return j*_width+i if i>=0 and i<_width and j>=0 and j<_height else -1

func _sample_cm(i: int,j: int) -> int:
	if i<0 or i>=_width or j<0 or j>=_height:return 0
	return _raw.decode_u16(_grass+2*(j*_width+i))

func is_paved(x: float,z: float) -> bool:
	var k:=_cell(x,z) if _valid else -1
	return k>=0 and _raw[_paved+k]==1

func grass_height(x: float,z: float) -> float:
	var k:=_cell(x,z) if _valid else -1
	if k<0:return INF
	var value:=_raw.decode_u16(_grass+2*k)
	return 50.+(value-1)/100. if value>0 else INF

# The four neighbouring source *cell centres* around the root define the
# same two-triangle slope used by the existing grass algorithm. Missing,
# masked or paved neighbours are never interpolated across; retain old slope.
# Return signed dY/dX,dY/dZ in world metres, not a rounded height estimate.
func grass_gradient(x: float,z: float) -> Vector2:
	if not _valid:return Vector2.INF
	var u:=(x-_ox)*2.-.5
	var v:=(z-_oz)*2.-.5
	var i:=floori(u)
	var j:=floori(v)
	var a:=_sample_cm(i,j)
	var b:=_sample_cm(i+1,j)
	var c:=_sample_cm(i,j+1)
	var d:=_sample_cm(i+1,j+1)
	if mini(mini(a,b),mini(c,d))<=0:return Vector2.INF
	if u-i+v-j<=1.:return Vector2((b-a)*.02,(c-a)*.02)
	return Vector2((d-c)*.02,(d-b)*.02)

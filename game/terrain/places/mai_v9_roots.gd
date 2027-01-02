extends RefCounted
## Immutable, project-space mask derived from the authored A12/A16 faces.
## Fully covered/empty 4m tiles cost no segment traversal. Mixed tiles use
## unclamped local doubles, ring parity, and true segment distance in metres.
const PATH := "res://terrain/places/mai_v9_roots.bin"
const SHA256 := "f72601dfbd3c62f1d4c223950a5a4fa5e57c75bf609ce3c40a447896361566b6"
const HEADER := 28
var raw:PackedByteArray
var ox:int
var oz:int
var w:int
var h:int
var geom:int
var paint:int
func load_data()->bool:
	if not FileAccess.file_exists(PATH) or FileAccess.get_sha256(PATH)!=SHA256:
		push_error("Maiqiu v9 exact grass geometry hash mismatch")
		return false
	var c:=FileAccess.get_file_as_bytes(PATH)
	if c.size()<8:return false
	var n:=c.decode_u32(0)
	if n<HEADER or n>167772160:return false
	raw=c.slice(4).decompress(n,FileAccess.COMPRESSION_DEFLATE)
	if raw.size()!=n or raw.slice(0,4).get_string_from_ascii()!="MQG4":return false
	ox=raw.decode_s32(4);oz=raw.decode_s32(8);w=raw.decode_u32(12);h=raw.decode_u32(16)
	if w<=0 or h<=0 or raw.decode_u32(20)!=4:return false
	geom=HEADER+12*w*h;paint=geom+raw.decode_u32(24)
	return paint+w*h*128==n
func _in_shape(off:int,x:float,z:float,margin2:float)->bool:
	if off<0:return off==-2
	var idx:=geom+off
	var count:=raw.decode_u32(idx)
	var inside:=false
	idx+=4
	for j in count:
		var a:=raw.decode_double(idx);var b:=raw.decode_double(idx+8)
		var c:=raw.decode_double(idx+16);var d:=raw.decode_double(idx+24)
		idx+=32
		if (b>z)!=(d>z) and x<(c-a)*(z-b)/(d-b)+a:inside=not inside
		if x<minf(a,c)-.101 or x>maxf(a,c)+.101 or z<minf(b,d)-.101 or z>maxf(b,d)+.101:continue
		var ex:=c-a;var ez:=d-b
		var leng:=ex*ex+ez*ez
		var frac:=clampf(((x-a)*ex+(z-b)*ez)/leng,0.,1.) if leng>0. else 0.
		var dx:=x-a-frac*ex;var dz:=z-b-frac*ez
		if dx*dx+dz*dz<=margin2:return true
	return inside
## -1 = stone or sidewalk within 0.10m (inclusive), 0 = original logic,
## positive = target authored yard tile table address, usable for fallback Y.
func classify(x:float,z:float)->int:
	var xx:=x-ox;var zz:=z-oz
	var ix:=floori(xx*2.);var iz:=floori(zz*2.)
	if ix<0 or iz<0 or ix>=w*8 or iz>=h*8:return 0
	# These bits classify a WHOLE closed half-metre square. Any possible
	# hard edge, yard edge or 10cm band takes the exact original test.
	var flag:=int(raw[paint+2*(iz*w*8+ix)])>>6
	if flag==0:return 0
	if flag==1:return -1
	var i:=ix>>3;var j:=iz>>3
	var p:=HEADER+12*(j*w+i)
	if flag==2:return p
	xx-=i*4.;zz-=j*4.
	if _in_shape(raw.decode_s32(p),xx,zz,.010000000001):return -1
	return p if _in_shape(raw.decode_s32(p+4),xx,zz,1e-20) else 0
func yard_paint(x:float,z:float)->int:
	var ix:=floori((x-ox)*2.);var iz:=floori((z-oz)*2.)
	var p:=paint+2*(iz*w*8+ix)
	return 1|((int(raw[p])&63)<<8)|(int(raw[p+1])<<24)
## Topmost authored yard face at the exact seed: (dY/dX, height, dY/dZ).
## No old-raster fallback here; an absent face must be visible to worker QA.
func yard_surface(tile:int,x:float,z:float)->Vector3:
	if tile<=0:return Vector3.INF
	var off:=raw.decode_s32(tile+8)
	if off<0:return Vector3.INF
	var p:=geom+off
	var xx:=fposmod(x-ox,4.);var zz:=fposmod(z-oz,4.)
	var count:=raw.decode_u32(p);p+=4
	var best:float=-INF
	var hit:=Vector3.INF
	for k in count:
		var ax:=raw.decode_double(p);var az:=raw.decode_double(p+16)
		var bx:=raw.decode_double(p+24)-ax;var bz:=raw.decode_double(p+40)-az
		var cx:=raw.decode_double(p+48)-ax;var cz:=raw.decode_double(p+64)-az
		var det:=bx*cz-cx*bz
		if absf(det)>1.e-10:
			var dx:=xx-ax;var dz:=zz-az
			var u:=(dx*cz-dz*cx)/det;var v:=(bx*dz-bz*dx)/det
			if u>=-1.e-8 and v>=-1.e-8 and u+v<=1.+1.e-8:
				var ay:=raw.decode_double(p+8)
				var by:=raw.decode_double(p+32)-ay;var cy:=raw.decode_double(p+56)-ay
				var height:=ay+u*by+v*cy
				if height>best:
					best=height
					hit=Vector3((by*cz-cy*bz)/det,height,(bx*cy-cx*by)/det)
		p+=72
	return hit

# Retain the read-only diagnostic API used by the earlier review scripts.
func yard_height(tile:int,x:float,z:float)->float:
	return yard_surface(tile,x,z).y

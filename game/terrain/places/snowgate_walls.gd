extends RefCounted

## Rebuild fitted yard and earth packets separately. Never touches road snow.
## Keep only the switchback at (6632.31, 1159.04).
const BANK := "res://terrain/places/snowgate_walls.bin"
const COPING := [0,38223,253073,257176,268142,271196,277782]
const SAFETY := {279797:102,288980:0,297204:0,300699:0,313409:0}

static func fit(offset:int, geometry:Array, fence:=false):
	if fence and offset not in [67269,121723,192580,242565,271501,408551,584955,708407]:return
	if SAFETY.has(offset):
		# The old parking platforms had their own safety rails. Those sit in
		# mid-air after the platform underneath is graded to follow the drive.
		for j in 3:
			geometry[j] = geometry[j].slice(0,SAFETY[offset]*(48 if j==2 else 36))
		return
	if fence or offset in COPING or (offset>=51090 and offset<=249476):
		var f := FileAccess.open("res://terrain/places/snowgate_fence.bin" if fence else BANK, FileAccess.READ)
		for group in f.get_32():
			var key := f.get_32()
			var n := f.get_32()
			var size := f.get_32()
			if key!=offset:
				f.seek(f.get_position()+size)
				continue
			var data := f.get_buffer(size).decompress(n*120,FileAccess.COMPRESSION_DEFLATE) if n else PackedByteArray()
			geometry[0]=data.slice(0,n*36)
			geometry[1]=data.slice(n*36,n*72)
			geometry[2]=data.slice(n*72)
			return

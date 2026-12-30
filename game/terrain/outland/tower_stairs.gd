extends RefCounted
## Pre-fix shell bank: the automatic plinth cut cropped treads 1 and 2
## inside the upper storey's footprint. Restore the drawing's exact boards
## with tread 3's normals and wood finish, before physics uses the mesh.
const COUNTS={"13292":2872,"13258":2872,"13237":2872,"13459":3616,"13298":2650}

static func fit(key:String,models:Array,anchors:Dictionary):
	if not key in COUNTS:return
	var arrays:Array=models[0][0][1]
	var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	if v.size()!=COUNTS[key]*3:return
	var c:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
	var n:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var row:Array=anchors[key]
	var origin=Vector3(row[0],row[1],row[2])
	var dir=Vector3(cos(row[5]),0,sin(row[5]))
	var side=Vector3(dir.z,0,-dir.x)
	var bird=key=="13298"
	if bird:
		var t=dir
		dir=side
		side=t
	var left=1.64 if bird else (-1.89 if key=="13459" else -.59)
	var cross_min=2.15 if bird else 0.
	var board=[]
	for i in v.size():
		var local=v[i]-origin
		var u=local.dot(dir)
		var w=local.dot(side)
		if w<cross_min-.005 or w>cross_min+1.055:continue
		if u>=left-.005 and u<left+.36 and (absf(local.y-.55)<.004 or absf(local.y-.60)<.004):
			board.append(i)
		if not bird and absf(u-left+.46)<.004 and (absf(local.y-.15)<.004 or absf(local.y-.2)<.004):
			v[i]+=dir*.21
	if board.size()!=36:
		push_warning("Check lookout "+key+" "+str(board.size()))
		return
	var replacements=[Vector3(1.03,1.38,.4),Vector3(1.34,1.68,.2)] if bird else [Vector3(left-.29,left+.03,.2)]
	for b in replacements:
		for i in board:
			var u=(v[i]-origin).dot(dir)
			v.append(v[i]+dir*((b.x if u<left+.14 else b.y)-u)-Vector3.UP*b.z)
			n.append(n[i])
			c.append(c[i])
	arrays[Mesh.ARRAY_VERTEX]=v
	arrays[Mesh.ARRAY_COLOR]=c
	arrays[Mesh.ARRAY_NORMAL]=n

# Bird lookout. The slab ends at local v=.60 and the first step
# starts at 1.03. Carry the stone to the riser over the sunken turf.
static func join_apron(arrays:Array):
	var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var front=Vector3(4259.19,65.8,9570.47)
	var toward=Vector3(.8776,0,.4794).normalized()
	for i in v.size():
		var along=(v[i]-front).dot(toward)
		if along>.38 and along<.62:v[i]+=toward*.49
	arrays[Mesh.ARRAY_VERTEX]=v

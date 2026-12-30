extends RefCounted
## Raised island platforms have a stair and ramp well between the station
## and the canopy. Its generic solid foundation originally bridged the well.
## Keep the canopy fixed, seat posts on the platform, clear the 13.69 m lip.
const STATIONS = {"1933":"1932", "1943":"1942", "1951":"1950"}
const LIP := 13.72

static func shell(key: String, models: Array, anchors: Dictionary):
	var hall: Array = anchors[STATIONS[key]]
	var rear := Vector3(sin(hall[5]),0.,-cos(hall[5]))
	var origin := Vector3(hall[0], hall[1], hall[2])
	var arrays: Array = models[0][0][1]
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var surface: float = anchors[key][1]
	var delta := 1.545 if key=="1933" else 1.39
	if verts.size()!=1140*3:return
	if key=="1943":
		# Ferry hall is 2.50 m ABOVE its platform. The sheltered exit had
		# only 51 cm of headroom. Extend the columns, raising the eaves
		# and all knee braces together. Keep the seven post bases fixed.
		for j in verts.size():
			if verts[j].y < surface+2.30:continue
			verts[j].y+=1.74
			var depth:=rear.dot(verts[j]-origin)
			if depth<12.55:verts[j]+=rear*(12.55-depth)*.31
		arrays[Mesh.ARRAY_VERTEX]=verts
		return
	# Roof and ridge stay fixed. Pull only the inboard face of the
	# 28.2 m plinth back to the lip. Keep each knee tied into the rafters.
	for j in range(48*3,60*3):
		var depth := rear.dot(verts[j]-origin)
		if depth<LIP:verts[j]+=rear*(LIP-depth)
		# Return the stairwell retaining wall down to the lowest landing.
		if verts[j].y<surface-.5:verts[j].y=origin.y-.23
	# Each bay contains a plinth, shaft, two braces and a tie. Keep
	# the tie and canopy intact. Shorten just the outer knee to its tie.
	for bay in 7:
		var first := (84+bay*144)*3
		for j in range(first,first+120*3):
			var pull := delta
			if j<first+96*3 and j>=first+72*3 and verts[j].y>surface+2.7:
				pull-=.37
			verts[j]+=rear*pull
	arrays[Mesh.ARRAY_VERTEX]=verts

static func room(key: String, rows: PackedFloat32Array, kind: int):
	var across := key=="1951"
	var offset := 3 if across else 11
	var delta := -1.39 if across else 1.545
	if kind==0 and rows.size()==20:
		# Only the walkable slab remains after removing the post marks.
		var span := 1.16 if across else 1.
		rows[(0 if across else 10)]=span
		rows[offset]+=(-1. if across else 1.)*(3.4-span)*.5
	elif kind==1 and rows.size()==7*20:
		for i in 7:rows[i*20+offset]+=delta

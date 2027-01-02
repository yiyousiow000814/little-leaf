extends RefCounted
## Station entrances are open ticket canopies separate from the glass halls.
## Move the entire centre bay to the fixed jamb, keeping braces attached.
## [triangle count, lateral side facing the glass hall (0 = straight)]
const BAYS := {
	"16600":[796,1], "16630":[1284,0], "16633":[948,0], "16636":[948,0],
	"16639":[768,0], "16642":[768,0], "16645":[768,-1],
	"16648":[948,1], "16658":[948,1], "16676":[1000,1]
}
const SIDE := 1.37
const SETBACK := .36

const GATE_START := {"16600":52,"16645":24,"16648":180,"16658":180,"16676":184}
const SHIFT := .40
const PITCH := 1.11

static func pivots(plans:Dictionary):
	# Keep the survey point fixed. Both brass arms still swivel from
	# opposite faces of the centre ticket box, in its local coordinates.
	for key in GATE_START:
		var gate:Array=plans[key][0]
		assert(gate[6]=="station")
		for arm in gate[7]:arm[0]-=SHIFT*BAYS[key][1]

static func shell(key:String, models:Array, anchors:Dictionary):
	if not BAYS.has(key) and key!="16673":return
	var arrays:Array=models[0][0][1]
	var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var row:Array=anchors[key]
	var right:=Vector3(cos(row[5]),0,sin(row[5]))
	var inward:=Vector3(right.z,0,-right.x)
	var origin:=Vector3(row[0],row[1],row[2])
	if key=="16673":
		# South Lantern: the door turns onto the outside ticket barrier.
		# Shorten its fixed end, with the pivot and brass arms unchanged.
		if vertices.size()!=768*3:return
		for i in range(24*3,36*3):
			if (vertices[i]-origin).dot(inward)>1.8:vertices[i]-=inward*.41
		arrays[Mesh.ARRAY_VERTEX]=vertices
		return
	var count:int=BAYS[key][0]
	if vertices.size()!=count*3:return
	var side:int=BAYS[key][1]
	if side:
		# The generic 3.5 m machine straddled the hall wall in these
		# 2.8 m shelters. Two 91 cm clear lanes and three 20 cm boxes.
		var gate:int=GATE_START[key]*3
		for i in range(gate,gate+108):
			var x:float=(vertices[i]-origin).dot(right)
			var at:=roundf(x/1.65)
			vertices[i]+=right*(at*(PITCH-1.65)-side*SHIFT)
	elif key=="16630" or key=="16639":
		# The two shortest halls need space to turn from the machine
		# to the central door. Leave the brass arm pivot in place.
		var gate:=180*3 if key=="16630" else 24*3
		for i in range(gate,gate+108):
			if (vertices[i]-origin).dot(inward)>1.8:vertices[i]-=inward*.17
	var first:=(count-480)*3
	# Three bays, each with two posts and their own tie. The transverse
	# version has its near and far ends along the local X axis.
	for i in range(first-216*3,first+432*3):
		var j:=(i-(first-216*3))%(216*3)
		var middle:=i>=first and i<first+216*3
		if not middle and not side:continue
		var along:float=(vertices[i]-origin).dot(right if side else inward)
		var ratio:=clampf((along+(1.1 if side else -.2))/2.20,0.,1.) if j>=192*3 else (1. if j>=96*3 else 0.)
		if side:
			if middle:vertices[i]+=inward*SIDE
			vertices[i]-=right*SETBACK*(ratio if side>0 else ratio-1.)
		else:
			vertices[i]-=right*SIDE+inward*SETBACK*ratio
	arrays[Mesh.ARRAY_VERTEX]=vertices

static func room(key:String, rows:PackedFloat32Array):
	if not BAYS.has(key):return
	var side:int=BAYS[key][1]
	# Some station styles have separate rings on the same shafts.
	for i in range(0,rows.size(),20):
		if side:
			if absf(rows[i+11]+2.8)<.005:rows[i+11]-=SIDE
			if rows[i+3]*side>0.:rows[i+3]-=side*SETBACK
		elif absf(rows[i+3])<.005:
			rows[i+3]-=SIDE
			if rows[i+11]<-2.:rows[i+11]+=SETBACK

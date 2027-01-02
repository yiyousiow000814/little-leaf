extends RefCounted
## Wheat Hill, first nine houses. Keys are the original Stone packet offsets.
## Door centre and local outward unit vector, then the surveyed tread drops.
const B07=preload("res://terrain/places/wheat_rear.gd").FRONT
const PORCHES := {
	1143295:B07[0],
	1716051:B07[1],
	949354: [Vector3(7489.34244,70.40,8466.17257), Vector2(-.716691,-.697391), [.082]], # 11091
	1179599: [Vector3(7503.15489,69.60,8452.75310), Vector2(-.654908,-.755709), [.077]], # 11092
	1440339: [Vector3(7519.89438,67.60,8437.99081), Vector2(-.374595,-.927188), [.155]], # 11093
	1638502: [Vector3(7543.00062,67.10,8435.19029), Vector2(-.148404,-.988927), [.079]], # 11094
	1801167: [Vector3(7564.90144,67.40,8432.13277), Vector2(-.162307,-.986740), [.079]], # 11095
	788846: [Vector3(7474.27697,70.80,8453.27283), Vector2(.716691,.697391), [.078]], # 11096
	1101165: [Vector3(7496.08743,68.70,8432.98022), Vector2(.610730,.791839), [.078]], # 11097
	1334636: [Vector3(7515.43315,67.50,8421.73525), Vector2(.358805,.933413), [.058,.107]], # 11098
	1543087: [Vector3(7541.31,66.90,8415.32), Vector2(.147494,.989063), [.077]], # 11099
}

static func steps(offset:int, geometry:Array):
	if not PORCHES.has(offset):return
	var spec:Array=PORCHES[offset]
	var origin:Vector3=spec[0]
	var outward:=Vector3(spec[1].x,0.,spec[1].y)
	var vertices:PackedVector3Array=geometry[0].to_vector3_array()
	for i in vertices.size():
		var p:=vertices[i]-origin
		# Both right corners stand on the low side of the yard. Continue
		# their original plinths into the bank; the floor line stays put.
		if (offset==1801167 and absf(p.y+.30509)<.0005) or (offset==788846 and absf(p.y+.42434)<.0005):
			vertices[i].y=origin.y-(.636 if offset==1801167 else .632)
			continue
		var across:=absf(p.x*outward.z-p.z*outward.x)
		if absf(across-.70)>.006:continue
		var d:=p.dot(outward)
		if d<1.095 or d>1.84 or p.y>0.:continue
		# The existing landing ended 135 mm before the cap. Continue its
		# own top and side faces to the cap's back edge, with no overlay.
		if absf(d-1.10)<.002:
			vertices[i]+=outward*(1.235-d)
			continue
		var n:=1 if p.y<-.30 and p.y>-.45 else 0
		if p.y < -1.:n=1 if p.y < -1.59 else 0
		if n>=spec[2].size():continue
		var drop:float=spec[2][n]
		# Dressed top, then bedding. Keep the cap and plinth faces distinct.
		var cap:=across>.7025
		if p.y > -.55:
			var delta:=p.y+.17*(n+1)
			vertices[i].y=origin.y-drop-(.05 if cap and delta<-.03 else (.05 if not cap else 0.))
		if spec[2].size()>1 and d>1.51 and d<1.56:
			var end:=1.53+(.001 if n==1 else -.001)*(1. if cap else 5.)
			vertices[i]+=outward*(end-d)
	geometry[0]=vertices.to_byte_array()


# Original clay yard edges stopped 9–14 cm short of the walls.
# Fit just those ends of the existing triangles. Keep the same vertex
# count, contacts under the doorstep furnishings and shared positions.
static func aprons(geometry:Array):
	var vertices:PackedVector3Array=geometry[0].to_vector3_array()
	var colors:PackedColorArray=geometry[2].to_color_array()
	if vertices.size()!=24361*3:return
	for run in [[949354,11800,11852],[1638502,11870,11916]]:
		var spec:Array=PORCHES[run[0]]
		var origin:Vector3=spec[0]
		var d:=Vector3(spec[1].x,0.,spec[1].y)
		var across:=Vector3(d.z,0.,-d.x)
		for i in range(3*run[1],3*run[2]):
			var local:=vertices[i]-origin
			var u:=local.dot(across)
			var v:=local.dot(d)
			if u< -5.55 or u>.80 or v<-.024 or v>1.5:continue
			if v>.025 and v<.15:
				vertices[i]+=d*(.06*v-.010-v)
			var amount:float=smoothstep(-5.55,-4.3,u)*(1.-smoothstep(.9,1.5,v))
			var tint:=Color("a9825f").darkened(.18*(1.-smoothstep(.10,.57,v)))
			colors[i]=colors[i].lerp(tint,amount)
	geometry[0]=vertices.to_byte_array()
	geometry[2]=colors.to_byte_array()

# Source vertex indices, before the other cut lists run. The walking
# controller builds collision from this same streamed geometry.
static func beds(offset:int,packet:Array):
	var file:=FileAccess.open("res://terrain/places/mai_beds_%d.bin"%offset,FileAccess.READ)
	if file.get_32()*12!=packet[0].size():
		push_error("Rebuild the Maiqiu beds for %d"%offset)
		return
	var vertices:PackedVector3Array=packet[0].to_vector3_array()
	while file.get_position()<file.get_length():
		var start:=file.get_32()
		var span:=file.get_32()
		for i in range(start,start+span):vertices[i].y=file.get_float()
	packet[0]=vertices.to_byte_array()
	if offset==11943514:
		# Replace the two old crowns before any packet clipping.
		if vertices[235283*3].distance_to(Vector3(7290.50,64.29,8533.79))>.08:
			push_error("Check shrub packet at 11082")
			return
		for channel in 3:
			var stride:=48 if channel==2 else 36
			packet[channel]=packet[channel].slice(0,235283*stride)+packet[channel].slice(235835*stride)

# The hedge behind the stop ran across the front tread at 11049.
# Remove three complete, capped shrub sections, leaving space to turn
# right around the shelter. Do this after all indexed cuts on this bank.
static func pumpkin_path(packet:Array):
	var vertices:PackedVector3Array=packet[0].to_vector3_array()
	const COUNT:=3*113*3
	for i in range(0,vertices.size()-COUNT,3):
		if absf(vertices[i].x-7359.192)>.002 or absf(vertices[i].z-8612.133)>.002:continue
		var end:=vertices[i+COUNT]
		if absf(end.x-7362.417)>.002 or absf(end.z-8608.633)>.002:continue
		for channel in 3:
			var stride:=16 if channel==2 else 12
			packet[channel]=packet[channel].slice(0,i*stride)+packet[channel].slice((i+COUNT)*stride)
		return
	push_error("Check the three hedge bays at 11049")

# A level turning strip between the landing and the sloped pavement.
# End inside the kerb (the bus post starts on its far side).
static func pumpkin_turn()->Array:
	var centre:=Vector3(7360.09325,68.4,8609.89502)
	var right:=Vector3(.6625,0,-.749).normalized()
	var out:=right.cross(Vector3.UP)
	var low:=centre+right*.697-Vector3.UP*.119
	var high:=centre+right*2.36-Vector3.UP*.082
	return [low+out*.705,high+out*.705,high+out*1.59,low+out*1.59]

static func masks()->Array:
	# Door-local outlines plus blade spread, indexed by the existing
	# 8 m grass cells. Follow the angled front edge of the 11093 bay.
	var runs:=[
		[949354,[[-5.36,-.38],[.94,-.38],[.94,1.61],[-5.36,1.61]]],
		[1440339,[[.43,-.38],[6.95,-.38],[6.95,2.63],[3.42,3.03],[.43,3.06]]],
		[1638502,[[-5.55,-.38],[.94,-.38],[.94,1.61],[-5.55,1.67]]],
	]
	for offset in PORCHES:
		var end:=2.04 if offset==1334636 else 1.76
		runs.append([offset,[[-.92,-.04],[.92,-.04],[.92,end],[-.92,end]]])
	var plots:=preload("res://terrain/places/wheat_rear.gd").masks()
	plots.append(["wheat","11082",[[7287.18,8517.84],[7275.13,8532.94],[7282.25,8538.2],[7299.72,8538.07],[7304.57,8531.99]]])
	plots.append(["wheat","11084",[[7314.24, 8643.75], [7305.33, 8651.89], [7301.79, 8655.97], [7303.12, 8658.04], [7300.12, 8664.14], [7282.77, 8655.9], [7293.28, 8633.79], [7314.24, 8643.75]]])
	plots.append(["wheat","11051",[[7308.3, 8664.15], [7311.56, 8661.72], [7316.54, 8657.66], [7317.64, 8656.74], [7321.11, 8653.63], [7322.2, 8652.27], [7322.39, 8650.59], [7321.88, 8648.63], [7320.84, 8647.09], [7319.56, 8646.28], [7318.07, 8645.57], [7316.76, 8644.95], [7314.24, 8643.75], [7305.33, 8651.89], [7301.79, 8655.97], [7303.12, 8658.04], [7308.3, 8664.15]]])
	plots.append(["wheat","11090",preload("res://terrain/places/mai_stone.gd").LOT])
	var turn:=[]
	for corner in pumpkin_turn():turn.append([corner.x,corner.z])
	plots.append(["wheat","11049",turn])
	for run in runs:
		var spec:Array=PORCHES[run[0]]
		var anchor:Vector3=spec[0]
		var d:Vector2=spec[1]
		var xy:=[]
		for point in run[1]:
			var pos:Vector2=Vector2(anchor.x,anchor.z)+Vector2(d.y,-d.x)*point[0]+d*point[1]
			xy.append([pos.x,pos.y])
		plots.append(["wheat",run[0],xy])
	return plots

var stone:=SurfaceTool.new()

func mount(holder:Node3D):
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_smooth_group(-1)
	# Lower side of the existing walk. The kerbs stand 29–39 cm over
	# these yard mouths. The outer stones end at paving or firm ground.
	var a:=Vector3(7504.302,68.628,8444.186)
	var b:=Vector3(7505.540,68.536,8443.206)
	var shift:=Vector3(.217,-.033,.278)
	flag(a,b,b+shift,a+shift,3)
	flag(a+shift,a.lerp(b,.435)+shift,Vector3(7505.180,68.524,8444.22),Vector3(7504.861,68.472,8444.831),2)

	a=Vector3(7536.547,66.747,8430.325)
	b=Vector3(7537.327,66.739,8430.191)
	shift=Vector3(.063,-.012,.361)
	flag(a,b,b+shift,a+shift,2)

	a=Vector3(7558.451,66.811,8427.127)
	b=Vector3(7558.965,66.820,8427.049)
	shift=Vector3(.069,-.025,.425)
	flag(a,b,b+shift,a+shift,1)

	# 11093: the cobbled bay sits above the stoop. A thin open channel
	# used to drop walkers through to the lower lawn between the two.
	var o:Vector3=PORCHES[1440339][0]
	var d:=Vector3(-.374595,0.,-.927188)
	var r:=Vector3(d.z,0.,-d.x)
	a=o+.70*r-.005*d-.014*Vector3.UP
	b=o+.844*r-.005*d-.014*Vector3.UP
	flag(a,b,b+1.24*d,a+1.24*d,2)
	a=o+.703*r+1.235*d-.019*Vector3.UP
	b=o+.844*r+1.235*d-.019*Vector3.UP
	flag(a,b,b+.33*d,a+.33*d,1)

	finish(holder,"WheatEntryStones")
	# The other entries are beyond the visibility range from this stop.
	# Give this turn its own bounds so the visible stones stay with the hit.
	stone.clear()
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_smooth_group(-1)
	var turn:=pumpkin_turn()
	flag(turn[0],turn[1],turn[2],turn[3],3)
	finish(holder,"PumpkinEntryStones")

func finish(holder:Node3D,label:String):
	stone.generate_normals()
	var mesh:=stone.commit()
	var material:=StandardMaterial3D.new()
	material.vertex_color_use_as_albedo=true
	material.vertex_color_is_srgb=true
	material.roughness=.93
	mesh.surface_set_material(0,material)
	var node:=MeshInstance3D.new()
	node.name=label
	node.mesh=mesh
	holder.add_child(node)
	holder.get_node("/root/Quality").distance(node,"scenery",0.,104.)
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	var hit:=CollisionShape3D.new()
	var physical:=mesh.create_trimesh_shape()
	physical.backface_collision=true
	hit.shape=physical
	body.add_child(hit)
	node.add_child(body)

func flag(a:Vector3,b:Vector3,c:Vector3,d:Vector3,count:int):
	var shades:=[Color("847561"),Color("8b7e6b"),Color("897862")]
	for k in count:
		var x:=float(k)/count
		var y:=float(k+1)/count
		var q:=[a.lerp(b,x),a.lerp(b,y),d.lerp(c,y),d.lerp(c,x)]
		var mid:Vector3=(q[0]+q[1]+q[2]+q[3])*.25
		var bevel:=[]
		for p:Vector3 in q:bevel.append(p.move_toward(mid,.011))
		var color:Color=shades[k%3]
		face(bevel[0],bevel[1],bevel[2],bevel[3],color,Vector3.UP)
		for j in 4:
			var i:=(j+1)%4
			var u:Vector3=q[j]-Vector3.UP*.006
			var v:Vector3=q[i]-Vector3.UP*.006
			var normal:=((u+v)*.5-mid).normalized()
			face(bevel[j],bevel[i],v,u,color.darkened(.06),normal+Vector3.UP)
			if (j==1 and k<count-1) or (j==3 and k>0):continue
			face(u,v,v-Vector3.UP*.29,u-Vector3.UP*.29,color.darkened(.17),normal)

func face(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color,outside:Vector3):
	var order:=[a,b,c,a,c,d] if (c-a).cross(b-a).dot(outside)>0. else [a,c,b,a,d,c]
	for p in order:
		stone.set_color(color)
		stone.add_vertex(p)

# Only after the indexed survey cuts. Inserting vertices earlier would
# change the addresses of unrelated plots in this same prop archive.
static func replace_bale(geometry:Array):
	var points:PackedVector3Array=geometry[0].to_vector3_array()
	var first:=points.find(Vector3(7642.2686,70.18691,8315.1875))
	const COUNT:=440*3
	if first<0 or first%3 or first+COUNT>points.size() or points[first+COUNT-1].distance_to(Vector3(7640.937,70.18691,8315.987))>.01:
		push_error("Check the 13607 bale in the village prop archive")
		return
	var file:=FileAccess.open("res://terrain/places/mai_bale.bin",FileAccess.READ)
	var size:=file.get_32()
	for channel in 3:
		var stride:=16 if channel==2 else 12
		geometry[channel]=geometry[channel].slice(0,first*stride)+file.get_buffer(size*stride)+geometry[channel].slice((first+COUNT)*stride)

# Remove the awning only after the lamp and parking cuts.
static func retire_awning(geometry:Array):
	var points=geometry[0].to_vector3_array()
	for i in range(0,points.size()-665,3):
		if points[i].distance_squared_to(Vector3(7355.6465,70.47598,8643.613))>.00001:continue
		if points[i+665].distance_squared_to(Vector3(7358.8125,70.03298,8636.733))>.00001:continue
		for channel in 3:
			var stride:=16 if channel==2 else 12
			geometry[channel]=geometry[channel].slice(0,i*stride)+geometry[channel].slice((i+666)*stride)
		return
	push_error("Recheck the cafe awning in Wheat Hill")

# South highway, 麦丘村/地图/停车和过马路.json. The paint was laid
# curb-to-island in long strips. Lay short bars across the walking path,
# using the surveyed road plane and the existing 15 mm paint clearance.
# B44: remove the two reversed zeb5 sets behind the original shop pair.
# The refuge keeps the same triangle count for the downstream house cuts.
static func crossing_piece(geometry:Array, refuge:bool):
	var count:=192 if refuge else 213
	var start:int=172086 if refuge else geometry[0].size()/36-count
	var expected:=Vector3(7591.5254,70.36353,8503.902) if refuge else Vector3(7586.558,70.575676,8499.837)
	if geometry[0].slice(start*36,start*36+12).to_vector3_array()[0].distance_to(expected)>.005:
		push_error("Recheck B44 crossing packet")
		return
	var file:=FileAccess.open("res://terrain/places/mai_refuge.bin" if refuge else "res://terrain/places/mai_zebra.bin",FileAccess.READ)
	for channel in 3:
		var stride:=48 if channel==2 else 36
		var data:=file.get_buffer(192*stride)
		geometry[channel]=geometry[channel].slice(0,start*stride)+data+geometry[channel].slice((start+count)*stride)

static func shop_crossing(geometry:Array):
	const START := 542*3
	const END := 765*3
	var old:PackedVector3Array=geometry[0].to_vector3_array()
	if old.size()!=978*3 or not old[START].is_equal_approx(Vector3(7395.4194,70.27071,8583.455)) or not old[END-1].is_equal_approx(Vector3(7403.791,70.32272,8592.22)):
		push_error("Recheck the South highway paint packet")
		return
	var origin:=Vector3(7399.5,70.29391,8587.9)
	var along:=Vector3(.857493,.020209,-.514496)
	var across:=Vector3(.514496,-.000145,.857493)
	var paint:=PackedVector3Array()
	var normals:=PackedVector3Array()
	var colors:=PackedColorArray()
	var shade:Color=geometry[2].to_color_array()[START]
	var normal:=along.cross(across).normalized()
	# Preserve the unpainted refuge, 3.16 m crossing width and clear both curved kerbs.
	for side in [-1,1]:
		for j in 6:
			var mid:=origin+across*(float(side)*(1.35+j*.82))
			var a:=mid-along*1.58-across*.25
			var b:=mid-along*1.58+across*.25
			var c:=mid+along*1.58+across*.25
			var d:=mid+along*1.58-across*.25
			for p in [a,b,c,a,c,d]:
				paint.append(p)
				normals.append(normal)
				colors.append(shade)
	var replacement:=[paint.to_byte_array(),normals.to_byte_array(),colors.to_byte_array()]
	for channel in 3:
		var stride:=16 if channel==2 else 12
		geometry[channel]=geometry[channel].slice(0,START*stride)+replacement[channel]+geometry[channel].slice(END*stride)

	crossing_piece(geometry,false)

# Remove only the archived twin stacks, including their solid caps. Their
# replacements are in the house meshes generated by mai_fronts.py.
static func kitchen_stack(key:int, geometry:Array):
	const STACKS := {
		1948896: [4,120,Vector3(7405.083,79.17,8604.937)],
		2210316: [12,140,Vector3(7366.37,74.16,8640.70)],
		1404481: [28,112,Vector3(7455.5395,78.66,8459.211)],
		618129: [56,128,Vector3(7639.759,74.63,8319.313)],
		750086: [20,248,Vector3(7303.258,71.16,8650.188)]
	}
	var spec:Array=STACKS[key]
	var first:int=3*spec[0]
	var last:=first+60*3
	var points:PackedVector3Array=geometry[0].to_vector3_array()
	var centre:Vector3=spec[2]
	if points.size()!=3*spec[1]:
		push_error("Recheck wheat shop stone archive")
		return
	for j in range(first,last):
		var p:=points[j]-centre
		if p.x*p.x+p.z*p.z>.35 or p.y>.41 or p.y< -4.33:
			push_error("Recheck shop chimney before trimming")
			return
	if key==750086:
		# Six nosings and their landing finish inside the surveyed pavement.
		var out:=Vector3(.42920357,0,-.90320778)
		var centre84:=Vector3(7302.87,64.57,8640.87)
		for i in range(80*3,236*3):
			var d:=out.dot(points[i]-centre84)
			points[i]+=out*((d*.707 if d<1.09 else .775+(d-1.1)*.940)-d)
			if i>=92*3:
				points[i].y+=.014*(1+int((i-92*3)/72))
		geometry[0]=points.to_byte_array()
	for channel in 3:
		var stride:=16 if channel==2 else 12
		geometry[channel]=geometry[channel].slice(0,first*stride)+geometry[channel].slice(last*stride)

# B07. Use the same painted leaf clusters as the neighbouring orchard.
# Sample the clipped hedge surface, never the old sections in the bus path.
const Grove=preload("res://look/grove.gd")
const PLOTS=[Vector2(7493.6,8522.),Vector2(7457.8,8536.8),Vector2(7447.8,8544.1),
	Vector2(7429.8,8551.9),Vector2(7391.7,8569.9),Vector2(7379.,8578.1),
	Vector2(7366.,8589.4),Vector2(7354.4,8608.1),Vector2(7345.8,8615.2),Vector2(7511.3,8556.2)]

# The rear return at 11043 lies outside the original sample radius.
# Its triangles must stay indexed until the A01 span cuts have run.
# The immutable batch mask recognizes complete authored old hedge owners.
# Keep the stock sample/removal order and its RNG stream, even for suppressed cards.
static func hedge(geometry:Array,meshes:Array,back_corner:=false,retired:Dictionary={})->int:
	var v=geometry[0].to_vector3_array()
	var colors=geometry[2].to_color_array()
	var clusters:={}
	var kept_cards:={}
	var matched:=0
	var rng=RandomNumberGenerator.new()
	rng.seed=11040
	var cut:=PackedInt32Array()
	for i in range(0,v.size(),3):
		var a:Vector3=v[i]
		if back_corner and (a.x<7428. or a.x>7441. or a.z<8531. or a.z>8541.):continue
		if a.x<7331. or a.x>7526. or a.z<8508. or a.z>8630.:continue
		var color:Color=colors[i]
		if color.g<color.r*1.09 or color.b>color.g*.52:continue
		var pos:=Vector2(a.x,a.z)
		var group:=-1
		if back_corner:group=3
		for center:Vector2 in PLOTS:
			if pos.distance_squared_to(center)<196.:
				group=PLOTS.find(center)
				break
		if group<0:continue
		cut.append(i)
		var suppress:=not retired.is_empty() and preload("res://terrain/places/a12_hedges.gd").matches(v,i,retired)
		if suppress:matched+=1
		var b:Vector3=v[i+1]-a
		var c:Vector3=v[i+2]-a
		var n:=c.cross(b)
		var count:=floori(n.length()*16.+rng.randf())
		if count==0:continue
		n=n.normalized()
		if n.y<-.25:continue
		if not clusters.has(group):clusters[group]=Grove.begin()
		var st=clusters[group]
		if not suppress:kept_cards[group]=true
		for j in count:
			var u:=sqrt(rng.randf())
			var p:=a+b.lerp(c,rng.randf())*u+n*.045
			var tint:=color.lerp(Color("9fba5f"),rng.randf_range(.06,.37))
			var radius:=rng.randf_range(.13,.22)
			var turn:=rng.randf()*TAU
			if not suppress:Grove.card(st,p,(n+Vector3.UP*.72).normalized(),radius,turn,tint)
	# Retire the sampled faces, including their bottom caps. Other
	# plots share this packet, so preserve unselected spans byte for byte.
	for channel in 3:
		var width:=16 if channel==2 else 12
		var source:PackedByteArray=geometry[channel]
		var keep:=PackedByteArray()
		var start:=0
		for i in cut:
			if start<i:keep.append_array(source.slice(start*width,i*width))
			start=i+3
		keep.append_array(source.slice(start*width))
		geometry[channel]=keep
	for group in clusters:
		if kept_cards.has(group):meshes.append([clusters[group].commit_to_arrays(),-11040])
	return matched

static func leaves(parent,arrays,quality):
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},Mesh.ARRAY_CUSTOM_RGBA_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	var node:=MeshInstance3D.new()
	node.mesh=mesh
	node.material_override=Grove.material()
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_to_group("loose_leaves")
	parent.add_child(node)
	quality.distance(node,"scenery",0.,145.,8.)

static func attic(geometry:Array):
	# Coplanar triangles at the round reveal share one normal. At world
	# coordinates a millimetre of rounding across a thin fan is visible.
	var v=geometry[0].to_vector3_array()
	var n=geometry[1].to_vector3_array()
	var axis:=Vector3(.715,0.,.6991).normalized()
	var anchor:=Vector3(7369.97,69.30,8593.28)
	var shared:={}
	for i in range(0,v.size(),3):
		if v[i].y<72.42 or v[i+1].y<72.42 or v[i+2].y<72.42:continue
		if absf((v[i]-anchor).dot(axis))>.005 or absf((v[i+1]-anchor).dot(axis))>.005 or absf((v[i+2]-anchor).dot(axis))>.005:continue
		for j in range(i,i+3):
			var k=Vector3i(((v[j]-anchor)*500.).round())
			v[j]=shared.get_or_add(k,v[j])
			n[j]=axis if n[j].dot(axis)>0. else -axis
	geometry[0]=v.to_byte_array()
	geometry[1]=n.to_byte_array()

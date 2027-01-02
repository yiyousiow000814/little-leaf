extends Node3D
## Short ground cover. The CPU samples the same page and diagonal as the soil.
## A cell is a stable sequence of seeds; more distant tiers retain its prefix.
const EDGE := 8
const PAGE := 768
const OFFSET := Vector2i(3,3)
const MASK_SHADER := preload("res://terrain/cover/tuft.gdshader")
var pages := {}
var cells := {}
var wanted := {}
var pending := []
var jobs := {}
var meshes := []
var mat := ShaderMaterial.new()
var land: ShaderMaterial
var eye := Vector3.INF
var dirty := true
var reach:float
@onready var quality=get_node("/root/Quality")
var soil := Soil.new()
var mai_grass_data:RefCounted

func setup(world, region:Image, nature:Image):
	land=world.mats[0]
	soil.dem=world.dem
	soil.kasa_snow=world.kasa_snow
	soil.water=world.rivers
	soil.region=region
	soil.nature=nature
	mai_grass_data=preload("res://terrain/places/mai_batch2_grass.gd").shared()
	# Only the 17 low tree houses need a grass mask. The 45 cm margin
	# already includes the spread of blades outside each centre point.
	if world.has_node("elder"):
		var plots=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/plots.json"))
		plots.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/pavements.json")))
		# B40 ships its own vegetation at the new cutting height.
		var bank=JSON.parse_string(FileAccess.get_file_as_string("res://枫林隧道28/挖掉老地面的范围.json"))
		plots.append([0,0,bank["范围"]])
		var road=JSON.parse_string(FileAccess.get_file_as_string("res://公路隧道/环林公路_2739/接边.json"))
		plots.append([0,0,road["老地面让开"]])
		var east=JSON.parse_string(FileAccess.get_file_as_string("res://公路隧道/东望公路_140/接边.json"))
		plots.append([0,0,east["老地面让开"]])
		# Keep the approach verges out of the two ballast joins.
		plots.append([0,0,[[24940,7220],[24949,7220],[24949,7231],[24940,7233]]])
		plots.append([0,0,[[25106,7203],[25120,7203],[25120,7208],[25106,7208]]])
		plots.append_array(preload("res://terrain/places/oldcity_ped.gd").masks())
		plots.append(preload("res://terrain/places/terminal91.gd").paving_mask())
		plots.append(preload("res://terrain/places/ferry_yard.gd").mask())
		plots.append_array(preload("res://terrain/power/solar/apron.gd").masks())
		plots.append_array(preload("res://terrain/places/mai_verges.gd").masks())
		plots.append_array(preload("res://terrain/places/luoyu_verges.gd").entries())
		plots.append_array(preload("res://terrain/places/qiaotou_verges.gd").masks21())
		plots.append([0,0,[[9292,7077],[9311,7077],[9311,7153],[9292,7153]]])
		plots.append([0,0,[[9365,7094],[9373,7094],[9379,7126],[9365,7126]]])
		if world.has_node("StationSurvey"):
			soil.lawn=FileAccess.get_file_as_bytes("res://terrain/stations/coast/rim.bin").to_float32_array()
			plots.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://terrain/stations/paving.json")))
		for plot in plots:
			var polygon:=PackedVector2Array()
			for point in plot[2]:polygon.append(Vector2(point[0],point[1]))
			var bounds:=Rect2(polygon[0],Vector2.ZERO)
			for point in polygon:bounds=bounds.expand(point)
			var start:=Vector2i(((bounds.position-Vector2(OFFSET))/EDGE).floor())
			var finish:=Vector2i(((bounds.end-Vector2(OFFSET))/EDGE).floor())
			for i in range(start.x,finish.x+1):
				for j in range(start.y,finish.y+1):
					var cell:=Vector2i(i,j)*EDGE+OFFSET
					if not soil.tree_floors.has(cell):soil.tree_floors[cell]=[]
					soil.tree_floors[cell].append(polygon)
	var outer=world.get_node_or_null("outland")
	if outer:
		for record in outer.stores.values():
			var p:Vector3=record[0]
			soil.reserved.append(Vector3(p.x,p.z,record[1]+.25))
	# Keep the doorstep and swing arc open, even where a terrain page
	# classifies the yard as tall grass. Index only intersecting 8 m cells.
	for district in ["cape","outland"]:
		var homes=world.get_node_or_null(district)
		if not homes or not ("plans" in homes):continue
		for house in homes.plans.values():
			for door in house:
				var across:=Vector2.from_angle(door[3])
				var outside:=Vector2(-across.y,across.x)
				var depth:float=clampf(door[4]+.55,1.55,2.6)
				var center:=Vector2(door[0],door[2])+outside*(depth*.5-.12)
				var half:=Vector2(door[4]*.5+.21,depth*.5+.35)
				var span:=across.abs()*half.x+outside.abs()*half.y+Vector2.ONE*.56
				var lo:=Vector2i(((center-span-Vector2(OFFSET))/EDGE).floor())
				var hi:=Vector2i(((center+span-Vector2(OFFSET))/EDGE).floor())
				for i in range(lo.x,hi.x+1):
					for j in range(lo.y,hi.y+1):
						var cell:=Vector2i(i,j)*EDGE+OFFSET
						if not soil.approaches.has(cell):soil.approaches[cell]=[]
						soil.approaches[cell].append([center,across,half,door[1],1.25])
	# Keep the grass back from paved tunnel mouths, including the
	# approaches outside the actual vault. No clearing above the roof.
	for entry in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/cuts.json")):
		var axis=Vector2(entry[3],entry[4])
		var center=Vector2(entry[0],entry[1])+axis*6.
		var half=Vector2(12.,float(entry[5])-.18)
		reserve(center,axis,half,entry[2],1.25)
	# Grass can be rooted in a slope above the pavement and protrude
	# through the arch. Exclude only the volume between invert and crown.
	var routes:Array=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/bore.json"))
	for i in routes.size():
		var route=routes[i]
		for j in range(1,route.size()):
			var a=route[j-1]
			var b=route[j]
			var start:=Vector2(a[0],a[1])
			var delta:=Vector2(b[0],b[1])-start
			var rise:=6.6 if i<24 or i==49 else 5.7
			var center:=start+delta*.5
			var half:=Vector2(delta.length()*.5+.32,maxf(a[3],b[3])+.7)
			reserve(center,delta.normalized(),half,(a[2]+b[2]+rise-1.)*.5,(rise+1.5)*.5)
	mat.shader=MASK_SHADER
	quality.changed.connect(_quality_changed)
	_quality_changed(["plants"])
	for shape in [[9,.16,0],[5,.22,0],[4,.10,1],[3,.12,2]]:
		meshes.append(tuft(shape[0],shape[1],shape[2]))

func reserve(center:Vector2,axis:Vector2,half:Vector2,height:float,tolerance:float):
	var span=axis.abs()*half.x+Vector2(-axis.y,axis.x).abs()*half.y+Vector2.ONE*.56
	var lo=Vector2i(((center-span-Vector2(OFFSET))/EDGE).floor())
	var hi=Vector2i(((center+span-Vector2(OFFSET))/EDGE).floor())
	for i in range(lo.x,hi.x+1):
		for j in range(lo.y,hi.y+1):
			var cell=Vector2i(i,j)*EDGE+OFFSET
			if not soil.approaches.has(cell):soil.approaches[cell]=[]
			soil.approaches[cell].append([center,axis,half,height,tolerance])

func _quality_changed(keys:Array):
	if not "plants" in keys:return
	# Quality.scatter updates density on existing cells. Reuse those instances
	# while expanding or shrinking the streaming ring around a stationary eye.
	reach=quality.reach("plants",60.)
	mat.set_shader_parameter("reach",reach)
	dirty=true
	if eye.is_finite():focus(eye)

func page(origin:Vector2i,image:Image,lift:Image,tint:Image,mai_snapshot=null):
	if pages.has(origin):drop(origin)
	pages[origin]=[image,lift,tint,mai_snapshot,mai_grass_data if mai_snapshot!=null else null]
	dirty=true

func drop(origin:Vector2i):
	pages.erase(origin)
	for pos:Vector2i in cells.keys():
		if _page_origin(pos)==origin:_remove(pos)
	dirty=true

func _page_origin(pos:Vector2i)->Vector2i:
	return Vector2i((Vector2(pos-OFFSET)/PAGE).floor())*PAGE+OFFSET

func _remove(pos:Vector2i):
	var node=cells[pos][1]
	if node:
		node.visible=false
		node.queue_free()
	cells.erase(pos)

func focus(at:Vector3):
	if not dirty and eye.distance_squared_to(at)<4.:return
	eye=at
	dirty=false
	wanted.clear()
	pending.clear()
	var flat:=Vector2(at.x,at.z)
	var center:=Vector2i(((flat-Vector2(OFFSET))/EDGE).floor())*EDGE+OFFSET
	var radius:=ceili((reach+6.)/EDGE)
	for i in range(-radius,radius+1):
		for j in range(-radius,radius+1):
			var pos:=center+Vector2i(i,j)*EDGE
			var d:=flat.distance_to(Vector2(pos)+Vector2(4.,4.))
			if d>=reach+6.:continue
			var origin:=_page_origin(pos)
			if not pages.has(origin):continue
			# Keep a half-diagonal of overlap after each shader fade.
			var tier:=0 if d<reach*(16./60.)+6. else (1 if d<reach*.6+6. else 2)
			wanted[pos]=tier
			if cells.has(pos) and cells[pos][0]==tier:continue
			pending.append([d,pos])
	for pos in cells.keys():
		if not wanted.has(pos):_remove(pos)
	pending.sort_custom(func(a,b):return a[0]>b[0])

func settled()->bool:
	return not dirty and pending.is_empty() and jobs.is_empty()

func _process(_delta):
	if not land:return
	for key in ["world_density","world_tint","world_mist","lightdir"]:
		var value=land.get_shader_parameter(key)
		if value!=null and mat.get_shader_parameter(key)!=value:
			mat.set_shader_parameter(key,value)
	if dirty and eye.is_finite():focus(eye)
	if settled():return
	for pos in jobs.keys():
		var job=jobs[pos]
		if not WorkerThreadPool.is_task_completed(job.id):continue
		WorkerThreadPool.wait_for_task_completion(job.id)
		jobs.erase(pos)
		var source=pages.get(_page_origin(pos))
		if source==null or source[0]!=job.mask or source[3]!=job.mai or source[4]!=job.mai_grass:continue
		if wanted.get(pos)!=job.tier:continue
		_install(pos,job.tier,job.buffers)
	# No scene objects or GPU resources are touched in the workers. Bounded
	# batches also cap the maximum number of mesh uploads in any one frame.
	while not pending.is_empty() and jobs.size()<6:
		var pos:Vector2i=pending.pop_back()[1]
		var tier:int=wanted[pos]
		if cells.has(pos) and cells[pos][0]==tier:continue
		var origin:=_page_origin(pos)
		var source:Array=pages[origin]
		if jobs.has(pos):
			if jobs[pos].tier==tier and jobs[pos].mask==source[0] and jobs[pos].mai==source[3] and jobs[pos].mai_grass==source[4]:continue
			pending.push_front([INF,pos])
			break
		var job:=Patch.new()
		job.tier=tier
		job.mask=source[0]
		job.mai=source[3] # immutable snapshot of this page, never a live world Node
		job.mai_grass=source[4] # same immutable source-pair lifetime
		jobs[pos]=job
		job.id=WorkerThreadPool.add_task(job.grow.bind(soil,pos,pos-origin,source[1],source[2]),false,"Grass")

func _exit_tree():
	for job in jobs.values():WorkerThreadPool.wait_for_task_completion(job.id)
	jobs.clear()

func _install(pos:Vector2i,tier:int,buffers:Array):
	if cells.has(pos):_remove(pos)
	var group:Node3D
	for i in buffers.size():
		var data:PackedFloat32Array=buffers[i]
		if data.is_empty():continue
		if not group:
			group=Node3D.new()
			group.position=Vector3(pos.x,0.,pos.y)
			add_child(group)
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_colors=true
		mm.use_custom_data=true
		mm.mesh=meshes[i]
		mm.instance_count=data.size()/20
		mm.buffer=data
		var node:=MultiMeshInstance3D.new()
		node.multimesh=mm
		node.extra_cull_margin=.4
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		group.add_child(node)
		node.set_meta("quality_random",true)
		quality.scatter(node)
	cells[pos]=[tier,group]

class Soil:
	var kasa_snow
	var region:Image
	var nature:Image
	var dem:Image
	var water:Image
	var reserved:=PackedVector3Array()
	var approaches:Dictionary
	var lawn:=PackedFloat32Array()
	var tree_floors:Dictionary
	var broad:=FastNoiseLite.new()
	var clump:=FastNoiseLite.new()
	func _init():
		broad.frequency=.045
		broad.fractal_octaves=2
		clump.frequency=.34
		clump.fractal_octaves=2
		clump.seed=9

class Patch:
	# A worker-local validation counter; no shared/threaded mutation.
	var missing_yard_surface:int=0
	var id:int
	var mask:Image
	var mai
	var mai_grass
	var tier:int
	var buffers:=[]
	const STRAW:=Color(.80,.76,.47)
	const PALETTES:={
		Color("709852"):[Color("f7f5ea"),Color("8fb4e6"),Color("f7f5ea"),Color("b9a6e0")],
		Color("84a46a"):[Color("f7f5ea"),Color("f7f5ea"),Color("f6dc58"),Color("8fb4e6")],
		Color("86a563"):[Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0"),Color("f7f5ea")],
		Color("8cab66"):[Color("f7f5ea"),Color("b9a6e0"),Color("f6dc58"),Color("f7f5ea")],
		Color("8fb06b"):[Color("f7f5ea"),Color("b9a6e0"),Color("f7f5ea"),Color("f6dc58")],
		Color("92a57a"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("f7f5ea")],
		Color("93aa6e"):[Color("f6dc58"),Color("f0b4c6"),Color("f7f5ea"),Color("f6dc58")],
		Color("93ac75"):[Color("f7f5ea"),Color("b9a6e0"),Color("f7f5ea"),Color("f6dc58")],
		Color("94af73"):[Color("f7f5ea"),Color("b9a6e0"),Color("f7f5ea"),Color("8fb4e6")],
		Color("95b568"):[Color("f7f5ea"),Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0")],
		Color("96b672"):[Color("f7f5ea"),Color("f6dc58"),Color("8fb4e6"),Color("f7f5ea")],
		Color("97b378"):[Color("f7f5ea"),Color("f6dc58"),Color("f7f5ea"),Color("f7f5ea")],
		Color("97bb72"):[Color("f0a24a"),Color("f0b4c6"),Color("f7f5ea"),Color("f6dc58")],
		Color("98af82"):[Color("f7f5ea"),Color("8fb4e6"),Color("b9a6e0"),Color("f7f5ea")],
		Color("98b56a"):[Color("f7f5ea"),Color("f7f5ea"),Color("f6dc58"),Color("8fb4e6")],
		Color("99b67c"):[Color("f7f5ea"),Color("f6dc58"),Color("f7f5ea"),Color("b9a6e0")],
		Color("9abb73"):[Color("f0a24a"),Color("f0b4c6"),Color("f7f5ea"),Color("dc5a48")],
		Color("9bbb74"):[Color("f7f5ea"),Color("f0b4c6"),Color("f6dc58"),Color("f7f5ea")],
		Color("9cb670"):[Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0"),Color("f7f5ea")],
		Color("9cb974"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("8fb4e6")],
		Color("9db56f"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0")],
		Color("9db96c"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("f0a24a")],
		Color("9eaf75"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0")],
		Color("9fad71"):[Color("b9a6e0"),Color("f7f5ea"),Color("f6dc58"),Color("f7f5ea")],
		Color("9fb27a"):[Color("f6dc58"),Color("f7f5ea"),Color("f7f5ea"),Color("f0b4c6")],
		Color("9fb971"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0")],
		Color("a0ad68"):[Color("f7f5ea"),Color("f6dc58"),Color("f0a24a"),Color("b9a6e0")],
		Color("a0b777"):[Color("f6dc58"),Color("f7f5ea"),Color("b9a6e0"),Color("f6dc58")],
		Color("a2b878"):[Color("f6dc58"),Color("f7f5ea"),Color("f0b4c6"),Color("f6dc58")],
		Color("a2c074"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0")],
		Color("a3b083"):[Color("f7f5ea"),Color("b9a6e0"),Color("f6dc58"),Color("f0b4c6")],
		Color("a3bf7d"):[Color("f7f5ea"),Color("f0b4c6"),Color("b9a6e0"),Color("f7f5ea")],
		Color("a4ab6e"):[Color("f7f5ea"),Color("b9a6e0"),Color("f6dc58"),Color("f7f5ea")],
		Color("a5bc74"):[Color("f6dc58"),Color("f7f5ea"),Color("b9a6e0"),Color("f6dc58")],
		Color("a6be70"):[Color("f6dc58"),Color("f7f5ea"),Color("b9a6e0"),Color("f6dc58")],
		Color("a7ba74"):[Color("f6dc58"),Color("f0b4c6"),Color("dc5a48"),Color("f7f5ea")],
		Color("a8b277"):[Color("f0b4c6"),Color("b9a6e0"),Color("f7f5ea"),Color("f6dc58")],
		Color("a8b282"):[Color("f0b4c6"),Color("f7f5ea"),Color("f6dc58"),Color("f7f5ea")],
		Color("a9b588"):[Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0"),Color("f7f5ea")],
		Color("a9b677"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("f0b4c6")],
		Color("a9bf6d"):[Color("f6dc58"),Color("dc5a48"),Color("f7f5ea"),Color("8fb4e6")],
		Color("aab574"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("f0a24a")],
		Color("abbf6e"):[Color("f6dc58"),Color("f7f5ea"),Color("8fb4e6"),Color("f6dc58")],
		Color("adc17f"):[Color("f6dc58"),Color("f7f5ea"),Color("f0b4c6"),Color("f6dc58")],
		Color("b4bf70"):[Color("f6dc58"),Color("dc5a48"),Color("8fb4e6"),Color("f7f5ea")],
		Color("b5bb76"):[Color("dc5a48"),Color("f6dc58"),Color("f7f5ea"),Color("b9a6e0")],
		Color("bbb969"):[Color("f6dc58"),Color("f7f5ea"),Color("f6dc58"),Color("b9a6e0")],
		Color("c1bd79"):[Color("f6dc58"),Color("f0a24a"),Color("f7f5ea"),Color("f6dc58")],
		Color("c5845c"):[Color("f6dc58"),Color("f0a24a")],
		Color("c6c081"):[Color("f0b4c6"),Color("f7f5ea"),Color("b9a6e0"),Color("f0b4c6")],
		Color("d7b991"):[Color("f0b4c6"),Color("b9a6e0")],
		Color("dfb784"):[Color("f6dc58"),Color("f7f5ea")],
		Color("e0bd88"):[Color("f0b4c6"),Color("f6dc58")],
		Color("eef1ee"):[Color("f7f5ea")],
		Color("eef1f0"):[Color("f7f5ea")],
		Color("f1f2ed"):[Color("f7f5ea")],
	}

	func _flowers(base:Color)->Array:
		var best:=INF
		var blooms:Array
		for col:Color in PALETTES:
			var d:=Vector3(col.r-base.r,col.g-base.g,col.b-base.b).length_squared()
			if d<best:
				best=d
				blooms=PALETTES[col]
		return blooms

	func _sample(im:Image,u:float,v:float)->Color:
		u=clampf(u,0.,im.get_width()-1.0001)
		v=clampf(v,0.,im.get_height()-1.0001)
		var x:=int(u)
		var z:=int(v)
		u-=x
		v-=z
		var a:=im.get_pixel(x,z)
		var b:=im.get_pixel(x+1,z)
		var c:=im.get_pixel(x,z+1)
		var d:=im.get_pixel(x+1,z+1)
		return a.lerp(b,u).lerp(c.lerp(d,u),v)

	func grow(s:Soil,pos:Vector2i,offset:Vector2i,lift:Image,tint:Image):
		var x0:=(pos.x+4.)/48.-.5
		var z0:=(pos.y+4.)/48.-.5
		var tone:=_sample(s.region,x0,z0)
		var nature:=_sample(s.nature,x0,z0)
		var quantity:=nature.g*2.*64.
		var count:=int(quantity*[32.,12.,4.6][tier])
		if count==0:return
		var flowers:=_flowers(tone)
		var mid:=Color(tone.r*.90,tone.g,tone.b*.78)
		var low:=Color(tone.r*.62,tone.g*.80,tone.b*.62)
		var nearby:=PackedVector3Array()
		for silo in s.reserved:
			if Vector2(pos.x+4.-silo.x,pos.y+4.-silo.y).length()<silo.z+6.:nearby.append(silo)
		var heights:=PackedFloat32Array()
		var water:=PackedFloat32Array()
		for j in 9:
			for i in 9:
				var u:=(pos.x+i-3.)/6.
				var v:=(pos.y+j-3.)/6.
				var y:=_sample(s.dem,u,v).r
				if lift:y+=lift.get_pixel(offset.x+i,offset.y+j).r
				heights.append(y)
				water.append(_sample(s.water,u,v).r)
		if not lift:
			# A close page without a grade texture uses a 2 m mesh.
			for grid in [heights,water]:
				for j in 9:
					for i in 9:
						var k:=j*9+i
						if i%2 and j%2:grid[k]=(grid[k-8]+grid[k+8])*.5
						elif i%2:grid[k]=(grid[k-1]+grid[k+1])*.5
						elif j%2:grid[k]=(grid[k-9]+grid[k+9])*.5
		var r:=RandomNumberGenerator.new()
		r.seed=hash(pos)
		var per:=mask.get_width()/768.
		# Seeds are spatially random, but their index controls fade distance.
		# Interleave near / mid / far ranks in every density prefix here on
		# the worker to avoid reading the MultiMesh back from the GPU.
		var bag:=[]
		for kind in 4:
			var bins:=[]
			for bucket in 16:bins.append(PackedFloat32Array())
			bag.append(bins)
		var doors:Array=s.approaches.get(pos,[])
		var floors:Array=s.tree_floors.get(pos,[])
		for q in count:
			var dx:=minf(r.randf()*8.,7.9999)
			var dz:=minf(r.randf()*8.,7.9999)
			var u:=r.randf()
			var pick:=r.randf()
			var turn:=r.randf()*TAU
			var v:=r.randf()
			var px:=offset.x+dx
			var pz:=offset.y+dz
			var c:=mask.get_pixel(int(px*per),int(pz*per))
			var x:=pos.x+dx
			var z:=pos.y+dz
			# Source geometry takes precedence over stale painted roots AND
			# over old half-metre paving on the authored yard side of an edge.
			var yard_tile:int=mai_grass.v9.classify(x,z) if mai and mai_grass else 0
			if yard_tile<0 or (yard_tile==0 and mai and mai.is_paved(x,z)):continue
			var authored_paint:int=mai_grass.paint_at(x,z) if mai and mai_grass else 0
			var authored_kind:=authored_paint&255
			if authored_kind==255:continue # preserve existing gate63 no-grass ramp
			var rejected:bool=c.r8==0 or c.g8<4 or c.b>=.7
			if yard_tile>0 and (c.r8!=1 or rejected):
				# Actual yard, even if a former path left it bald. Reuse stock
				# class-1 paint, nature, clumping, seeds, colour and LOD recipe.
				authored_paint=mai_grass.v9.yard_paint(x,z)
				c=Color8(1,(authored_paint>>8)&255,0,(authored_paint>>24)&255)
			elif rejected:
				if authored_kind!=1 and authored_kind!=7:continue
				if not is_finite(mai.grass_height(x,z)):continue
				c=Color8(authored_kind,(authored_paint>>8)&255,(authored_paint>>16)&255,(authored_paint>>24)&255)
			var h:=c.g8*.01
			if x>5712. and x<5733. and z>8850. and z<8876.:
				var yard=Vector2(x-5713.3,z-8866.7).rotated(.43256)
				if yard.x>3.6 and yard.y> -7. and yard.y<8.76+.64*sin(yard.x*2.) and yard.x+.431*yard.y<15.7:continue
			if x>21384. and x<22416. and z>5820. and z<6810.:
				var edge:=Vector2(maxf(0.,absf(x-21900.)-366.),maxf(0.,absf(z-6315.)-345.)).length()
				if v>=smoothstep(52.,150.,edge) or s.kasa_snow.depth(x,z)>h:continue
			var lump:=clampf(1.+s.clump.get_noise_2d(x,z)*3.2,.08,1.5)
			if u>minf((.42+h*2.2)*lump,1.)*(1.-smoothstep(.25,.7,c.b)):continue
			var blocked:=false
			for silo in nearby:
				if (x-silo.x)*(x-silo.x)+(z-silo.y)*(z-silo.y)<silo.z*silo.z:blocked=true
			for outline in floors:
				if Geometry2D.is_point_in_polygon(Vector2(x,z),outline):blocked=true
			if blocked:continue
			var idx:=int(dx)+int(dz)*9
			var fx:=dx-int(dx)
			var fz:=dz-int(dz)
			var a:=idx
			if fx+fz>1.:
				a+=10
				fx=1.-fx
				fz=1.-fz
			var b:=idx+1 if a==idx else idx+9
			var d:=idx+9 if a==idx else idx+1
			var sx:=heights[b]-heights[a]
			var sz:=heights[d]-heights[a]
			var y:=heights[a]+fx*sx+fz*sz
			if yard_tile>0:
				# The visible authored yard owns height and slope at this exact seed.
				# The older half-metre raster can be metres above or below the face.
				var surface:Vector3=mai_grass.v9.yard_surface(yard_tile,x,z)
				if not surface.is_finite():
					missing_yard_surface+=1
					continue
				y=surface.y
				sx=surface.x if a==idx else -surface.x
				sz=surface.z if a==idx else -surface.z
			elif mai:
				var authored:float=mai.grass_height(x,z)
				if is_finite(authored):
					y=authored
					var grad:Vector2=mai.grass_gradient(x,z)
					if grad.is_finite():
						# Patch's later sign reversal expects the old triangle
						# orientation; preserve the true source world gradient.
						sx=grad.x if a==idx else -grad.x
						sz=grad.y if a==idx else -grad.y
			if sx*sx+sz*sz>.704088:continue # tan(40 degrees) squared
			if y<.02 or y<=water[a]*(1.-fx-fz)+water[b]*fx+water[d]*fz+.01:continue
			var kind:=0 if pick<.6 else 1
			if pick<(1.-c.a)*.24:kind=2
			elif h>.24 and pick>.93:kind=3
			var tall:=h*lerpf(.62,1.35,v)*lerpf(.75,1.12,lump/1.5)*(1.25 if kind==3 else 1.)
			if kind==2:tall=maxf(.13,h*1.05)
			if not s.lawn.is_empty() and x>=6080. and x<6154. and z>=10810. and z<10924.:
				var ox=x-6080.
				var oz=z-10810.
				var ix=(floori(oz)*75+floori(ox))*2
				var edge=lerpf(lerpf(s.lawn[ix],s.lawn[ix+2],fmod(ox,1.)),lerpf(s.lawn[ix+150],s.lawn[ix+152],fmod(ox,1.)),fmod(oz,1.))
				var mow=smoothstep(.24,3.8,edge+.17*lump)
				var court=absf(x-6098.-.12*(z-10854.))
				var grass=(1.-smoothstep(12.,24.,court))*(1.-smoothstep(32.,52.,absf(z-10854.)))
				mow*=1.-.91*grass
				tall=minf(tall,lerpf(.025,.124,mow)*lerpf(.76,1.18,v))*smoothstep(0.,.58,edge)
				if tall<.015:continue
			for door in doors:
				if absf(y-door[3])>door[4]:continue
				var delta:=Vector2(x,z)-Vector2(door[0])
				var axis:Vector2=door[1]
				var edge:=Vector2(absf(delta.dot(axis)),absf(delta.cross(axis)))-Vector2(door[2])
				tall*=smoothstep(0.,.55,edge.max(Vector2.ZERO).length())
			if not doors.is_empty() and tall<.025:continue
			var wide:=clampf(tall*1.15,.13,.42)
			var dry:=c.r8==6 or c.r8==8
			var g:=Color("85874f").lerp(Color("b0a663"),v) if dry else low.lerp(mid,.45+.75*v)
			if v>1.-nature.b*.8:g=g.lerp(STRAW,.6)
			var tide:=1. if dry else clampf(s.broad.get_noise_2d(x,z)*1.7+.5,0.,1.)
			if tint and not dry:
				var base:=tint.get_pixel(int(px),int(pz))
				if base.a>.5:g=g.lerp(base*(.78+.24*v),.36)
			g=Color(g.r*lerpf(.74,1.04,tide),g.g*lerpf(.88,1.,tide),g.b*lerpf(.80,.96,tide))
			var f:Color=flowers[(floori(x/5.)*7+floori(z/5.)*13)%flowers.size()] if kind==2 else STRAW
			# Match each root to its local triangle while leaving stems upright.
			if a!=idx:
				sx=-sx
				sz=-sz
			var co:=cos(turn)*wide
			var si:=sin(turn)*wide
			# MultiMesh row-major 3x4 basis and translation, leaf colour,
			# flower colour and the seed's position in the density sequence.
			bag[kind][q%16].append_array(PackedFloat32Array([
				co,0.,si,dx, sx*co-sz*si,tall,sx*si+sz*co,y-.013, -si,0.,co,dz,
				g.r,g.g,g.b,1., f.r,f.g,f.b,(q+.5)/(32.*quantity)]))
		for bins in bag:
			var packed:=PackedFloat32Array()
			for bucket in bins:packed.append_array(bucket)
			buffers.append(packed)

func _blade_point(surface:SurfaceTool,p:Vector3,up:float,petal:=0.):
	surface.set_normal(Vector3.UP)
	surface.set_uv(Vector2(petal,up))
	surface.set_color(Color.WHITE)
	surface.add_vertex(p)

func tuft(n:int,spread:float,head:int)->ArrayMesh:
	var r:=RandomNumberGenerator.new()
	r.seed=41+n+head*7
	var s:=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in n:
		var a:=i*2.4+r.randf_range(-.3,.3)
		var d:=Vector3(cos(a),0,sin(a))
		var side:=Vector3(-d.z,0,d.x)
		var o:=d*spread*r.randf_range(.1,1.)
		var h:=r.randf_range(.55,1.)
		var lean:=r.randf_range(.12,.5)
		var w:=r.randf_range(.036,.068)
		if head:
			h=r.randf_range(.8,1.1)
			w=.016
			lean*=.5
		# A slight twist catches the silhouette. The top third curves outward.
		var m:=o+d*lean*.24*h+Vector3.UP*h*.54
		var e:=o+d*lean*h+Vector3.UP*h+side*r.randf_range(-.1,.1)
		var rim:=(side+d*r.randf_range(-.35,.35))*w
		var verts:=[o-side*w*.78,o+side*w*.78,m-rim,m+rim,e]
		for k in [0,1,2,1,3,2,2,3,4]:
			_blade_point(s,verts[k],[0.,0.,.54,.54,1.][k])
		if head==1:
			# Cupped five-petal flowers with a recessed pollen centre.
			var q:=r.randf_range(.052,.084)
			var normal:=(Vector3.UP+d*r.randf_range(-.7,.7)).normalized()
			var across:=side.cross(normal)
			var pollen:=e+normal*q*.17
			for j in 5:
				var angle:=a+j*TAU/5.
				var radial:=cos(angle)*across+sin(angle)*side
				var axis:=radial.cross(normal)
				var l:=e+radial*q*.31
				var middle:=e+radial*q*.76+normal*q*.17
				var end:=e+radial*q+normal*q*.31
				var left:=middle+axis*q*.42
				var right:=middle-axis*q*.42
				var next:=e+(cos(angle+TAU/5.)*across+sin(angle+TAU/5.)*side)*q*.31
				for p in [l,left,right,left,end,right,l,right,next]:
					_blade_point(s,p,1.,1.)
				for p in [pollen,l,next]:_blade_point(s,p,1.,2.)
		elif head==2:
			# Open oat clusters, with a tapered spine and alternating branches.
			var spine:=(Vector3.UP+d*.22)*r.randf_range(.17,.25)
			for j in 6:
				var stem:=e+spine*(j*.14)
				var out:=side*(1. if j%2 else -1.)*lerpf(.056,.017,j*.2)
				var point:=stem+out+spine*.45
				var body:=stem.lerp(point,.4)
				var half_width:=(side+d*.6)*.016
				for p in [stem,body-half_width,body+half_width,body-half_width,point,body+half_width]:
					_blade_point(s,p,1.,1.)
	s.index()
	s.set_material(mat)
	return s.commit()

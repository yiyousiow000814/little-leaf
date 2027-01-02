extends RefCounted
## Current #740 closed vehicles. Keep meshes per active district, not per parking spot.
const DIR="res://terrain/fleet/"
const COAT=preload("res://terrain/leafcar/finish.gdshader")
const PANE=preload("res://terrain/leafcar/pane.gdshader")
const REGIONS={
	"oldcity":"jiu","star":"xing","fogport":"yuan","coast":"hai","breeze":"ye",
	"canopy":"sen","cherry":"ying","cloud":"yun","maple":"feng","crane":"he",
	"antler":"lu","sheaves":"cen","viaduct":"qiao","kiln":"yan","oasis":"sha",
	"onsen":"wu","snow":"dun","leaf":"dou"
}
const BLINDS={
	"feng":["枫林城","MAPLE"],"xing":["星川","STAR"],"dou":["小叶镇","LEAF"],
	"jiu":["旧城","OLD TOWN"],"he":["白鹤城","CRANE"],"wu":["雾泉乡","MIST"],
	"sen":["森林","FOREST"],"hai":["海边","COAST"],"lu":["鹿鸣原","ANTLER"],
	"sha":["绿洲","OASIS"],"cen":["千层湾","BAY"],"ying":["樱花","CHERRY"],
	"pass":["雪口驿","PASS"],"dun":["雪山","SNOW"],"ye":["热带岛","ISLAND"],
	"yan":["红岩","CANYON"]
}
const PLATES={
	"dou":["叶","LF"],"hai":["海","SE"],"sen":["林","FO"],"xing":["星","ST"],
	"feng":["枫","MA"],"he":["鹤","CR"],"ying":["樱","SK"],"ye":["椰","PA"],
	"yan":["岩","RO"],"wu":["泉","MI"],"lu":["鹿","DE"],"cen":["湾","TE"],
	"qiao":["桥","BR"],"dun":["雪","SN"],"pass":["雪","SN"],"sha":["沙","SA"],
	"yuan":["灯","LA"],"jiu":["旧","OL"],"yun":["云","CL"]
}
# Legacy road mesh dimensions. Identify by the complete four wheel pattern,
# with additional checks for the windscreen, tail lamps or chassis.
const BODY={0x567f72:["b",1026],0xd27f41:["b",1026],0xb85036:["b",1026],
	0x5e7d88:["g",726],0x65906e:["g",726],0xf4efd9:["a",786],0xb74230:["f",1290]}
# reg_coach uses four 24-sided tyres and a separate two-tone shell.
const COACH={0x3e8079:["b",13326,0x27394a],0x4c9074:["b",13326,0x27394a],
	0xd27f41:["b",13326,0x27394a],0xb85036:["b",13326,0x27394a],
	0x5e7d88:["g",13506,0xbdc7bb],0x65906e:["g",13506,0xbdc7bb],
	0xf4efd9:["a",13272,0x4998ba],0xb74230:["f",13686,0xbdc7bb]}
var records:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(DIR+"catalog.json"))
var cache={}
var sun_level=-1.


static func paint(colors,i):
	return colors[i].to_rgba32()>>8

static func wheels(colors,i,stride):
	if i+4*stride>colors.size():return false
	for j in 4:
		var k=i+j*stride
		if paint(colors,k)!=0x303132 or paint(colors,k+stride-1)!=(0xb8af9c if stride==78 else 0x99836a):return false
	return true

# Runs in the existing cell worker, after whole-object suspension, grading
# and lamp corrections. No scene tree access or GPU allocation here.
func extract(source:String,offset:int,geo:Array,items:Array)->int:
	# The two Antler cells contain only opposite halves of one ambulance.
	# The light bar is over the positive-Z axle. Use the surveyed tyre lows,
	# not the centre of either half. The atlas validates the source byte length.
	if source=="town/antler/town_traffic00.bin" and offset in [2311643,2342525]:
		var front=offset==2342525
		var expected=7929 if front else 5343
		if geo[0].size()!=expected*12:return 0
		if front:
			var nose=Vector3(.2583,.06667,3.318).normalized()
			var up=Vector3(2.176,-.00078,-.169).cross(nose).normalized()
			if up.y<0.:up=-up
			var pose=Transform3D(Basis(nose.cross(up),up,-nose),Vector3(26707.51,33.069,9441.2))
			items.append(["a_lu",pose,2311,Color.TRANSPARENT,0,expected])
		for channel in 3:geo[channel]=PackedByteArray()
		return 1
	var region=REGIONS.get(source.get_slice("/",1))
	if region==null or geo[0].size()<696*12:return 0
	var pts=geo[0].to_vector3_array()
	var colors=geo[2].to_color_array()
	var keep=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var cursor=0
	var count=0
	var i=108
	while i+312<=pts.size():
		var regional=paint(colors,i)==0x30323c and i>=840 and paint(colors,i-840)==0x27394a
		if not regional and (paint(colors,i)!=0x303132 or paint(colors,i-1)==0x303132):
			i+=3
			continue
		var stride=78
		var start=i-384
		var size=696
		var family="car"
		if regional:
			start=i-840
			stride=1800
			var body=COACH.get(paint(colors,start+200))
			if body==null or start+body[1]>pts.size() or paint(colors,start+body[1]-1)!=body[2]:
				i+=3
				continue
			var complete=true
			for j in 4:
				if paint(colors,i+j*stride)!=0x30323c or paint(colors,i+j*stride+1728)!=0x52585b:complete=false
			if not complete:
				i+=3
				continue
			family=body[0]
			size=body[1]
		elif i>=468 and paint(colors,i-84)==0xf1dfbb and wheels(colors,i,648):
			stride=648
			start=i-468
			size=3060
		elif not wheels(colors,i,78):
			i+=3
			continue
		elif paint(colors,i-1)==0xf6e9cc:
			start=i-108
			var chassis=BODY.get(paint(colors,start))
			if chassis==null or paint(colors,start+36)!=0x51707c:
				i+=312
				continue
			family=chassis[0]
			size=chassis[1]
		elif start<cursor or paint(colors,start+162)!=0x51707c or paint(colors,start+204)!=0xae2822:
			i+=312
			continue
		var code=family+"_"+region
		if start<cursor or start+size>pts.size() or not records.has(code) or (not regional and family!="car" and paint(colors,start+size-1)!=0x384744):
			i+=4*stride
			continue
		var contacts=[]
		for j in 4:
			if regional:
				var tire=pts.slice(i+j*stride,i+j*stride+216)
				var hub=Vector3.ZERO
				for v in tire:hub+=v-tire[0]
				hub=tire[0]+hub/216.
				var low=hub.y
				for v in tire:low=minf(low,v.y)
				contacts.append(Vector3(hub.x,low,hub.z))
				continue
			var k=i+j*stride+(54 if stride==78 else 108)
			contacts.append((pts[k]+pts[k+1])*.5)
		var forward=(contacts[2]-contacts[0]+contacts[3]-contacts[1])*.5
		var across=(contacts[1]-contacts[0]+contacts[3]-contacts[2])*.5
		var up=across.cross(forward).normalized()
		if up.y<0.:up=-up
		var center=(contacts[0]+contacts[1]+contacts[2]+contacts[3])*.25
		var end=start+size
		var serial=absi(hash(Vector2i(roundi(center.x*10),roundi(center.z*10))))%10000
		if code=="car_xing" and (serial%17!=0 or forward.length()<2.9):code="car_xc"
		# Identify the source chassis from its original wheelbase. The new
		# passenger bay extends beyond the survey by 60 cm at each end.
		var survey_length=records[code].get("survey_length",records[code].length)
		if up.y<.98 or forward.length()<1.1 or across.length()<.65 or survey_length>forward.length()/.64+.45:
			i+=4*stride
			continue
		# Keep the longer rear corners off the two wash canopies. Move
		# parallel to the surveyed ground so tyres stay on the same plane.
		var shift=Vector3.ZERO
		if code=="b_xing" and offset==2075935 and center.distance_to(Vector3(26027.53,23.71,10542.73))<.1:
			shift=Vector3(.284,0.,.282)
		elif code=="b_sen" and offset==1706796 and center.distance_to(Vector3(3950.30,77.33,7499.40))<.1:
			shift=Vector3(-.60,0.,-.022)
		center+=shift.slide(up)
		var right=forward.cross(up).normalized()
		var pose=Transform3D(Basis(right,up,-forward.normalized()),center-up*.003)
		if code=="car_yuan":pose=harbour_pose(pose)
		# The town sample supports its original family's paint variants.
		var tint=Color.TRANSPARENT
		if code=="car_dou":
			var rgb=colors[start+48]
			tint=Color(rgb.r,rgb.g,rgb.b,1.)
		# B18 / Oasis 3547: the author explicitly marks this parked car as not drawn.
		# Keep the original extraction (including removal of the old geometry).
		var omit_oasis3547: bool = source == "town/oasis/town_traffic00.bin" and offset == 1308530 and code == "car_sha" and size == 696 and center.distance_squared_to(Vector3(13654.779785,84.691998,7727.979980)) < .0001
		if not omit_oasis3547:
			items.append([code,pose,serial,tint,start,size])
		for channel in 3:
			var width=16 if channel==2 else 12
			keep[channel].append_array(geo[channel].slice(cursor*width,start*width))
		count+=1
		cursor=end
		i=end+108
	if count:
		for channel in 3:
			keep[channel].append_array(geo[channel].slice(cursor*(16 if channel==2 else 12)))
			geo[channel]=keep[channel]
	return count

func daylight(sun:float):
	if absf(sun-sun_level)<.002:return
	sun_level=sun
	for key in cache.keys():
		var mesh=cache[key].get_ref()
		if not mesh:
			cache.erase(key)
			continue
		for slot in mesh.get_surface_count():illuminate(mesh.surface_get_material(slot))

func illuminate(finish):
	var day=clampf(sun_level,0.,1.)
	finish.set_shader_parameter("day_sky",Vector3(.09,.14,.32).lerp(Vector3.ONE,day))
	finish.set_shader_parameter("day_ground",Vector3(.105,.085,.15).lerp(Vector3.ONE,day))
	finish.set_shader_parameter("evening",1.-day)

var cab_pivots:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(DIR+"coachbuilt/pivots.json"))

func mesh_for(code:String)->ArrayMesh:
	if cache.has(code):
		var cached=cache[code].get_ref()
		if cached:return cached
	var path=DIR+("coachbuilt/" if cab_pivots.has(code) else "")+code+".bin"
	var file=FileAccess.open(path,FileAccess.READ)
	var size=file.get_32()
	var data=file.get_buffer(file.get_length()-4).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var mesh=ArrayMesh.new()
	var at=0
	while at<data.size():
		var blocks=[]
		for j in 8:
			var length=data.decode_u32(at)
			at+=4
			blocks.append(data.slice(at,at+length))
			at+=length
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=blocks[0].to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=blocks[1].to_vector3_array()
		a[Mesh.ARRAY_COLOR]=blocks[2].to_color_array()
		a[Mesh.ARRAY_TEX_UV]=blocks[3].to_vector2_array()
		a[Mesh.ARRAY_TEX_UV2]=blocks[4].to_vector2_array()
		a[Mesh.ARRAY_INDEX]=blocks[5].to_int32_array()
		var lods={}
		if blocks[6].size()<blocks[5].size():lods[.038 if cab_pivots.has(code) else .013]=blocks[6].to_int32_array()
		if blocks[7].size()<blocks[6].size():lods[.145 if cab_pivots.has(code) else .065]=blocks[7].to_int32_array()
		var slot=mesh.get_surface_count()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],lods)
		var finish=ShaderMaterial.new()
		finish.shader=PANE if slot else COAT
		finish.set_shader_parameter("shuttle",records[code].has("steering"))
		if not slot:
			var district=records[code].region
			var rough=district in ["dun","sha","cen","yan","sen","lu","pass"]
			finish.set_shader_parameter("mud_a",.49 if rough else .056)
			if district in ["dun","pass"]:finish.set_shader_parameter("mud",Color("e3e9ec"))
			var ax=records[code].axles
			var hubs=PackedVector3Array([Vector3.ZERO,Vector3.ZERO,Vector3.ZERO])
			for j in ax.size():hubs[j]=Vector3(ax[j][0],ax[j][1],ax[j][2])
			finish.set_shader_parameter("road_model",true)
			if cab_pivots.has(code):
				finish.set_shader_parameter("coachbuilt",true)
				var pivot=cab_pivots[code]
				finish.set_shader_parameter("steering_at",Vector3(pivot[0],pivot[1],pivot[2]))
			if records[code].has("steering"):
				var feet=PackedVector2Array()
				for seat in records[code].seats:feet.append(Vector2(seat[0],seat[2]))
				if not records[code].automatic:
					feet.append(Vector2(records[code].steering[0],records[code].steering[2]+.427))
				assert(feet.size()<=20)
				finish.set_shader_parameter("seat_count",feet.size())
				feet.resize(20)
				finish.set_shader_parameter("seat_feet",feet)
				var gates=records[code].gates
				var centres=Vector2((gates[0][0]+gates[0][1])*.5,(gates[-1][0]+gates[-1][1])*.5)
				finish.set_shader_parameter("gate_centres",centres)
				finish.set_shader_parameter("cabin_half_width",records[code].dimensions[0]*.439)
				finish.set_shader_parameter("cabin_half_length",records[code].dimensions[2]*.5)
				var pivot=records[code].steering
				finish.set_shader_parameter("steering_at",Vector3(pivot[0],pivot[1],pivot[2]))
			finish.set_shader_parameter("axles",hubs)
			finish.set_shader_parameter("axle_count",ax.size())
			if ax.size()>=2:finish.set_shader_parameter("wheels",Vector3(-ax[-1][2],-ax[0][2],ax[0][1]))
		illuminate(finish)
		mesh.surface_set_material(slot,finish)
	cache[code]=weakref(mesh)
	return mesh

class Plate extends Label3D:
	var initials=[]
	var code=""
	var number=0

	func setup(region,model,id):
		initials=region
		code=model
		number=id
		translate_plate()

	func _notification(what):
		if what==NOTIFICATION_TRANSLATION_CHANGED and not initials.is_empty():translate_plate()

	func translate_plate():
		var zh=TranslationServer.get_locale().begins_with("zh")
		var prefix=initials[0 if zh else 1]
		if code.begins_with("b_"):prefix+="客" if zh else "B"
		if code.begins_with("g_"):prefix+="货" if zh else "G"
		text=prefix+" %04d"%number
		if code=="destination":text=initials[0 if zh else 1]

const FINISHED = {"car_yuan":"yuan","car_xing":"xing","car_dou":"v2","car_dun":"dun","car_jiu":"jiu","car_feng":"feng","car_he":"he"}
# B39. Lateral clearance at the gate, in metres towards the passenger
# side. In three single-width drives, reverse into the space instead.
const HARBOUR_BAYS = {
	Vector2i(234104,132523): 0.30,
	Vector2i(234314,132615): 0.35,
	Vector2i(234610,134086): 0.25,
	Vector2i(234930,135136): -1.,
	Vector2i(236452,134062): 0.25,
	Vector2i(236024,135683): 0.05,
	Vector2i(236222,135429): -1.,
	Vector2i(235793,135965): 0.20,
	Vector2i(235961,135908): 0.25,
	Vector2i(236823,129130): 0.10,
	Vector2i(238124,135222): 0.05,
	Vector2i(239290,134882): 0.10,
	Vector2i(239521,130851): 0.10,
	Vector2i(239590,131049): 0.05,
	Vector2i(240313,130976): 0.05,
	Vector2i(240439,130693): 0.05,
	Vector2i(240775,131107): 0.10,
	Vector2i(241310,132868): -1.,
	Vector2i(240945,134330): 0.15,
	Vector2i(241322,132922): 0.15,
	Vector2i(240694,133892): 0.05,
}
static func harbour_pose(pose: Transform3D) -> Transform3D:
	var address := Vector2i(roundi(pose.origin.x*10),roundi(pose.origin.z*10))
	var room: float = HARBOUR_BAYS.get(address,0.)
	if room < 0.:return pose.rotated_local(Vector3.UP,PI)
	if room > 0.:return pose.translated_local(Vector3.LEFT*room)
	# At the cranes the district survey sampled ground below the quay.
	# The front tyres of the eastern pair sit on the 18.5 mm dock lip.
	if address in [Vector2i(243094,128175),Vector2i(243146,128163),Vector2i(242672,128360)]:
		var quay := address.x!=242672
		pose.basis=Basis(Vector3.UP,atan2(pose.basis.z.x,pose.basis.z.z))*Basis(Vector3.RIGHT,atan(.0185/2.485) if quay else 0.)
		pose.origin.y=7.742+(.0093 if quay else 0.)
	return pose

var claimed := {}
func park(parent:Node3D,item:Array,sky):
	if not FINISHED.has(item[0]):return mount(parent,item[0],item[1],item[2])
	if claimed.has(item[1].origin): return null
	var car=preload("res://terrain/leafcar/leaf_six.gd").new()
	car.set_meta("fleet_model",item[0])
	car.registration=item[2]
	car.configure(FINISHED[item[0]],item[3])
	car.sky=sky
	car.lamps_auto=false
	car.transform=item[1]
	parent.add_child(car)
	return car

func mount(parent:Node3D,code:String,pose:Transform3D,number:int):
	var node=MeshInstance3D.new()
	node.mesh=mesh_for(code)
	node.name=code
	node.transform=pose
	node.layers=2
	node.set_meta("fleet_model",code)
	parent.add_child(node)
	var data=records[code]
	if data.has("seats"):
		node.set_meta("passenger_seats",data.seats)
		node.set_meta("shuttle_gates",data.gates)
		node.set_meta("shuttle_grips",data.grips)
		node.set_meta("pole_x",data.pole_x)
		node.set_meta("automatic",data.automatic)
		for marker in data.signs:
			var blind=Plate.new()
			blind.position=Vector3(marker[0],marker[1],marker[2])
			blind.rotation.y=deg_to_rad(marker[3])
			blind.layers=2
			blind.font_size=68
			blind.pixel_size=.00188*minf(1.,(minf(3.18,data.dimensions[1])-2.546)/.65)
			blind.outline_size=0
			blind.modulate=Color("ffcb71")
			blind.double_sided=false
			preload("res://quality/access.gd").current().distance(blind,"scenery",0.,32.)
			node.add_child(blind)
			blind.setup(BLINDS[code.trim_prefix("b_")],"destination",0)
		var extents=node.mesh.get_aabb()
		var rear=extents.end.z-.353
		var front=extents.position.z+.354
		for side in [-1,1]:
			if code=="b_feng" and side>0:continue
			var signboard=Plate.new()
			signboard.position=Vector3(0.,2.38,(front+.083 if side<0 else rear-.027))
			signboard.rotation.y=PI if side>0 else 0.
			signboard.layers=2
			signboard.font_size=72
			signboard.pixel_size=.00169
			signboard.outline_size=0
			signboard.modulate=Color("ffe2a0")
			signboard.double_sided=false
			preload("res://quality/access.gd").current().distance(signboard,"scenery",0.,11.)
			node.add_child(signboard)
			signboard.setup(BLINDS[code.trim_prefix("b_")],"destination",0)
	for at in data.plates:
		var plate=Plate.new()
		plate.position=Vector3(at[0],at[1],at[2]+.004*signf(at[2]))
		plate.rotation.y=PI if at[2]<0. else 0.
		plate.layers=2
		plate.font_size=60
		plate.pixel_size=.00132
		plate.outline_size=0
		plate.modulate=Color(data.ink)
		plate.double_sided=false
		plate.shaded=true
		preload("res://quality/access.gd").current().distance(plate,"scenery",0.,18.)
		node.add_child(plate)
		plate.setup(PLATES[data.region],code,number)
	return node

# Only a car in operation needs a unique finish. The world keeps parked cars
# on shared surfaces. Animating a single vehicle must not alter its neighbours.
func controls(car:MeshInstance3D,spin:float,steer:float,lamps:Vector4,blink:=Vector2.ZERO,gate:=0.):
	var paintwork=car.get_surface_override_material(0)
	if not paintwork:
		paintwork=car.mesh.surface_get_material(0).duplicate()
		car.set_surface_override_material(0,paintwork)
	illuminate(paintwork)
	paintwork.set_shader_parameter("wheel_pose",Vector2(spin,clampf(steer,-.19,.19)))
	paintwork.set_shader_parameter("lamps",lamps)
	paintwork.set_shader_parameter("blink",blink)
	if car.has_meta("passenger_seats"):
		var glass=car.get_surface_override_material(1)
		if not glass:
			glass=car.mesh.surface_get_material(1).duplicate()
			car.set_surface_override_material(1,glass)
		illuminate(glass)
		for finish in [glass,paintwork]:finish.set_shader_parameter("gate_open",clampf(gate,0.,1.))
	var light=car.get_node_or_null("Cabin")
	if lamps.w>0. and not light:
		light=OmniLight3D.new()
		light.name="Cabin"
		light.light_color=Color("ffe5ba")
		light.light_cull_mask=2
		var size=car.get_aabb().size
		light.position=Vector3(0.,size.y*.79,-size.z*(.29 if size.z>5. else .08))
		light.omni_range=minf(size.y*.7,1.54)
		car.add_child(light)
	if light:light.light_energy=lamps.w*1.25

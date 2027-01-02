extends RefCounted
## One overlay per village. Use the same triangle IDs for display and collision.
const TOWN_COURSES=["brine","shingle","tea","olive","seagate","westbay","strand","pans","heron","ridge","nori","indigo","cedar","barley","bamboo","sail","plum","persimmon","oyster","aurora","dairy","fishnet","resin","lantern","windgrass","sandpost","moss","coconut"]
const PANEL_COURSES=["dongcha","huwei","dukou","nanmai","wheat","luoyu","qiaotou"]
const NAMES=["dongcha","huwei","dukou","nanmai","wheat","luoyu","qiaotou"]
const DIR="res://terrain/places/"
const WINDOWS = ["qiaotou","luoyu","wheat","nanmai","dongcha","huwei","dukou","snowgate"]
const MAI_MOVES={"11042":Vector3(-2.38,0,-5.23),"11066":Vector3(1.79,0,-.59),"11082":Vector3(4.10,0,3.28)}
const MAI_LANDINGS={"11059":1.36,"11063":.34}
const FerryYard=preload("res://terrain/places/ferry_yard.gd")
# Exact author 7c39c1fe joint fixture schedule, bound to the immutable
# original 44-row parking table. Row ordinals are zero-based, not object IDs.
const MAI_PARKING_SOURCE="wheat/village.bin"
const MAI_PARKING_SHA256="b98f5f8144ca6ee4380713a815d598895b165517a2bdb0baec5dba6f3e71e523"
const MAI_PARKING_DELETE=[10,16,18,21,22,24,25,26,29,30,32,33,34,35,36,37,38,39,40,41,42]
const MAI_PARKING_MOVE={12:Vector3(0,.125,0),14:Vector3(-.02,.004,-.02),15:Vector3(-.03,0,0),17:Vector3(0,-.021,0),19:Vector3(-.07,.114,-.19),20:Vector3(0,.56,0),23:Vector3(-.02,-1.417,0)}
# Row 11 has nonuniform authored face moves and is deliberately held. Rows
# 13/31 already match the final authored XZ centre, so must not move twice.
# Row 28 is the pre-existing A07 skip. Row 43 has no authored raw owner.
var shifts={}
var windows={}
var shells={}
var props={}
var redirects={}
var live={}
var mai_parking_live_mode:=false
var mai_parking_failed:=false

static func survey(slug:String)->Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(DIR+slug+"_survey.json"))

static func styles(data:Dictionary):
	for slug in NAMES:data.merge(survey(slug).styles,true)

static func cuts(data:Dictionary):
	for slug in NAMES:
		var path="wheat/village.bin" if slug=="wheat" else "wheat/"+slug+"/village.bin"
		var info=survey(slug)
		var spans=info.spans
		for offset in spans:
			var rec=spans[offset]
			var page=info.get("overlay",path) if int(offset)==int(info.key) else path
			data.get_or_add(page,{}).get_or_add(offset,[rec[0],[]])[1].append_array(rec[1])

var shutters := {}
func load_windows(slug,path):
	var f:=FileAccess.open(DIR+slug+"_windows.bin",FileAccess.READ)
	var panel:Dictionary=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var strips=f.get_buffer(f.get_length()-f.get_position())
	if slug=="wheat":
		var detail=FileAccess.open(DIR+"mai_shutters.bin",FileAccess.READ)
		var pages=JSON.parse_string(detail.get_buffer(detail.get_32()).get_string_from_utf8())
		for key in pages:
			var block=pages[key][0]
			for part in block:part[0]+=strips.size()
			panel[key]=block
			if not pages[key][1].is_empty():shutters[int(key)]=pages[key][1]
		strips.append_array(detail.get_buffer(detail.get_length()-detail.get_position()))
	windows[path]=[panel,strips]

func reserve(materials,maps):
	for district in TOWN_COURSES:
		var path="town/"+district+"/houses"
		var table=JSON.parse_string(FileAccess.get_file_as_string("res://"+path+".json"))
		for i in table.streams.size():
			var source=path+("%02d.bin"%i)
			var cladding=preload("res://terrain/hand/snowgate.gd").new()
			cladding.reserve_panels(materials,maps,table.streams[i],"res://"+source,table.anchors)
			shells[source]=cladding
	load_windows("snowgate","town/snowgate/houses00.bin")
	for slug in NAMES:
		var info=survey(slug)
		var owners={}
		for id in info.ids:owners[id]=true
		var shell=preload("res://terrain/hand/snowgate.gd").new()
		var dir="wheat/" if slug=="wheat" else "wheat/"+slug+"/"
		shell.reserve(materials,maps,"res://"+dir+"homes",owners,slug in PANEL_COURSES)
		shells[dir+"homes.bin"]=shell
		if slug in WINDOWS:load_windows(slug,dir+"homes.bin")
		if info.has("shift"):shifts[dir+"homes.bin"]=info.shift
		props[dir+"village.bin"]=info
		if info.has("overlay"):redirects.get_or_add(info.overlay,{})[int(info.key)]=dir+"village.bin"

# Before accepting any geometry snapshot, confirm the loaded parking poses
# equal the full unchanged author-base survey (all 44 rows, every field).
func mai_author_parking_ready()->bool:
	return props.has(MAI_PARKING_SOURCE) and _mai_author_parking_info_valid(props[MAI_PARKING_SOURCE])

func _mai_author_parking_info_valid(info:Dictionary)->bool:
	if FileAccess.get_sha256(DIR+"wheat_survey.json")!=MAI_PARKING_SHA256:return false
	var stock=survey("wheat")
	return info.has("cars") and info.cars is Array and info.cars.size()==44 and stock.has("cars") and info.cars==stock.cars

func park(node,info,sky,registration:int,mai_author_ready:=false)->bool:
	if mai_author_ready and not _mai_author_parking_info_valid(info):
		push_error("Maiqiu author parking source differs from the frozen 44-row survey")
		return false
	const Car=preload("res://terrain/leafcar/vehicle.gd")
	const Paint=preload("res://terrain/places/snowgate_cars.gd").COLOURS
	for index in info.cars.size():
		var row=info.cars[index]
		if mai_author_ready and index in MAI_PARKING_DELETE:
			registration+=1
			continue
		if row[7]==152642 and absf(row[1]-10083.75)<.01:
			var pose=Transform3D(Basis(Vector3.UP,-PI*.5+.153),FerryYard.SPACE)
			FerryYard.park(node,pose,registration)
			registration+=1
			continue
		# A07 replaces the complete parking bay, including its old display car.
		if row[7]==210932 and absf(row[1]-7281.2)<.01:
			registration+=1
			continue
		var car=Car.new()
		car.sky=sky
		car.lamps_auto=false
		car.registration=registration
		registration+=1
		car.fleet_paint=Color(Paint[row[0]])
		var up=Vector3(-row[5],1.,-row[6]).normalized()
		var orient=Basis(Quaternion(Vector3.UP,up))*Basis(Vector3.UP,-PI*.5-row[4])
		var origin:=Vector3(row[1],row[2]-.003,row[3])
		if mai_author_ready:origin+=MAI_PARKING_MOVE.get(index,Vector3.ZERO)
		car.transform=Transform3D(orient,origin)
		node.add_child(car)
		var body=StaticBody3D.new()
		body.collision_layer=16
		body.collision_mask=0
		var hull=CollisionShape3D.new()
		hull.shape=BoxShape3D.new()
		hull.shape.size=Vector3(1.54,1.4,3.29)
		hull.position.y=.81
		body.add_child(hull)
		car.add_child(body)
	return true

# A post-install source inconsistency is a sticky acceptance failure, not
# permission to mount the legacy cars over an already published snapshot.
# The coordinator owns rollback; remove only this inconsistent parking root.
func _reject_mai_parking(parent,reason:String)->void:
	if mai_parking_failed:return
	mai_parking_failed=true
	var coordinator=parent.get_parent().get("mai_batch2")
	if is_instance_valid(coordinator) and coordinator.has_method("reject_entries"):
		coordinator.reject_entries(reason)
	else:push_error(reason)

func focus(parent,eye:Vector3):
	if "--lamp-baseline" in OS.get_cmdline_user_args():return
	for source in props:
		var info=props[source]
		var b=info.bounds
		var pt=Vector2(eye.x,eye.z)
		var dist=pt.distance_to(pt.clamp(Vector2(b[0],b[1]),Vector2(b[2],b[3])))
		# Places publishes this flag for the same generation of the authored
		# geometry snapshot. Never suppress another village or activate cars
		# from an unaccepted source. Reconcile only on that generation switch.
		var mai_ready:bool=source==MAI_PARKING_SOURCE and parent.mai_batch2_install_ready and parent.mai_joint_snapshot.valid and parent.mai_batch2_pair_ready
		if source==MAI_PARKING_SOURCE and mai_parking_failed:continue
		var rebuild:bool=source==MAI_PARKING_SOURCE and live.has(source) and mai_parking_live_mode!=mai_ready and dist<=420.
		if live.has(source):
			if dist>420.:
				if source==MAI_PARKING_SOURCE:
					var old:Node3D=live[source]
					parent.remove_child(old)
					old.free()
				else:live[source].queue_free()
				live.erase(source)
			elif rebuild:
				# Remove visuals and physics synchronously before publishing any
				# replacement root. Never let the old and new trees coexist.
				var old:Node3D=live[source]
				parent.remove_child(old)
				old.free()
				live.erase(source)
				if mai_ready and not _mai_author_parking_info_valid(info):
					_reject_mai_parking(parent,"Maiqiu parking generation rejected: invalid source")
					continue
		if not live.has(source) and (dist<370. or rebuild):
			var node=Node3D.new()
			node.name="Parking_"+source.get_base_dir().get_file()
			parent.add_child(node)
			if not park(node,info,parent.get_parent().sky,4100+100*props.keys().find(source),mai_ready):
				parent.remove_child(node)
				node.free()
				if mai_ready:_reject_mai_parking(parent,"Maiqiu parking mount rejected: invalid source")
				continue
			if source=="wheat/dukou/village.bin":FerryYard.new().mount(node)
			live[source]=node
			if source==MAI_PARKING_SOURCE:mai_parking_live_mode=mai_ready

func driveway(key,geo):
	var packet=windows["wheat/nanmai/homes.bin"]
	var id=str(int(key))
	var cut=packet[0].get("cut"+id)
	if cut:
		# Shrub runs may already have been thinned by the world pass.
		var v=geo[0].to_vector3_array()
		var spans=[]
		var start=-1
		for i in range(0,v.size(),3):
			var mid=(v[i]+v[i+1]+v[i+2])/3.
			if absf(mid.x-cut[0])<1.79 and mid.z>cut[1]-.61 and mid.z<cut[1]+1.09:
				if start<0:start=i/3
			elif start>=0:
				spans.append([start,i/3])
				start=-1
		if start>=0:spans.append([start,v.size()/3])
		for j in 3:
			var stride=48 if j==2 else 36
			var keep=PackedByteArray()
			var cursor=0
			for span in spans:
				keep.append_array(geo[j].slice(cursor,span[0]*stride))
				cursor=span[1]*stride
			keep.append_array(geo[j].slice(cursor))
			geo[j]=keep
	var lower=packet[0].get("lower"+id)
	if lower and geo[0].size()==int(lower[0])*36:
		for i in lower[1].size():geo[0].encode_float(int(lower[1][i])*12+4,lower[2][i])
	var gate=packet[0].get("gate"+id)
	if gate:
		for i in 3:
			var p=int(gate[i][0])
			geo[i].append_array(packet[1].slice(p,p+int(gate[i][1])).decompress(int(gate[i][2]),FileAccess.COMPRESSION_DEFLATE))

func apply_windows(source,key,geometry,edges)->bool:
	if windows.has(source):
		var packet=windows[source]
		var changes=packet[0].get(str(int(key)))
		if changes!=null:
			if changes.is_empty():return true
			edges.clear()
			for i in 3:
				var span=changes[i]
				var p=int(span[0])
				geometry[i]=packet[1].slice(p,p+int(span[1])).decompress(int(span[2]),FileAccess.COMPRESSION_DEFLATE)
	return false

static func lift_at(p:Vector3,planes:Array)->float:
	for r in planes:
		var x:float=p.x-r[0]
		var z:float=p.z-r[1]
		if absf(x)>32. or absf(z)>32.:continue
		var co:=cos(float(r[2]))
		var si:=sin(float(r[2]))
		var d:=maxf(absf(x*co+z*si)-r[3],absf(z*co-x*si)-r[4])
		return -.53*(x*r[5]+z*r[6])*(1.-smoothstep(0.,6.,d))
	return 0.

func regrade(geo:Array,source:String):
	if geo.is_empty():return
	var xyz:PackedVector3Array=geo[0].to_vector3_array()
	var planes:Array=props["wheat/village.bin" if source=="terrain/places/junctions.bin" else source].parking
	for i in xyz.size():
		var p:=xyz[i]
		# The terrace cap on the former 11066 boundary used to cross
		# the gate. Meet the 71.04 m court inside the two stone piers.
		if absf(p.x-7478.15)<.51 and absf(p.z-8525.10)<1.78 and p.y<71.28:
			xyz[i].y=minf(p.y,71.025+.032*(p.x-7478.15))
		if source=="wheat/qiaotou/village.bin":
			if (absf(p.x-8001.)<11. and absf(p.z-4849.)<11.) or (absf(p.x-7878.)<14. and absf(p.z-4908.)<14.):xyz[i].y+=lift_at(p,planes)
			continue
		if source=="wheat/luoyu/village.bin":
			if (absf(p.x-6214.)<13. and absf(p.z-7252.)<12.) or (absf(p.x-6486.)<20. and absf(p.z-7241.)<23.):xyz[i].y+=lift_at(p,planes)
			continue
		# The old raised landing remains baked into the shared paving page.
		if absf(p.x-7283.)<7. and absf(p.z-8525.)<7.:
			var local:=Vector2(p.x-7287.26,p.z-8528.13)
			var along:=local.dot(Vector2(-.6247,.7808))
			var depth:=-local.dot(Vector2(.7808,.6247))
			if absf(along)<4.55 and depth>5.18 and depth<5.86 and p.y>63.49 and p.y<64.10:
				xyz[i].y=63.381+.106*(depth-5.26)
		if (absf(p.x-7278.69)<32. and absf(p.z-8477.49)<32.) or (absf(p.x-7542.77)<24. and absf(p.z-8596.31)<24.):
			xyz[i].y+=lift_at(p,planes)
	geo[0]=xyz.to_byte_array()

func clear_rooms(geo,clip):
	if geo.is_empty():return
	var verts=geo[0].to_vector3_array()
	var spans=[]
	var rooms=clip[1].duplicate(true)
	for room in rooms:
		var poly=PackedVector2Array()
		for xy in room[4]:poly.append(Vector2(xy[0],xy[1]))
		room[4]=poly
	var inside=false
	for i in range(0,verts.size(),3):
		var pt:Vector3=verts[i]
		var hit=false
		for room in rooms:
			if pt.x<room[0]-2 or pt.z<room[1]-2 or pt.x>room[2]+2 or pt.z>room[3]+2:continue
			for j in 3:
				var p:Vector3=verts[i+j]
				if Geometry2D.is_point_in_polygon(Vector2(p.x,p.z),room[4]):
					hit=true
					break
			if hit:break
		if hit!=inside:
			spans.append(i/3)
			inside=hit
	if inside:spans.append(verts.size()/3)
	for j in 3:
		var stride=48 if j==2 else 36
		var out=PackedByteArray()
		var cursor=0
		for i in range(0,spans.size(),2):
			out.append_array(geo[j].slice(cursor,int(spans[i])*stride))
			cursor=int(spans[i+1])*stride
		out.append_array(geo[j].slice(cursor))
		geo[j]=out

func take(source,key,geometry,edges,groups)->bool:
	if (source=="wheat/qiaotou/village.bin" and key in [2421085,2794660,2799965,3443219,3502217,3562761,3879743,7589193,38778243,41400869]) or (source=="wheat/luoyu/village.bin" and key in [3128365,3664013,4539853,5318935,5398855,10429184,24089332,29560273]) or (source=="wheat/village.bin" and key in [4161278,5577270,7228955,11943514,21237359,25043663]) or (source=="terrain/places/junctions.bin" and key==6514775):
		regrade(geometry,source)
		regrade(edges,source)
	if source=="wheat/dukou/homes.bin":preload("res://terrain/places/dukou_halls.gd").shell(key,geometry,edges)
	# Rebuilt window panels already use the new origin. Shift only
	# the unchanged material batches from the source archive.
	if shifts.has(source) and not windows[source][0].has(str(key)):
		var offset=shifts[source].get(str(key))
		if offset:
			var shift:=Vector3(offset[0],0,offset[1])
			for part in [geometry,edges]:
				if part.is_empty():continue
				var xyz=part[0].to_vector3_array()
				for i in xyz.size():xyz[i]+=shift
				part[0]=xyz.to_byte_array()
	if apply_windows(source,key,geometry,edges):return true
	if source=="wheat/homes.bin" and key in [620159,632878]:
		# 13607 only. Post-window packet indices in descending order.
		# Two wall skins, fixed sash and old vine. Preserve bench and door frame.
		var walls:=int(key)==620159
		if geometry[0].size()!=(668 if walls else 1190)*36:
			push_error("Check 13607 wall and vine archive")
		else:
			var spans: Array=[[463,557],[429,433],[189,193]] if walls else [[858,1002],[79,774]]
			for span in spans:
				for channel in 3:
					var stride:=48 if channel==2 else 36
					geometry[channel]=geometry[channel].slice(0,span[0]*stride)+geometry[channel].slice(span[1]*stride)
	# The window archive also replaces the entire Stone packet, including flues.
	if source=="wheat/homes.bin" and key in [1948896,2210316,1404481,618129,750086]:
		preload("res://terrain/places/mai_verges.gd").kitchen_stack(key,geometry)
	# The potting shed has no separate interior or pivot. Its five surfaces
	# share a 70.90 m sill. Seat it at 67.19 m on the new 67.11 m garden.
	if source=="wheat/homes.bin" and shells[source].owners.get(key)=="17193":
		for part in [geometry,edges]:
			if part.is_empty():continue
			var xyz=part[0].to_vector3_array()
			for i in xyz.size():xyz[i].y-=3.71
			part[0]=xyz.to_byte_array()
	if source=="wheat/dukou/homes.bin" and key in [391562,410581,414951]:
		# Window replacement packets already include the earlier move.
		var points=geometry[0].to_vector3_array()
		for i in points.size():points[i]+=FerryYard.SHIFT-FerryYard.ORIGINAL
		geometry[0]=points.to_byte_array()
	if source=="wheat/dukou/village.bin" and key==2897319:FerryYard.trim(key,geometry)
	if source=="wheat/homes.bin" and key==2212808:
		# The two street windows of 11063 keep their bevels and original shading.
		var colours=geometry[2].to_color_array()
		var paints={0x4e3327:"b0a78f",0x55382b:"bfb79e",0x56382b:"cbc1a9",0x6b4636:"ece4d2"}
		for i in colours.size():
			var tone=(colours[i].to_rgba32()>>8)&0xffffff
			if paints.has(tone):colours[i]=Color(paints[tone])
		geometry[2]=colours.to_byte_array()
	if shells.has(source):
		return shells[source].take(key,geometry,edges,groups)
	if redirects.has(source):source=redirects[source].get(key,source)
	if not props.has(source):return false
	var info=props[source]
	if info.has("room_clip") and key==int(info.room_clip[0]):
		clear_rooms(geometry,info.room_clip)
	if source=="wheat/luoyu/village.bin" and key==int(info.key):
		# Follow the barrel in the revised yard plan for 12247.
		var vertices=geometry[0].to_vector3_array()
		for i in vertices.size():
			var p:Vector3=vertices[i]
			if absf(p.x-6318.5)<.34 and absf(p.z-7067.2)<.34:
				vertices[i]+=Vector3(-1.8,0,-.52)
		geometry[0]=vertices.to_byte_array()
	if source=="wheat/nanmai/village.bin" and key!=int(info.rails[0]):driveway(key,geometry)
	if info.has("rails") and int(info.rails[0])==key:
		if geometry[0].size()!=int(info.rails[1])*36:
			push_error("Rebuild rail cuts for "+source)
			return false
		if info.has("finish"):
			var colors=geometry[2].to_color_array()
			for change in info.finish:
				var tint=Color(change[2])
				for i in range(int(change[0])*3,int(change[1])*3):colors[i]=tint
			geometry[2]=colors.to_byte_array()
		if source=="wheat/nanmai/village.bin":
			driveway(key,geometry)
			return false
		var cuts=info.rails[2]
		if source=="wheat/dukou/village.bin":
			# Retire old gate posts and stop blocks before the later rail cuts.
			FerryYard.level_skirt(geometry)
			cuts=[[5335,296]]+cuts
		for j in 3:
			var stride=48 if j==2 else 36
			var kept=PackedByteArray()
			var pos=0
			for span in cuts:
				# Open the three front bays of the tea garden. Retain the two returns.
				if source=="wheat/dongcha/village.bin" and int(span[0]) in [517752,518328,518904]:
					kept.append_array(geometry[j].slice(pos,(int(span[0])-72)*stride))
					pos=(int(span[0])+int(span[1]))*stride
					continue
				if source=="wheat/dongcha/village.bin" and (int(span[0]) in [460512,461052] or (span[0]>=510804 and span[0]<=515232)):continue
				kept.append_array(geometry[j].slice(pos,int(span[0])*stride))
				pos=(int(span[0])+int(span[1]))*stride
			kept.append_array(geometry[j].slice(pos))
			geometry[j]=kept
		return false
	if int(info.key)!=key:return false
	var count=int(info.count)
	if "--lamp-baseline" in OS.get_cmdline_user_args():return false
	if geometry[0].size()!=count*36:
		push_error("Rebuild parking for "+source)
		return false
	for j in 3:
		var stride=48 if j==2 else 36
		var kept=PackedByteArray()
		var pos=0
		for row in info.cars:
			kept.append_array(geometry[j].slice(pos,int(row[7])*stride))
			pos=(int(row[7])+int(row[8]))*stride
		kept.append_array(geometry[j].slice(pos))
		geometry[j]=kept
	return false

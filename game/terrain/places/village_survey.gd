extends RefCounted
## One overlay per village. Use the same triangle IDs for display and collision.
const NAMES=["dongcha","huwei","dukou","nanmai","wheat"]
const DIR="res://terrain/places/"
const WINDOWS = ["wheat","nanmai","dongcha","huwei","dukou","snowgate"]
const MAI_MOVES={"11042":Vector3(-2.38,0,-5.23),"11066":Vector3(1.79,0,-.59),"11082":Vector3(4.10,0,3.28)}
const MAI_LANDINGS={"11059":1.36,"11063":.34}
var windows={}
var shells={}
var props={}
var redirects={}
var live={}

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

func load_windows(slug,path):
	var f:=FileAccess.open(DIR+slug+"_windows.bin",FileAccess.READ)
	var panel:Dictionary=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	windows[path]=[panel,f.get_buffer(f.get_length()-f.get_position())]

func reserve(materials,maps):
	load_windows("snowgate","town/snowgate/houses00.bin")
	for slug in NAMES:
		var info=survey(slug)
		var owners={}
		for id in info.ids:owners[id]=true
		var shell=preload("res://terrain/hand/snowgate.gd").new()
		var dir="wheat/" if slug=="wheat" else "wheat/"+slug+"/"
		shell.reserve(materials,maps,"res://"+dir+"homes",owners)
		shells[dir+"homes.bin"]=shell
		if slug in WINDOWS:load_windows(slug,dir+"homes.bin")
		props[dir+"village.bin"]=info
		if info.has("overlay"):redirects.get_or_add(info.overlay,{})[int(info.key)]=dir+"village.bin"

func focus(parent,eye:Vector3,fleet):
	if "--lamp-baseline" in OS.get_cmdline_user_args():return
	for source in props:
		var info=props[source]
		var b=info.bounds
		var pt=Vector2(eye.x,eye.z)
		var dist=pt.distance_to(pt.clamp(Vector2(b[0],b[1]),Vector2(b[2],b[3])))
		if live.has(source):
			if dist>420.:
				live[source].queue_free()
				live.erase(source)
		elif dist<370.:
			var node=Node3D.new()
			node.name="Parking_"+source.get_base_dir().get_file()
			parent.add_child(node)
			fleet.add_cars(node,info.cars,true)
			live[source]=node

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

func regrade(geo:Array):
	if geo.is_empty():return
	var xyz:PackedVector3Array=geo[0].to_vector3_array()
	var planes:Array=props["wheat/village.bin"].parking
	for i in xyz.size():
		var p:=xyz[i]
		# The terrace cap on the former 11066 boundary used to cross
		# the gate. Meet the 71.04 m court inside the two stone piers.
		if absf(p.x-7478.15)<.51 and absf(p.z-8525.10)<1.78 and p.y<71.28:
			xyz[i].y=minf(p.y,71.025+.032*(p.x-7478.15))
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

func take(source,key,geometry,edges,groups)->bool:
	if (source=="wheat/village.bin" and key in [4161278,5577270,7228955,11943514,21237359,25043663]) or (source=="terrain/places/junctions.bin" and key==6514775):
		regrade(geometry)
		regrade(edges)
	if source=="wheat/dukou/homes.bin":preload("res://terrain/places/dukou_halls.gd").shell(key,geometry,edges)
	if apply_windows(source,key,geometry,edges):return true
	if shells.has(source):
		return shells[source].take(key,geometry,edges,groups)
	if redirects.has(source):source=redirects[source].get(key,source)
	if not props.has(source):return false
	var info=props[source]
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
		for j in 3:
			var stride=48 if j==2 else 36
			var kept=PackedByteArray()
			var pos=0
			for span in info.rails[2]:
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

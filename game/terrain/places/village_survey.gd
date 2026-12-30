extends RefCounted
## One overlay per village. Use the same triangle IDs for display and collision.
const NAMES=["dongcha","huwei","dukou"]
const DIR="res://terrain/places/"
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
		var path="wheat/"+slug+"/village.bin"
		var info=survey(slug)
		var spans=info.spans
		for offset in spans:
			var rec=spans[offset]
			var page=info.get("overlay",path) if int(offset)==int(info.key) else path
			data.get_or_add(page,{}).get_or_add(offset,[rec[0],[]])[1].append_array(rec[1])

func reserve(materials,maps):
	for slug in NAMES:
		var info=survey(slug)
		var owners={}
		for id in info.ids:owners[id]=true
		var shell=preload("res://terrain/hand/snowgate.gd").new()
		var dir="wheat/"+slug+"/"
		shell.reserve(materials,maps,"res://"+dir+"homes",owners)
		shells[dir+"homes.bin"]=shell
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

func take(source,key,geometry,edges,groups)->bool:
	if source=="wheat/dukou/homes.bin":preload("res://terrain/places/dukou_halls.gd").shell(key,geometry,edges)
	if shells.has(source):
		return shells[source].take(key,geometry,edges,groups)
	if redirects.has(source):source=redirects[source].get(key,source)
	if not props.has(source):return false
	var info=props[source]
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

extends "res://terrain/stream_quality.gd"
## 停在车站里的旅行火车。每一节看离人多远换细的或简单的模型，在后台读，读好才换
## Parked travel trains. Each coach swaps its level by distance; files load in the background.
const DIR := "res://terrain/trains/"
const Train = preload("res://terrain/trains/train.gd")
const LIMIT := 800.
var rows := []
var parked := {}
var waiting := {}
var hour := -99.
var pause := 0.

func _ready():
	for r in JSON.parse_string(FileAccess.get_file_as_string(DIR+"parked.json")):
		var line := PackedVector3Array()
		for p in r.line:line.append(Vector3(p[0],p[1],p[2]))
		rows.append({"kind":int(r.kind),"front":float(r.front),"line":line,"side":int(r.get("platform",0)),"at":Vector3(r.at[0],r.at[1],r.at[2])})

func _stream(eye: Vector3):
	for i in rows.size():
		var r: Dictionary = rows[i]
		var far := eye.distance_to(r.at)
		if not parked.has(i):
			if far>LIMIT*scenery_scale:continue
			var t = Train.make(r.kind,"")
			t.name = "Train%d" % i
			add_child(t)
			t.on_track(r.line,r.front)
			t.platform = r.side
			parked[i] = {"node":t,"has":{}}
			hour = -99.
		elif far>LIMIT*scenery_scale+40.:
			parked[i].node.queue_free()
			parked.erase(i)
			for key in waiting.keys():if key[0]==i:waiting.erase(key)
			continue
		var slot: Dictionary = parked[i]
		for k in slot.node.coaches.size():
			var c: Node3D = slot.node.coaches[k]
			var p := c.global_transform.affine_inverse()*eye
			slot.node.solid(k,absf(p.x)<(26. if c.has_node("挡住") else 22.) and absf(p.z)<16. and absf(p.y)<12.)
			var near := Vector3(maxf(0.,absf(p.x)-9.8),p.y,p.z).length()/maxf(.35,scenery_scale)
			for what in ["w","n"]:
				var cut: Array = [60.] if what=="w" else [22.,60.]
				var key := [i,k,what]
				var old: int = slot.has.get(key,-1)
				var level := 0
				for q in cut.size():if near>cut[q]*(1.12 if old<=q and old>=0 else 1.):level = q+1
				if level==old and not waiting.has(key):continue
				if waiting.has(key) and waiting[key]==level:continue
				if level==old:waiting.erase(key);continue
				waiting[key] = level
				ResourceLoader.load_threaded_request(slot.node.file(what,k,level))

func _process(delta: float):
	var cam := get_viewport().get_camera_3d()
	if cam:
		for i in parked:
			if cam.global_position.distance_to(rows[i].at)<120.:parked[i].node.doors_near(cam.global_position,minf(delta,.1))
	# 一帧最多换一件，免得顿一下
	for key in waiting:
		var t = parked[key[0]].node
		var path: String = t.file(key[2],key[1],waiting[key])
		var state := ResourceLoader.load_threaded_get_status(path)
		if state==ResourceLoader.THREAD_LOAD_IN_PROGRESS:continue
		var scene: PackedScene = ResourceLoader.load_threaded_get(path) if state==ResourceLoader.THREAD_LOAD_LOADED else load(path)
		t.show_part(key[1],key[2],waiting[key],scene)
		parked[key[0]].has[key] = waiting[key]
		waiting.erase(key)
		break
	pause -= delta
	if pause>0. or parked.is_empty():return
	pause = .5
	var sky = get_parent().get("sky")
	var h: float = sky.hour if sky else 14.
	if absf(h-hour)>.04:
		hour = h
		for i in parked:parked[i].node.hour(h)

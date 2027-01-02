extends "res://town/elder_near/near.gd"
## Keep the supplied geometry, textures, leaf matrices and materials intact.
## The older trunk, new pieces and old boardwalks change visibility together.
const BUDGET := 2
var remaining := 0
var last_installed := 0
var thresholds := Vector2(NEAR,MID)
var targets := []
var waiting := {}
var branch_shader: Shader
var settings
var last_eye := Vector3.INF
var last_scale := -1.
var loaded := false
var cells := preload("res://terrain/elder/leaf_cells.gd").new()
# Dummy mesh storage cannot allocate RIDs concurrently. Headless servers
# install the same budget on the main thread instead of prefetching meshes.
var prefetch := DisplayServer.get_name()!="headless"

func attach(wood:ShaderMaterial,sky,quality):
	set_process(false) # driven once by the elder, not by near.gd and the elder
	visible=false
	settings=quality
	# Keep the design package unchanged. Adapt the same shader to the
	# world's camera-relative projection, with optional shared wind.
	var source:Shader=load(folder+"elder_near.gdshader")
	var code:=source.code
	var wind_path:="res://terrain/elder/wind.gd"
	branch_shader=Shader.new()
	code=code.replace("void vertex(){", '#include "res://town/relative.gdshaderinc"\nvoid vertex(){').replace(
		"norm=MODEL_NORMAL_MATRIX*NORMAL;", "norm=MODEL_NORMAL_MATRIX*NORMAL;\n POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);")
	if ResourceLoader.exists(wind_path):code=load(wind_path).adapt(code)
	branch_shader.code=code
	grain=wood.get_shader_parameter("grain")
	if sky:receivers=sky.receivers
	# Register the eight kinds before the first climate update. Late loads
	# must not leave a night-time branch black until the camera moves.
	for key in ["ElderGlow","ElderBough","ElderNearLeaf","ElderVine","ElderSpray","ElderFoliage","ElderPlank","ElderLeaves"]:
		var mat:ShaderMaterial=surface(key)
		for uniform_name in ["sun_dir","daylight","rain","dusk"]:
			var value=wood.get_shader_parameter(uniform_name)
			if value!=null:mat.set_shader_parameter(uniform_name,value)
		if not sky:
			mat.set_shader_parameter("sun_dir",Vector3(.5,.82,.28).normalized())
			mat.set_shader_parameter("daylight",1.)

func picture(n):
	# Originals are also used on developer machines without an import cache.
	var path:String=folder+n+".png"
	var image:Image
	if ResourceLoader.exists(path):
		var tex:Texture2D=load(path)
		image=tex.get_image()
		if image.is_compressed():image.decompress()
	else:
		image=Image.load_from_file(path)
	image=settings.fit_texture(image)
	if not image.has_mipmaps():image.generate_mipmaps()
	return ImageTexture.create_from_image(image)

func surface(key):
	if mats.has(key):return mats[key]
	if key=="ElderLeaves":
		var canopy:=ShaderMaterial.new()
		canopy.shader=load("res://terrain/elder/crown.gdshader")
		canopy.set_shader_parameter("grain",grain)
		canopy.set_shader_parameter("spray_map",surface("ElderFoliage").get_shader_parameter("spray_map"))
		receivers.append(canopy)
		mats[key]=canopy
		return canopy
	var mat:ShaderMaterial=super.surface(key)
	mat.shader=branch_shader
	return mat

func choose(eye:Vector3,scale:float):
	if not loaded:
		if cells.entries.is_empty():cells.open()
		build()
		var stream:=FileAccess.open("res://terrain/elder/bough_bounds.bin",FileAccess.READ)
		for p in pieces:
			p.extent=preload("res://terrain/elder/bough_bounds.gd").new()
			p.extent.read(stream,p,cells)
		assert(stream.get_position()==stream.get_length())
		loaded=true
	if scale==last_scale and last_eye.distance_squared_to(eye)<.25:return
	last_eye=eye
	last_scale=scale
	thresholds=Vector2(maxf(25.,NEAR*scale),maxf(110.,MID*scale))
	targets.clear()
	for p in pieces:
		var d:float=distance(p.box,eye)
		var level:=0 if d<thresholds.x else (1 if d<thresholds.y else 2)
		if p.now>=0 and level<p.now and d>thresholds[level]-HOLD:
			level=p.now
		if level==0:
			var keep:float=thresholds.x+1.5+(HOLD if p.now==0 else 0.)
			if not p.extent.near(eye-p.node.position,keep):level=1
		if p.has("batches") and p.now==0 and level==0:cells.update(p,eye,thresholds.x)
		if p.now==level:continue
		targets.append([d,p,level,p.b["网格"][level]])
	targets.sort_custom(func(a,b):return a[0]>b[0])
	remaining=targets.size()

# Preserve the original far switch and near hysteresis. An
# active close branch can have clusters hundreds of metres from the eye.
# Transition those individually to the supplied four-face medium cards.
func make(p,l):
	if l==2 or not p.b.has("簇") or p.b["簇"].is_empty():
		p.erase("batches")
		return super.make(p,l)
	var skin:Dictionary=p.b.duplicate()
	skin.erase("簇")
	var group:Node3D=super.make({b=skin,node=p.node},l)
	cells.attach(p,group,kit,folder)
	cells.update(p,last_eye,thresholds.x if l==0 else 0.)
	return group

func _request():
	# Keep up to two decompressed resources alive for the source make()
	# call. ResourceLoader's cache shares the exact resource with load().
	if not prefetch:return
	var i:=targets.size()
	while waiting.size()<BUDGET and i>0:
		i-=1
		var stem:String=targets[i][3]
		if stem.is_empty() or waiting.has(stem):continue
		var path:String=folder+"meshes/"+stem+".res"
		if ResourceLoader.load_threaded_request(path,"ArrayMesh")==OK:
			waiting[stem]=path

func pump():
	last_installed=0
	if targets.is_empty() and waiting.is_empty():return
	_request()
	var available:={}
	for stem in waiting.keys():
		var path:String=waiting[stem]
		if ResourceLoader.load_threaded_get_status(path)==ResourceLoader.THREAD_LOAD_IN_PROGRESS:continue
		available[stem]=ResourceLoader.load_threaded_get(path)
		waiting.erase(stem)
	var i:=targets.size()
	while last_installed<BUDGET and i>0:
		i-=1
		var job:Array=targets[i]
		var stem:String=job[3]
		if prefetch and not stem.is_empty() and not available.has(stem):continue
		var p:Dictionary=job[1]
		var level:int=job[2]
		var replacement:Node3D=make(p,level)
		if p.now>=0:
			var old:Node3D=p.made[p.now]
			old.hide()
			old.queue_free()
			p.made.clear()
		p.made[level]=replacement
		p.now=level
		targets.remove_at(i)
		last_installed+=1
	remaining=targets.size()
	_request()

func unload():
	if not loaded:return
	loaded=false
	for path in waiting.values():ResourceLoader.load_threaded_get(path)
	waiting.clear()
	for p in pieces:p.node.queue_free()
	pieces.clear()
	kit.clear()
	targets.clear()
	last_eye=Vector3.INF
	last_scale=-1.
	remaining=0
	visible=false

func _exit_tree():
	unload()
	for mat in mats.values():receivers.erase(mat)

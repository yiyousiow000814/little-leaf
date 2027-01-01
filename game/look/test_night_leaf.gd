extends SceneTree
## Run with godot --headless --path game --script res://look/test_night_leaf.gd.
## Exercises the material cache and day/night driver. No GPU pixels are sampled.
const Grove := preload("res://look/grove.gd")
const WorldLight := preload("res://terrain/worldlight.gd")

var failures := 0

func _initialize():
	_run.call_deferred()

func _check(ok:bool, message:String):
	if ok:return
	if failures < 5:push_error(message)
	failures += 1

func _centres() -> Dictionary:
	var file := FileAccess.open("res://terrain/places/index.bin",FileAccess.READ)
	var raw_size := file.get_32()
	var compressed := file.get_buffer(file.get_32())
	var raw := compressed.decompress(raw_size,FileAccess.COMPRESSION_DEFLATE)
	var districts:Dictionary = JSON.parse_string(raw.get_string_from_utf8())[1]
	var regions := {}
	for key in districts:
		var origin:Array = districts[key][0]
		var size:Array = districts[key][1]
		regions[key] = Rect2(origin[0],origin[1],size[0],size[1])
	return regions

func _run():
	var sky = preload("res://kit/climate.gd").new()
	var camera := Camera3D.new()
	root.add_child(camera)
	root.add_child(sky)
	sky.setup(camera)
	var palette := WorldLight.Palette.new()
	palette.setup(sky,"")
	var regions := _centres()
	_check(not regions.is_empty(),"world region index")
	for key in palette.PLACES:
		if not regions.has(key):continue
		palette.zones[key] = regions[key]
		palette.neighbours[key] = []
		for other in regions:
			if not palette.PLACES.has(other) and regions[key].grow(WorldLight.Palette.OUTER+85.).intersects(regions[other]):
				palette.neighbours[key].append(regions[other])
	_check(palette.foliage == [Grove.material(), Grove.blossom()],"both common tree materials registered")
	_check(Grove.blossom().get_shader_parameter("lift")==1.16,"petal lift retained")
	for mat in palette.foliage:
		_check(mat.shader.resource_path=="res://look/leaf.gdshader","leaf material path")
		_check(mat.shader.code.contains("ALBEDO=mix(ALBEDO,dot(ALBEDO,vec3(.25,.6,.15))*vec3(.50,.66,.80),.50*evening)*(1.-.42*evening);"),"night patch expression")
	var samples := 0
	var weighted := 0
	var dark := 0
	var light := 0
	for key in regions:
		var centre:Vector2 = regions[key].get_center()
		palette.follow(Vector3(centre.x,0.,centre.y),sky.sky_mat)
		for hour in [12.,17.75,18.,18.25,19.,0.,5.5,6.,6.25,8.]:
			for wet in [0.,1.]:
				sky.hour = hour
				sky.rain = wet
				sky.target_rain = wet
				sky.advance(0.)
				palette.apply(sky,2.)
				var expected := smoothstep(.45,1.,clampf(1.-sky.day+.16*wet,0.,1.))
				if hour==12.:_check(expected==0.,"daylight")
				if hour==0.:_check(expected==1.,"midnight")
				for mat in palette.foliage:
					var result = mat.get_shader_parameter("evening")
					_check(result is float and is_equal_approx(result,expected),str([key,hour,wet,result,expected]))
					_check(mat.get_shader_parameter("amb")==palette.row[8],"preserve regional ambient hue")
					_check(mat.get_shader_parameter("amb_e")==palette.row[9],"preserve ambient strength")
					samples += 1
					if expected==0.:light+=1
					elif expected==1.:dark+=1
					else:weighted+=1
	_check(weighted>0 and dark>0 and light>0,"day, twilight, night")
	print("Tree lighting regions=",regions.size()," palettes=",palette.zones.size()," checks=",samples,
		" day=",light," partial=",weighted," night=",dark," failures=",failures)
	Grove.release()
	sky.free()
	camera.free()
	quit(int(failures>0))

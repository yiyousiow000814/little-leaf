extends "res://town/district.gd"
## Xingchuan. Keep the decorations anchored to their surveyed frontage.

var signs:Array[StandardMaterial3D]=[]


# Keep the common day, weather, dusk and moon paths. At night the skyline
# stays teal under the dark blue zenith, even above the tower roofs.
class StarLight extends "res://look/style.gd":
	func at(hour:float) -> Array:
		var colors=super.at(hour)
		var t=fposmod(hour,24.)
		var night=smoothstep(18.8,20.,t)+1.-smoothstep(4.75,6.25,t)
		colors[0]=colors[0].lerp(Color("112448"),night)
		colors[1]=colors[1].lerp(Color("164263"),night)
		colors[2]=colors[2].lerp(Color("387f80"),night)
		colors[3]=colors[3].lerp(Color("436782"),night)
		colors[4]=colors[4].lerp(Color("233955"),night)
		colors[10]=colors[10].lerp(Color("397c92"),night)
		# Preserve the district's lower illumination on white walls and avoid
		# drowning lit shop signs in blue ambient light after sunset.
		colors[7]*=lerpf(.56,.38,night)
		colors[8]=colors[8].lerp(Color("8294c8"),night)
		colors[9]*=lerpf(.58,.39,night)
		colors[12]*=lerpf(.84,1.,night)
		return colors


func surface(key):
	if key=="StarDoorGlass":return super.surface("Pane5")
	if key in ["StarDoor","StarDetail"]:return super.surface("Walls")
	if key=="StarDetailWash":
		if not mats.has(key):
			var laundry=ShaderMaterial.new()
			laundry.shader=preload("res://town/star_wash.gdshader")
			mats[key]=laundry
		return mats[key]
	if key!="StarPane":return super.surface(key)
	if not mats.has(key):
		var glass=ShaderMaterial.new()
		glass.shader=preload("res://town/star_glass.gdshader")
		mats[key]=glass
	return mats[key]


func _process(dt):
	super._process(dt)
	if mats.has("StarDetailWash"):mats.StarDetailWash.set_shader_parameter("rain",sky.rain)
	if mats.has("StarPane"):
		mats.StarPane.set_shader_parameter("hour",sky.hour)
		mats.StarPane.set_shader_parameter("day",sky.day)


func _ready():
	super._ready()
	if subset:return
	if not OS.get_cmdline_user_args().has("--legacy-look"):
		daylight_style=StarLight.new()
		daylight_style.setup(sky,district)
	if FileAccess.file_exists(folder+"ornaments.json"):
		unpack_stream("ornaments",read_data("ornaments"))
	if FileAccess.file_exists(folder+"marks.json"):
		add_child(load("res://town/star_marks.gd").new())
	if ResourceLoader.exists("res://town/star_shows.gd"):
		add_child(load("res://town/star_shows.gd").new())

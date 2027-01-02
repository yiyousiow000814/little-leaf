extends "res://town/district.gd"
var look := OS.get_cmdline_user_args().has("--look")
var street := OS.get_cmdline_user_args().has("--street")
var style = preload("res://look/style.gd").new()
var Grove = load("res://look/grove.gd")

func _ready():
	if OS.has_environment("TOWN"): district = OS.get_environment("TOWN")
	if look:
		grove_script = "res://look/grove.gd"
		town_grove = "res://look/grove_town.gd"
		style.place = district
	super._ready()

func land():
	if look: sky.sky_mat.shader = load("res://look/sky.gdshader")
	super.land()

func surface(key):
	var fresh := not mats.has(key)
	if look and key in ["Glass","Pane5"] and fresh: mats[key] = style.glass()
	var m = super.surface(key)
	if look and fresh: style.adapt(key,m)
	return m

func _process(dt):
	super._process(dt)
	if look: style.apply(self,[Grove.material(),Grove.blossom()])

# Takes pictures listed in $SHOTS. Original look unless --look is passed.
func photos():
	var list=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SHOTS")))
	var out=OS.get_environment("CAFE_OUT")
	if street: load("res://look/street.gd").new().build(self)
	print("READY ",Time.get_ticks_msec())
	for i in 4:await RenderingServer.frame_post_draw
	for s in list:
		get_window().size=Vector2i(s.w,s.h)
		cam.projection=Camera3D.PROJECTION_PERSPECTIVE
		cam.look_at_from_position(vec(s.eye),vec(s.at))
		cam.fov=s.fov
		sky.hour=s.hour
		sky.advance(0.)
		last=Vector3.INF
		nearby()
		_process(0.)
		for i in int(s.get("n",3)):await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(out.path_join(s.name+".jpg"),.95)
		print("STAT ",s.name," tris ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," calls ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	get_tree().quit()

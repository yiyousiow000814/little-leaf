extends SceneTree
# --script res://kit/test_breeze.gd. Use a display driver to compile the shaders.
const SWAY = [
	"kit/foliage", "look/leaf", "terrain/cover/tuft", "terrain/elder/leaf_gates",
	"terrain/forest97/sprigs", "terrain/groves", "terrain/meadows/foliage",
	"terrain/meadows/plots", "terrain/places/arbor/roots", "terrain/scrub",
	"terrain/understory", "town/green", "town/painted", "town/spring",
	"town/station/shaders/bark", "town/station/shaders/leaf", "wheat/crops"
]

func _initialize():
	_run.call_deferred()

func _run():
	var climate = preload("res://kit/climate.gd").new()
	# setup() would normally attach these. The test has no player camera.
	for child in [climate.sun,climate.moon,climate.drops]:climate.add_child(child)
	var failures := 0
	for path in SWAY:
		var shader = load("res://" + path + ".gdshader")
		if shader == null or not shader.code.contains("breeze_") and not shader.code.contains("station_crown"):
			push_error("Missing wind adapter: " + path)
			failures += 1
		elif DisplayServer.get_name() != "headless":
			shader.get_shader_uniform_list()
	var samples := [Vector2.ZERO,Vector2(.85,.53),Vector2(.85,.53)*2.]
	for air in samples:
		climate.wind = air
		climate.wind_manual = true
		climate.advance_wind(5.)
		climate.tick_wind(.1)
		if climate.wind_time != 5.: failures += 1
		climate.wind_manual = false
		climate.tick_wind(.1)
		if not is_equal_approx(climate.wind_time,5.1): failures += 1
	if DisplayServer.get_name() != "headless":
		failures += await _probe(climate)
	climate.free()
	print("Wind adapters ",SWAY.size(),", failures ",failures)
	quit(int(failures != 0))

# Draw a 20-second strip, one pixel per 1/30 s. The second row compares
# two sampling points exactly a second apart along the direction of travel.
func _probe(rig) -> int:
	var q := root.get_node("Quality")
	var original : int = q.level.weather
	var viewport := SubViewport.new()
	viewport.size = Vector2i(600,2)
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	viewport.world_2d = World2D.new()
	viewport.disable_3d = true
	root.add_child(viewport)
	var stripe := ColorRect.new()
	stripe.size = Vector2(viewport.size)
	var probe := ShaderMaterial.new()
	probe.shader = Shader.new()
	probe.shader.code = """
shader_type canvas_item;
#include "res://kit/breeze.gdshaderinc"
void fragment(){
	float offset = floor(UV.x * 600.) / -30.;
	vec3 here = vec3(0.);
	float tip = breeze_field(here, here, offset, 80., 0.).x;
	float after = breeze_field(vec3(7.5,0.,0.), here, offset, 80., 0.).x;
	float far_tip = breeze_field(vec3(0.,80.,0.), here, offset, 80., 0.).x;
	float fabric = breeze_cloth(here, here, offset + .3).x;
	float far_fabric = breeze_cloth(vec3(0.,30.,0.), here, offset + .3).x;
	float shoulder = breeze_field(vec3(0.,68.8,0.), here, offset, 80., 0.).x;
	COLOR = UV.y < .5 ? vec4(tip,fabric,max(far_tip,far_fabric),1.) : vec4(after,shoulder,0.,1.);
}
"""
	stripe.material=probe
	viewport.add_child(stripe)
	var failed := 0
	for mode in ["calm","fine","storm","low"]:
		q.choose("weather",0 if mode=="low" else 1,false)
		rig.wind = Vector2.ZERO if mode=="calm" else Vector2.RIGHT
		rig.storm_wind = Vector2.RIGHT*2. if mode=="storm" else Vector2.ZERO
		rig.advance_wind(0.)
		await process_frame
		RenderingServer.force_draw()
		var strip := viewport.get_texture().get_image()
		if strip == null or strip.is_empty():
			failed += 1
			continue
		var peak := Vector3.ZERO
		var error := 0.
		var quiet := 0
		for i in 600:
			var row := strip.get_pixel(i,0)
			var down := strip.get_pixel(i,1)
			peak = peak.max(Vector3(row.r,row.g,row.b))
			if row.r < .005: quiet += 1
			if i>=30:error=maxf(error,absf(down.r-strip.get_pixel(i-30,0).r))
			# The spatial fade is half way between full and stationary.
			error=maxf(error,absf(down.g-row.r*.5))
		print(mode, " tip/fabric/beyond ", peak, " quiet ", quiet, " timing/fade error ",error)
		if error>.006 or peak.z>.001 or quiet<20: failed += 1
		if mode=="calm" and not peak.is_zero_approx(): failed += 1
		if mode=="low" and peak.y>.001: failed += 1
		if mode=="fine" and (peak.x<.12 or peak.x>.21 or peak.y<.11): failed += 1
		if mode=="storm" and (peak.x<.60 or peak.x>1. or peak.y<.55): failed += 1
	q.choose("weather",original,false)
	viewport.free()
	return failed

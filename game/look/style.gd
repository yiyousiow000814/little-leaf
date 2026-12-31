extends RefCounted
## One table drives the whole picture. Colours are sRGB, hours are game hours.
const KEYS := {
	# top, mid, rim, cloud lit, cloud shade, sun glow, sunlight, energy, ambient, energy, fog, density, exposure, stars, bloom
	5.0:  ["10204f","2c4580","8a7fa8","9c93bd","4d5590","3a2a38","aac4ff",.35,"5b78d8",.62,"5d6ba6",.0011,1.0,.7,.55],
	7.0:  ["2c69c0","86b6e2","ffdcb4","fff0dc","a8b2dc","b06a3a","ffcf96",1.9,"8494ea",.66,"f0d3bd",.0011,.86,0.,.45],
	9.0:  ["1555bd","4f9fe8","bfe4f7","fffaf0","8fb0ea","57452c","ffe9c4",2.75,"8a9ff2",.74,"b2d9f6",.00085,.80,0.,.34],
	14.0: ["1250b8","4798e6","c0e6f8","fffdf6","92b4ec","4c4030","fff0d2",2.85,"8aa2f2",.74,"b0daf7",.0008,.80,0.,.34],
	16.4: ["2558b0","7faadf","ffe2b8","fff2dc","a7aedb","a0683a","ffd29a",2.6,"7f8cec",.64,"f2d9c4",.0010,.82,0.,.45],
	17.7: ["34489c","a887b8","ffb880","ffd2a4","8a74b4","ff7a3c","ff9d5c",2.3,"8884dc",.66,"e8a99a",.0013,.86,0.,.75],
	18.8: ["18276e","4d4f9f","d98a90","a97fa8","434a8c","5a2a30","8fb0ff",.42,"5f74e0",.66,"6d6aa8",.0014,1.0,.35,.85],
	20.0: ["0b1a4d","1f3a80","4d68a8","5a70ae","263a74","1c2038","9dbcff",.50,"4f6fe0",.58,"405a9c",.0013,1.05,1.,.85],
	24.0: ["081440","182f70","3a5494","5f76b6","253a75","161a30","9dbcff",.50,"4a69da",.54,"344d8c",.0013,1.05,1.,.85],
}
## Each place multiplies the same table, so its own air holds from dawn to night.
## top, mid, rim, cloud lit, cloud shade, sun glow, sunlight, ambient, fog colour,
## then sun energy, ambient energy, fog density, exposure, cloud amount,
## and how far the blue of the shade is calmed towards grey,
## and how far sky and haze lose their colour (sea fog).
const PLACES := {
	"star": [[1.03,1.12,1.0],[1.06,1.12,1.0],[1.0,1.04,1.0],[1.,.99,.97],[1.,1.08,1.],[1.05,.99,.87],[1.,.98,.96],[1.21,1.16,.97],[1.15,1.05,.99],.86,1.39,1.45,.98,.86,.57,0.],
	"cherry":  [[1.15,1.10,1.0],[1.12,1.05,1.0],[1.12,.97,.97],[1.,.965,.97],[1.16,.98,1.0],[1.1,.9,1.],[1.02,.97,.94],[1.14,.98,1.0],[1.18,.97,.98],.74,1.22,1.5,1.0,.95,.42,0.],
	"snow":    [[.70,.88,.98],[.80,.96,1.05],[.92,.99,1.05],[1.,1.,1.02],[.92,1.0,1.08],[1.,.95,.9],[1.04,.97,.86],[.80,.97,1.08],[.88,.98,1.06],.84,.90,1.25,.88,.8,.42,0.],
	"fogport": [[1.9,1.35,.80],[1.6,1.16,.86],[1.06,1.0,.93],[.96,.97,.95],[1.16,1.06,.88],[.8,.8,.8],[1.02,.97,.88],[1.04,1.10,.90],[1.12,1.02,.90],.72,1.10,5.0,1.0,.55,.45,.42],
	"oldcity": [[1.05,1.02,.95],[1.08,1.03,.95],[1.08,1.0,.88],[1.03,.99,.93],[1.08,.98,.96],[1.3,1.,.8],[1.06,.96,.80],[1.06,.94,.98],[1.12,1.0,.88],1.06,1.02,1.4,.97,1.0,.45,0.],
	"maple":   [[.85,.86,1.0],[.92,.96,1.02],[1.08,.98,.88],[1.02,.98,.92],[1.0,.95,1.02],[1.2,.95,.8],[1.05,.95,.78],[.92,.94,1.04],[1.1,.97,.88],1.0,.98,1.2,.98,.85,.28,0.],
}
var place := ""
var row: Array

func at(hour: float) -> Array:
	var ks := KEYS.keys()
	hour = fposmod(hour,24.)
	if hour < ks[0]:
		ks.push_front(0.)
	var i := 0
	while i < ks.size()-2 and ks[i+1] <= hour: i += 1
	var t := smoothstep(0.,1.,clampf((hour-ks[i])/(ks[i+1]-ks[i]),0.,1.))
	var out := []
	for k in KEYS[24.].size():
		var a = KEYS[24. if ks[i] == 0. else ks[i]][k]; var b = KEYS[ks[i+1]][k]
		out.append(Color(a).lerp(Color(b),t) if a is String else lerpf(a,b,t))
	if PLACES.has(place):
		var f: Array = PLACES[place]
		var cols := [0,1,2,3,4,5,6,8,10]
		for i2 in 9:
			var c: Color = out[cols[i2]]
			var m: Array = f[i2]
			out[cols[i2]] = Color(minf(1.,c.r*m[0]),minf(1.,c.g*m[1]),minf(1.,c.b*m[2]))
		# The atlas interpolates this local row into the shared weather rig.
		# Keep the teal glow below the navy zenith, fading before morning.
		if place=="star":
			var night:=smoothstep(18.8,20.,hour)+1.-smoothstep(4.75,6.25,hour)
			out[0]=out[0].lerp(Color("112448"),night)
			out[1]=out[1].lerp(Color("185664"),night)
			out[2]=out[2].lerp(Color("399c91"),night)
			out[3]=out[3].lerp(Color("4a818c"),night)
			out[4]=out[4].lerp(Color("233955"),night)
			out[10]=out[10].lerp(Color("397c92"),night)
		var amb: Color = out[8]
		var grey := amb.get_luminance()*1.12
		out[8] = amb.lerp(Color(grey,grey,grey),f[14])
		for j in [0,1,2,3,4,10]:
			var h: Color = out[j]
			var v := h.get_luminance()
			out[j] = h.lerp(Color(v*.97,v*1.04,v*1.07),f[15])
		out[7] *= f[9]; out[9] *= f[10]; out[11] *= f[11]; out[12] *= f[12]
	# Rebalance the same diffuse sky for all opaque materials. Ease back
	# to the authored moonlight before the lamps come on.
	var noon := smoothstep(6.1,8.,hour)*(1.-smoothstep(16.4,18.75,hour))
	var sky: Color = out[8]
	if not PLACES.has(place):
		var grey := sky.get_luminance()*1.12
		sky = sky.lerp(Color(grey,grey,grey),.45*noon)
	var pearl := sky.get_luminance()
	out[8] = sky.lerp(Color(pearl*1.04,pearl,pearl*1.07),.68*noon)
	out[6].b *= lerpf(1.,.85,noon)
	out[7] *= lerpf(1.,.34,noon)
	out[9] *= lerpf(1.,2.29,noon)
	return out

var panes: Array[ShaderMaterial] = []
var bounce_targets: Array[ShaderMaterial] = []
var foliage: Array = []
var painted_sun_energy:=0.
var last_hour := -1.
var last_rain := -1.
const SKY_KEYS := ["top_col","mid_col","rim_col","lit_col","shade_col","glow_col"]

func setup(sky, district: String):
	place = district
	var grove = preload("res://look/grove.gd")
	foliage = [grove.material(),grove.blossom()]
	sky.sky_mat.shader = preload("res://look/sky.gdshader")
	sky.configure_clouds()
	sky.sky_mat.set_shader_parameter("amount", PLACES[place][13] if PLACES.has(place) else 1.)
	var e: Environment = sky.env
	e.fog_sun_scatter = .12
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	preload("res://quality/access.gd").current().air(e,true,true)
	e.glow_strength = 1.05
	e.glow_hdr_threshold = .95
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	e.ssao_radius = 1.2
	e.adjustment_enabled = true
	e.adjustment_saturation = 1.10
	e.adjustment_contrast = 1.03

func glass() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://look/glass.gdshader")
	panes.append(m)
	last_hour = -1.
	return m

func apply(sky, altitude: float):
	var rain: float = sky.rain
	if sky.hour != last_hour or rain != last_rain:
		last_hour = sky.hour
		last_rain = rain
		row = at(last_hour)
		for i in 6: sky.sky_mat.set_shader_parameter(SKY_KEYS[i],row[i])
		sky.sky_mat.set_shader_parameter("stars",row[13])
		var evening := clampf(1.-sky.day+.16*rain,0.,1.)
		for m in panes: m.set_shader_parameter("evening",evening)
		for m in bounce_targets: m.set_shader_parameter("bounce",.16*row[7]/2.8*(1.-rain*.8))
		for m in foliage:
			m.set_shader_parameter("amb",row[8])
			m.set_shader_parameter("amb_e",row[9])
			m.set_shader_parameter("evening",smoothstep(.45,1.,evening))
	var daylight := smoothstep(.2,.8,sky.day)
	sky.sun.light_color = row[6]
	painted_sun_energy = row[7]*daylight*(1.-rain*.94)
	var clear_noon:=smoothstep(7.,10.,float(sky.hour))*(1.-smoothstep(15.,18.,float(sky.hour)))*(1.-smoothstep(.0,.5,rain))
	sky.sun.light_energy = painted_sun_energy*(1.+.85*clear_noon)
	sky.sun.visible = sky.sun.light_energy>.002
	sky.moon.light_color = Color("9dbbff")
	sky.moon.light_energy = minf(row[7],.5)*(1.-daylight)*(1.-rain*.72)
	sky.moon.visible = sky.moon.light_energy>.002
	var e: Environment = sky.env
	e.ambient_light_color = row[8].lerp(Color("a4b3d0"),rain*.7)
	e.ambient_light_energy = row[9]*(1.-.18*rain)
	e.fog_light_color = row[10].lerp(Color("a3b2c6"),rain*.65)
	e.fog_light_energy = 1.
	e.fog_density = (row[11]+.005*rain)*lerpf(1.,.22,smoothstep(25.,150.,altitude))
	e.tonemap_exposure = row[12]
	e.glow_intensity = row[14]
	e.ssao_intensity = 1.7

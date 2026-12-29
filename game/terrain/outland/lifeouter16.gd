extends "res://terrain/outland/lifeouter15.gd"
## Use the original furniture frame. Everyday items unload with the room.
const PATTERN := preload("res://terrain/outland/lifeouter16.gdshader")

static func details(id: String, model: String, item: MeshInstance3D):
	if id in ["9855","9893","9925"] and model in ["矮桌和坐垫_B","矮桌和坐垫_C"]:
		if item.material_overlay != null:
			return
		var mat := ShaderMaterial.new()
		mat.shader = PATTERN
		mat.set_shader_parameter("blue", model.ends_with("_B"))
		item.material_overlay = mat
	elif id=="13840" and model=="守夜灯架_C@城":
		var water := new()
		water.jug()
		water.mount(item,"NightWater",Vector3(-.064,.349,.04))
	elif id in ["9881","9907","9921"] and model in ["一口灶_A","一口灶_B"]:
		var stove := new()
		stove.pot(model.ends_with("_B"))
		stove.mount(item,"CopperPot",Vector3(-.12,.859,0.))

func turn(origin: Vector3, profile: Array):
	var last: Array=[]
	for row in profile:
		var ring: Array=[]
		for j in 48:
			var a:=TAU*j/48.
			ring.append(origin+Vector3(row[0]*cos(a),row[1],row[0]*sin(a)))
		if last:
			band(ring,last,row[2])
		last=ring

func jug():
	turn(Vector3.ZERO,[[.051,0,""],[.058,.011,"604036"],[.057,.019,"d29354"],[.078,.044,"3d7d87"],[.087,.086,"508f91"],[.086,.109,"ead4aa"],[.084,.116,"d09447"],[.082,.122,"efdfb7"],[.070,.146,"68aaa3"],[.047,.17,"4f919a"],[.041,.195,"367384"],[.045,.215,"e6d5b3"],[.048,.218,"d89947"],[.04,.219,"e5d6b5"],[.036,.201,"7a603e"],[.0001,.196,"213848"]])
	var curve: Array=[]
	for i in 19:
		var t:=PI*i/18.
		curve.append(Vector3(-.057-.072*sin(t)+.023*cos(t),.136+.057*cos(t),0))
	cylinder_path(curve,.011,"508f91")
	cylinder_path([Vector3(.048,.12,0),Vector3(.091,.141,0),Vector3(.117,.185,.006),Vector3(.136,.191,.01)],.017,"4e8c8c")
	dot_shape(Vector3(.136,.191,.01),Vector3(.005,.017,.017),"2c4e59")
	turn(Vector3(.206,0,.02),[[.033,0,""],[.036,.013,"a97141"],[.038,.019,"4a9391"],[.044,.074,"f8e1b9"],[.046,.08,"479896"],[.046,.087,"f7e8cc"],[.041,.088,"e0aa53"],[.038,.067,"bb9978"],[.0001,.067,"72b9c6"]])

func pot(copper: bool):
	# A large covered vessel wraps the old 26 cm pot without touching the side plate.
	var body := "8e5542" if copper else "526e79"
	turn(Vector3.ZERO,[[.147,0,""],[.166,.008,"382838"],[.18,.04,"583d36"],[.192,.118,body],[.195,.216,body],[.196,.223,"c78743"],[.195,.23,body],[.193,.31,body],[.204,.316,"aa683e"],[.204,.328,"e4af62"],[.191,.331,"653831"],[.189,.336,"422b30"],[.199,.34,"b47446"],[.193,.348,"c28a53"],[.164,.363,body],[.135,.378,body],[.075,.391,body],[.035,.395,"a5744e"],[.014,.398,"8d593a"],[.014,.411,"533338"],[.037,.421,"73452b"],[.038,.432,"a15f36"],[.026,.439,"b37948"],[.0001,.44,"c38045"]])
	for side in [-1.,1.]:
		var handle: Array=[]
		for i in 17:
			var t:=PI*i/16.
			handle.append(Vector3(side*(.171+.091*sin(t)),.275+.028*sin(t),.084*cos(t)))
		cylinder_path(handle,.013,"483338")
		cylinder_path(handle.slice(4,13),.016,"a57643")
		for z in [-.084,.084]:
			dot_shape(Vector3(side*.177,.274,z),Vector3(.015,.027,.026),"c58542")
			dot_shape(Vector3(side*.19,.266,z),Vector3(.006,.008,.008),"513229")

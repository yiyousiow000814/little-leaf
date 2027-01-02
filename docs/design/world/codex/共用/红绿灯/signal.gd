extends RefCounted
## make(name, state, day): name = place, place_行人 (walkers only) or 星川_横臂. state "车绿", "车黄", "人行"
## pose(node, state, day, before, x, t): x 0..1 = how far the change from the state before has come, t = seconds, left = sand that is left
static var DIR := OS.get_environment("SIG")   # 改成这个文件夹在你那边的路径
static var cache := {}
static func shader(n):
	if not cache.has(n): var s := Shader.new(); s.code = FileAccess.get_file_as_string(DIR+"/sh/"+n+".gdshader"); cache[n] = s
	var m := ShaderMaterial.new(); m.shader = cache[n]; return m
static func tex(p):
	if not cache.has(p): var i := Image.load_from_file(DIR+"/tex/"+p); i.generate_mipmaps(); cache[p] = ImageTexture.create_from_image(i)
	return cache[p]
const STUFF := {
	"绿铁":["2f6350","12322c",0,.52],"叶铁":["3f8063","1a4437",0,.50],"黄铜":["d9a95a","80562c",1,.68],"黑瓷":["1a2422","0c1312",5,.72],
	"拉丝":["8f98a8","333b4c",2,.72],"木":["8a5a3a","42281c",3,.28],"铜皮":["b8764a","5f3626",1,.55],"旧铜":["6a8f84","34524b",1,.36],"暗钢":["3c424c","1a1d24",2,.6],"黑玻璃":["0b0e13","07090c",5,.85],"面具木":["9a6238","55301c",3,.30],"刻线":["5a3420","3a2014",3,.2],"红布":["a8322c","5c1616",4,.1],"米漆":["ead9b4","b09a74",5,.3],"夜蓝":["1b2740","0e1526",5,.35],"浅木":["c4a473","8a6a44",3,.25],"深叶":["2c6a4e","123528",0,.50],"叶脉":["7fb08a","3e6d50",0,.4],"深水":["12344a","081a2c",4,.05],"瓦":["4a4c55","22242c",4,.30],"旧木":["8d6a4a","4a3222",3,.3],"旧黄铜":["b0884e","5e401f",1,.42],"耳内":["6b2f22","3a1712",3,.2],"鼻":["2a1712","160b08",5,.6],"黑木":["3a2f2b","1a1412",3,.35],"陶":["c98d62","8d5638",4,.12],"黑铁":["2e3138","15171c",0,.42],"白瓷":["eae6dc","b7b2ac",6,.55],"漆":["241416","100a0c",5,.78],"石":["b3aca2","7d766f",4,.10],
	"青铁":["1f5560","0c2a33",0,.55]}
const HUE := {"红":["ff1a14","ff7a50"],"黄":["ffa800","fff0b0"],"绿":["00cf84","5ff0b8"]}
const LAMP := {"小叶镇":[[.255,3.66,.22],[.255,3.24,.22],[.255,2.82,.22]],"枫林城":[[.33,3.575,.16],[.33,3.24,.16],[.33,2.905,.16]],"灯河港":[[0,3.625,.26],[0,3.285,.26],[0,2.945,.26]],"星川":[[0,3.893,.2],[0,3.488,.2],[0,3.083,.2]],"云端城市":[[0,3.94,.3],[0,3.46,.3],[0,2.98,.3]],"白鹤城":[[0,3.87,.2],[0,3.41,.2],[0,2.95,.2]],"沙漠绿洲":[[0,3.92,0],[0,3.46,0],[0,3.,0]],"剧场街":[[0,3.89,.2],[0,3.405,.2],[0,2.92,.2]]}
const MODE := {"星":0,"块":1,"纸":2,"沙":3,"沙面":4,"眼":5,"睑":6,"睫":7,"耳":8,"露":9,"枫":10,"环":13}
const ON := {"车绿":["车绿","人红"],"车黄":["车黄","人红"],"人行":["车红","人绿"]}
static func at(place: String, key: String) -> Vector3:
	var v: Array = LAMP[place][["车红","车黄","车绿"].find(key)]; return Vector3(v[0],v[1],v[2])
static func make(name: String, state := "车绿", day := 1., _b := false) -> Node3D:
	var place: String = name.split("_")[0]; var solo := name.ends_with("_行人"); var arm := name.ends_with("_横臂")
	var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(DIR+"/模型/"+name+".glb",st)
	var o: Node3D = d.generate_scene(st); var acts := []; var mats := []; var glass := []; var floats := []
	for c in o.find_children("*","ImporterMeshInstance3D",true,false)+o.find_children("*","MeshInstance3D",true,false):
		for s in c.mesh.get_surface_count():
			var n: String = c.mesh.surface_get_material(s).resource_name; var m; var part := n.split("_")
			if part.size()==2 and MODE.has(part[0]):
				m = shader("act"); var h: Array = HUE[part[1].right(1)]; m.set_shader_parameter("hue",Color(h[0])); m.set_shader_parameter("hot",Color(h[0]).lerp(Color(h[1]),.35) if place=="云端城市" and day>.5 else Color(h[1]))
				m.set_shader_parameter("mode",MODE[part[0]]); m.set_shader_parameter("pivot",at(place,part[1])); m.set_shader_parameter("grain",tex("grain.png")); m.set_shader_parameter("day",day)
				m.set_shader_parameter("power",{"云端城市":.76,"沙漠绿洲":.72,"剧场街":.86}.get(place,1.) if day>.5 else {"剧场街":.92}.get(place,1.)); acts.append([m,part[0],part[1]])
			elif n.begins_with("浮_"): m = shader("act"); m.set_shader_parameter("mode",11 if n=="浮_灯" else 12); m.set_shader_parameter("pivot",at(place,"车红")); m.set_shader_parameter("grain",tex("grain.png")); m.set_shader_parameter("day",day); m.set_shader_parameter("power",.86 if day>.5 else 1.); floats.append(m)
			elif n=="水_面": m = shader("water"); m.set_shader_parameter("day",day); m.set_shader_parameter("grain",tex("grain.png")); glass.append(m)
			elif n.begins_with("灯_"):
				m = shader("lens"); var h2: Array = HUE[n.right(1)]; m.set_shader_parameter("hue",Color(h2[0])); m.set_shader_parameter("hot",Color(h2[1])); m.set_shader_parameter("day",day); var walk: bool = n.begins_with("灯_人"); m.set_shader_parameter("pattern",1 if walk else {"小叶镇":0,"枫林城":2,"灯河港":3}[place]); m.set_shader_parameter("man",walk)
				if walk: m.set_shader_parameter("figure",tex((place if place in ["星川","白鹤城","小叶镇","枫林城","灯河港"] else "星川")+("_站" if n.ends_with("红") else "_走")+".png"))
				acts.append([m,"灯",n.substr(2)])
			elif n=="清玻璃": m = shader("clear"); m.set_shader_parameter("day",day); m.set_shader_parameter("veil",{"沙漠绿洲":.5,"灯河港":.45}.get(place,1.)); m.set_shader_parameter("tint",.20 if place=="沙漠绿洲" else 0.); m.set_shader_parameter("body",{"沙漠绿洲":.05,"灯河港":.02}.get(place,.10)); glass.append(m)
			elif n=="按钮": m = shader("line"); m.set_shader_parameter("hue",Color("ffd9a0")); m.set_shader_parameter("power",1.6 if day<.5 else 1.25)
			else:
				var a: Array = STUFF[n]; m = shader("stuff"); m.set_shader_parameter("base",Color(a[0])); m.set_shader_parameter("deep",Color(a[1])); m.set_shader_parameter("kind",a[2]); m.set_shader_parameter("gloss",a[3])
				m.set_shader_parameter("grain",tex("grain.png")); m.set_shader_parameter("day",day); m.set_shader_parameter("sky",Color("8fb4ee") if day>.5 else Color("9d94d8")); mats.append(m)
			c.mesh.surface_set_material(s,m)
	var halos := []
	if not solo:
		for off in ([Vector3.ZERO,Vector3(3.98,2.48,-.03)] if arm else [Vector3.ZERO]):
			var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2.ONE; q.mesh = qm; q.set_meta("off",off); q.material_override = shader("halo"); q.material_override.set_shader_parameter("size",Vector2(.95,.95)); q.custom_aabb = AABB(-Vector3.ONE*2,Vector3.ONE*4); q.cast_shadow = 0; o.add_child(q); halos.append(q)
	var l: OmniLight3D = null
	if day<.5 and not solo: l = OmniLight3D.new(); l.light_specular = 0.; l.omni_range = 3.5; o.add_child(l)
	o.set_meta("s",{"acts":acts,"mats":mats,"glass":glass,"floats":floats,"halos":halos,"light":l,"place":place,"solo":solo}); pose(o,state,day); return o
static func pose(o: Node3D, state: String, day := 1., before := "", x := 1., t := 2., left := .62):
	var S: Dictionary = o.get_meta("s"); var now: Array = ON[state]; var old: Array = ON[before] if before!="" else now
	var inn := smoothstep(.42,1.,x); var out := 1.-smoothstep(0.,.45,x)
	for a in S.acts:
		var on := 1. if a[2] in now else 0.; var mv := on
		if a[2] in now and not a[2] in old: on = smoothstep(.45,.66,x); mv = inn
		elif a[2] in old and not a[2] in now: on = out; mv = 1. if a[1] in ["星","纸","枫"] else out
		if a[1]=="环" and before!="" and a[2] in now and not a[2] in old: on = smoothstep(.72,.95,x)
		if a[1]=="灯": a[0].set_shader_parameter("lit",on); a[0].set_shader_parameter("grow",inn if a[2] in now and not a[2] in old and a[2][0]=="车" else 1.); continue
		if a[1] in ["沙","沙面"]: mv = left if a[2] in now else (.34 if a[2] in old and before!="" else .24)
		a[0].set_shader_parameter("on",on); a[0].set_shader_parameter("move",mv); a[0].set_shader_parameter("t",t)
	if S.solo:
		for m in S.mats: m.set_shader_parameter("lamp",Vector3.ZERO)
		return
	var car: String = now[0] if x>.45 or before=="" else old[0]; var P := at(S.place,car); var col := Color(HUE[car.right(1)][0]); var f := 1. if before=="" else absf(x-.45)/(.55 if x>.45 else .45)
	if S.floats.size()>0: # the lantern travels through the water and takes the colour of the height it reaches
		var A := at(S.place,old[0]); var B := at(S.place,now[0]); var e := smoothstep(0.,1.,x); P = A.lerp(B,e) if before!="" else B; f = 1.
		var e2 := smoothstep(.62,.95,x) if before!="" else 1.; var ca := Color(HUE[old[0].right(1)][0]); var cb := Color(HUE[now[0].right(1)][0]); col = ca.darkened(e2) if e2<.5 else cb.darkened(1.-e2)
		if before=="": col = cb
		else: col = ca.darkened(.86*smoothstep(.0,.30,x)) if x<.72 else cb.darkened(.86*(1.-smoothstep(.72,1.,x)))
		for m in S.floats: m.set_shader_parameter("move",P.y-at(S.place,"车红").y); m.set_shader_parameter("t",t); m.set_shader_parameter("hue",col); m.set_shader_parameter("hot",Color(HUE[(now[0] if x>=.72 else old[0]).right(1)][1])); m.set_shader_parameter("on",1.)
	for m in S.mats: m.set_shader_parameter("lamp",P); m.set_shader_parameter("lampcol",col*(.30-.08*(1.-day))*f)
	for m in S.glass: m.set_shader_parameter("glowcol",col*f); m.set_shader_parameter("lamp",P)
	for q in S.halos: q.position = P+q.get_meta("off"); q.material_override.set_shader_parameter("hue",col); q.material_override.set_shader_parameter("power",lerpf(.24,.06,day)*f)
	if S.light: S.light.position = P+Vector3(0,0,.12); S.light.light_color = col; S.light.light_energy = .22*f

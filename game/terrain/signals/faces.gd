extends RefCounted
## Adapted from #740 f8a58fa9 signal.gd. One material set per style and road axis.
const STUFF := {
	"绿铁":["2f6350","12322c",0,.52],"叶铁":["3f8063","1a4437",0,.50],"黄铜":["d9a95a","80562c",1,.68],"黑瓷":["1a2422","0c1312",5,.72],
	"拉丝":["8f98a8","333b4c",2,.72],"木":["8a5a3a","42281c",3,.28],"铜皮":["b8764a","5f3626",1,.55],"旧铜":["6a8f84","34524b",1,.36],"暗钢":["3c424c","1a1d24",2,.6],"黑玻璃":["0b0e13","07090c",5,.85],"面具木":["9a6238","55301c",3,.30],"刻线":["5a3420","3a2014",3,.2],"红布":["a8322c","5c1616",4,.1],"米漆":["ead9b4","b09a74",5,.3],"夜蓝":["1b2740","0e1526",5,.35],"浅木":["c4a473","8a6a44",3,.25],"瓦":["4a4c55","22242c",4,.30],"旧木":["8d6a4a","4a3222",3,.3],"旧黄铜":["b0884e","5e401f",1,.42],"耳内":["6b2f22","3a1712",3,.2],"鼻":["2a1712","160b08",5,.6],"黑木":["3a2f2b","1a1412",3,.35],"陶":["c98d62","8d5638",4,.12],"黑铁":["2e3138","15171c",0,.42],"白瓷":["eae6dc","b7b2ac",6,.55],"漆":["241416","100a0c",5,.78],"石":["b3aca2","7d766f",4,.10],
	"青铁":["1f5560","0c2a33",0,.55]}
const HUE := {"红":["ff1a14","ff7a50"],"黄":["ffa800","fff0b0"],"绿":["00cf84","5ff0b8"]}
const LAMP := {
	"小叶镇":[[.255,3.66,.22],[.255,3.24,.22],[.255,2.82,.22]],
	"枫林城":[[.33,3.575,.16],[.33,3.24,.16],[.33,2.905,.16]],
	"灯河港":[[0,3.625,.26],[0,3.285,.26],[0,2.945,.26]],
	"星川":[[0,3.893,.2],[0,3.488,.2],[0,3.083,.2]],"云端城市":[[0,3.94,.3],[0,3.46,.3],[0,2.98,.3]],"白鹤城":[[0,3.87,.2],[0,3.41,.2],[0,2.95,.2]],"沙漠绿洲":[[0,3.92,0],[0,3.46,0],[0,3.,0]],"剧场街":[[0,3.89,.2],[0,3.405,.2],[0,2.92,.2]]}
const PRISMS := {"小叶镇":0, "枫林城":2, "灯河港":3}
const MODE := {"星":0,"块":1,"纸":2,"沙":3,"沙面":4,"眼":5,"睑":6,"睫":7,"耳":8}

const ON := {
	"车绿":["车绿","人红"], "车黄":["车黄","人红"],
	"人行":["车红","人绿"], "清场":["车红","人红"]
}
const SHADERS := {
	"act":preload("res://terrain/signals/sh/act.gdshader"),
	"lens":preload("res://terrain/signals/sh/lens.gdshader"),
	"clear":preload("res://terrain/signals/sh/clear.gdshader"),
	"line":preload("res://terrain/signals/sh/line.gdshader"),
	"stuff":preload("res://terrain/signals/sh/stuff.gdshader"),
	"halo":preload("res://terrain/signals/sh/halo.gdshader")
}
var place:String
var solo:bool
var east_west:bool
var materials:={}
var acts:=[]
var glass:ShaderMaterial
var stuff:=[]
var button:ShaderMaterial
var halo:ShaderMaterial
var bulb:=Vector3.ZERO
var tint:=Color.BLACK
var power:=0.
var daylight:=-1.
var textures:Dictionary
var transitioning:=false
var active:=""
var seen:=-1

func _init(style:String,axis:bool,cache:Dictionary):
	place=style.get_slice("_",0)
	solo=style.ends_with("_行人")
	east_west=axis
	textures=cache
	if not solo:
		halo=shader("halo")
		halo.set_shader_parameter("size",Vector2(.95,.95))

static func shader(key:String)->ShaderMaterial:
	var m:=ShaderMaterial.new()
	m.shader=SHADERS[key]
	return m

func tex(file:String)->Texture2D:
	if not textures.has(file):
		var path:="res://terrain/signals/tex/"+file
		if ResourceLoader.exists(path,"Texture2D"):
			textures[file]=load(path)
		else:
			var image:=Image.load_from_file(path)
			image.generate_mipmaps()
			textures[file]=ImageTexture.create_from_image(image)
	return textures[file]

func at(key:String)->Vector3:
	var v:Array=LAMP[place][["车红","车黄","车绿"].find(key)]
	return Vector3(v[0],v[1],v[2])

func surface(tag:String)->ShaderMaterial:
	if materials.has(tag):return materials[tag]
	var m:ShaderMaterial
	var part:=tag.split("_")
	if part.size()==2 and MODE.has(part[0]):
		m=shader("act")
		m.set_shader_parameter("mode",MODE[part[0]])
		m.set_shader_parameter("pivot",at(part[1]))
		m.set_shader_parameter("grain",tex("grain.png"))
		acts.append([m,part[0],part[1]])
	elif tag.begins_with("灯_"):
		m=shader("lens")
		var walker:=tag.begins_with("灯_人")
		m.set_shader_parameter("pattern",1 if walker else PRISMS[place])
		m.set_shader_parameter("man",walker)
		if walker:
			var face:=place if place in ["星川","白鹤城"] or PRISMS.has(place) else "星川"
			m.set_shader_parameter("figure",tex(face+("_站.png" if tag.ends_with("红") else "_走.png")))
		acts.append([m,"灯",part[1]])
	elif tag=="清玻璃":
		m=shader("clear")
		m.set_shader_parameter("veil",.5 if place=="沙漠绿洲" else 1.)
		m.set_shader_parameter("tint",.20 if place=="沙漠绿洲" else 0.)
		m.set_shader_parameter("body",.05 if place=="沙漠绿洲" else .10)
		glass=m
	elif tag=="按钮":
		m=shader("line")
		m.set_shader_parameter("hue",Color("ffd9a0"))
		button=m
	else:
		var a:Array=STUFF[tag]
		m=shader("stuff")
		m.set_shader_parameter("base",Color(a[0]))
		m.set_shader_parameter("deep",Color(a[1]))
		m.set_shader_parameter("kind",a[2])
		m.set_shader_parameter("gloss",a[3])
		m.set_shader_parameter("grain",tex("grain.png"))
		stuff.append(m)
	if tag.contains("_"):
		var hue:Array=HUE[tag.right(1)]
		m.set_shader_parameter("hue",Color(hue[0]))
		m.set_shader_parameter("hot",Color(hue[1]))
	materials[tag]=m
	daylight=-1.
	return m

func sun(day:float):
	daylight=day
	for m in stuff:
		m.set_shader_parameter("day",day)
		m.set_shader_parameter("sky",Color("9d94d8").lerp(Color("8fb4ee"),day))
	if glass:glass.set_shader_parameter("day",day)
	if button:button.set_shader_parameter("power",lerpf(1.6,1.25,day))
	for a in acts:
		a[0].set_shader_parameter("day",day)
		if a[1]=="灯":continue
		var night_power:=.92 if place=="剧场街" else 1.
		var day_power:float={"云端城市":.76,"沙漠绿洲":.72,"剧场街":.86}.get(place,1.)
		a[0].set_shader_parameter("power",lerpf(night_power,day_power,day))
		if place=="云端城市":
			var h:Array=HUE[a[2].right(1)]
			a[0].set_shader_parameter("hot",Color(h[1]).lerp(Color(h[0]),.65*day))

# The red signal stays steady when only the pedestrian pair changes.
func pose(state:String,before:String,x:float,t:float,left:float,day:float):
	var update_day:=absf(day-daylight)>.001
	if update_day:sun(day)
	if not update_day and active==state and not transitioning and x>=1.:
		if not solo and place=="云端城市":
			for a in acts:
				if a[1]=="块":a[0].set_shader_parameter("t",t)
		elif not solo and place=="沙漠绿洲":
			for a in acts:
				if a[2]==ON[state][0]:a[0].set_shader_parameter("move",left)
		return
	active=state
	transitioning=x<1.
	var now:Array=ON[state]
	var old:Array=ON[before] if transitioning else now
	var opening:=smoothstep(.42,1.,x)
	var closing:=1.-smoothstep(0.,.45,x)
	for a in acts:
		var lit:=1. if a[2] in now else 0.
		var motion:=lit
		if a[2] in now and a[2] not in old:
			lit=smoothstep(.45,.66,x)
			motion=opening
		elif a[2] in old and a[2] not in now:
			lit=closing
			motion=1. if a[1] in ["星","纸"] else closing
		if a[1]=="灯":
			a[0].set_shader_parameter("lit",lit)
			var warming:bool=a[2]==now[0] and old[0]!=now[0]
			a[0].set_shader_parameter("grow",opening if warming else 1.)
			continue
		if a[1] in ["沙","沙面"]:
			motion=left if a[2] in now else lerpf(.34,.24,x) if a[2] in old else .24
		a[0].set_shader_parameter("on",lit)
		a[0].set_shader_parameter("move",motion)
		if a[1]=="块":a[0].set_shader_parameter("t",t)
	if solo:return
	var car:String=now[0] if x>.45 else old[0]
	bulb=at(car)
	tint=Color(HUE[car.right(1)][0])
	power=1. if old[0]==now[0] else absf(x-.45)/(.55 if x>.45 else .45)
	for m in stuff:
		m.set_shader_parameter("lamp",bulb)
		m.set_shader_parameter("lampcol",tint*(.30-.08*(1.-day))*power)
	if glass:
		glass.set_shader_parameter("glowcol",tint*power)
		glass.set_shader_parameter("lamp",bulb)
	halo.set_shader_parameter("hue",tint)
	halo.set_shader_parameter("power",lerpf(.24,.06,day)*power)

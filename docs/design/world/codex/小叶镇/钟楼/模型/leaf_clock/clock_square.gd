@tool
extends Node3D
## 小叶镇钟楼和广场。原点：塔的中心，广场地面。白天和晚上跟着游戏的 mai_cycle 走，不用另外切换。
## 游戏每分钟叫一次 set_time(几点)；开关门叫 open_door(0 到 1)；整点叫 strike()。
@export_range(0.,24.) var hour:=10.:
	set(v):
		hour=v
		if is_node_ready():set_time(v)
@export_range(0.,1.) var door:=0.:
	set(v):
		door=v
		if is_node_ready():open_door(v)
const KIND={"plaster":1,"plaster_inside":1,"stone":2,"wood":3,"paint":4,"tile":5,"bronze":6,"iron":6,"lead":6,"paving":7,"brick":11,"glass":8,"dial":9,"flower":0,"dark":0}
const FLAT=["paving","glass","dial"]
static var mats:={}
static var leafmat:Material
var t:=0.
var ring:=-1.
func _ready():
	dress(self);set_time(hour);open_door(door)
func dress(n:Node):
	for m:MeshInstance3D in n.find_children("*","MeshInstance3D",true,false):
		if m.name=="leaves":
			m.material_override=leaves();continue
		var flat:=true;m.lod_bias=1. if String(m.get_parent().name)=="roof_tiles" else 64.     # 自动简化会把烤好的软影拉成一条一条，只有瓦面可以用
		for i in m.mesh.get_surface_count():
			var k:String=m.mesh.surface_get_material(i).resource_name
			m.set_surface_override_material(i,paint(k));flat=flat and (k in FLAT or k=="stone" and n==self and m.get_parent().name=="paving")
		if flat:m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for p in ["stairs_floors","clockwork","pendulum"]:
		for m:MeshInstance3D in $Tower.get_node(p).find_children("*","MeshInstance3D",true,false):m.visibility_range_end=180.
static func paint(k:String)->ShaderMaterial:
	if not mats.has(k):
		var m:=ShaderMaterial.new();m.shader=load("res://leaf_clock/materials/clock.gdshader");m.set_shader_parameter("kind",KIND[k]);m.resource_name=k;mats[k]=m
	return mats[k]
static func leaves()->Material:
	if leafmat==null:
		if not Engine.is_editor_hint() and ResourceLoader.exists("res://look/grove.gd"):leafmat=load("res://look/grove.gd").material()
		else:
			var m:=ShaderMaterial.new();m.shader=load("res://leaf_clock/materials/leaf_plain.gdshader");m.set_shader_parameter("leaf",load("res://leaf_clock/materials/leaf_card.png"));leafmat=m
	return leafmat
## 晚上的灯：1 亮，0 全关（窗、钟面、墙上的灯光）
func set_lamps(v:float):
	for m in mats.values():m.set_shader_parameter("lit",v)
func set_time(h:float):
	for f in ["north","east","south","west"]:
		for q in [["hour",h/12.],["minute",fmod(h,1.)]]:
			var n:Node3D=$Tower/Hands.get_node(q[0]+"_"+f);if not n.has_meta("home"):n.set_meta("home",n.basis)
			n.basis=n.get_meta("home")*Basis(Vector3.BACK,-fmod(q[1],1.)*TAU)
## 两扇门一起往屋里开，1 = 90 度
func open_door(v:float):
	for q in [["door_left",1.],["door_right",-1.]]:
		var n:Node3D=$Tower.get_node(q[0]);if not n.has_meta("home"):n.set_meta("home",n.basis)
		n.basis=n.get_meta("home")*Basis(Vector3.UP,v*PI/2.*q[1])
## 敲一下：大钟轻轻摆几下就停。声音由游戏放
func strike():ring=0.
func _process(d:float):
	if Engine.is_editor_hint():return
	t+=d
	$Tower/pendulum.rotation.z=.035*sin(t*TAU/3.4)     # 摆长 2.85 米，一个来回 3.4 秒
	$Tower/vane.rotation.y=-.7+.22*sin(t*.31)+.10*sin(t*.83+1.)
	if ring>=0.:
		ring+=d;$Tower/bell.rotation.x=.10*sin(ring*TAU/2.1)*exp(-ring*.45)
		if ring>9.:ring=-1.;$Tower/bell.rotation.x=0.

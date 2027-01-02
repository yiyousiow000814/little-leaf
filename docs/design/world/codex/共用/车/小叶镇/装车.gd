extends RefCounted
# 小叶镇的车。build(父节点, 这个文件夹, "近"/"中"/"远") → 车（Dictionary：件、数、材质）。车头 -Z，右 +X，地面 y=0
# 材质用到 res://town/station/shaders/light.gdshaderinc 和 res://town/relative.gdshaderinc（站前街的光）
const 顺序=["车身","车顶","腰线","轮子","座椅布","座椅皮和仪表台","门布和后座","下摆"]
static func sh(p):
	if ResourceLoader.exists(p):return load(p)
	var s=Shader.new();s.code=FileAccess.get_file_as_string(p).replace('#include "颜色.gdshaderinc"',FileAccess.get_file_as_string(p.get_base_dir()+"/颜色.gdshaderinc")+"\n//");return s
static func glb(p):
	if ResourceLoader.exists(p):return load(p).instantiate()
	var g=GLTFDocument.new();var s=GLTFState.new();g.append_from_file(p,s);return g.generate_scene(s)
static func v3(a):return Vector3(a[0],a[1],a[2])
static func build(root:Node3D,dir:String,lv:="近",颜色:="薄荷绿",车头:="新芽"):
	var J=JSON.parse_string(FileAccess.get_file_as_string(dir+"/车.json"));var d=dir+"/材质/"
	var car=sh(d+"车身.gdshader");var pane=sh(d+"玻璃.gdshader");var cs=ShaderMaterial.new();var c=sh(d+"影子.gdshader")
	cs.shader=c;cs.set_shader_parameter("inset",.016 if lv!="远" else .03)
	var ln=ShaderMaterial.new();ln.shader=sh(d+"线.gdshader")
	var G=glb(dir+"/车_%s.glb"%lv);root.add_child(G);G.add_child(glb(dir+"/车头_%s_%s.glb"%[车头,lv]));var N={};var M=[]
	for mi in G.find_children("*","MeshInstance3D",true,false):
		var k=String(mi.name);if not J["件"].has(k):continue
		N[k]=mi;var gl=k.begins_with("玻璃")
		var m=ShaderMaterial.new();m.shader=pane if gl else car;m.set_shader_parameter("part_at",v3(J["件"][k]["轴心"]));
		if not gl:m.set_shader_parameter("lift",.06);m.set_shader_parameter("mud_a",0.2);m.set_shader_parameter("mud_h",0.28)
		if not gl:m.set_shader_parameter("wheels",Vector3(-J["轮"]["前轴"],-J["轮"]["后轴"],J["轮"]["半径"]))
		M.append(m)
		if k.begins_with("轮"):m.set_shader_parameter("is_wheel",1.)
		if gl and lv=="远":m.set_shader_parameter("solid",1.)
		if not gl:m.next_pass=ln
		mi.material_override=m;mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if not gl:
			var q=MeshInstance3D.new();q.mesh=mi.mesh;q.material_override=cs;q.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY;mi.add_child(q)
	# 门上的玻璃跟着门走
	for s in ["左","右"]:
		if N.has("玻璃_门_"+s):
			N["玻璃_门_"+s].reparent(N["门_"+s],false);N["玻璃_门_"+s].position=Vector3.ZERO
			N["玻璃_门_"+s].material_override.set_shader_parameter("belt",J.get("窗台",.945))
	var C={"件":N,"数":J,"材质":M,"线":ln,"架":G,"车头":车头};换颜色(C,颜色);return C
# 街上第几辆车用哪款车头：三款轮着来，相邻的不同，三款一样多。每条街的「街号」不同，才不会每条街都从同一款开始
static func 挑车头(第几辆:int,街号:=0)->String:
	return ["新芽","藤叶","叶脉"][posmod(第几辆+街号,3)]
# 一次换一整套（名字在 车.json 的「颜色」里），或者给 {"车身":Color(...)} 只换一处
static func 换颜色(C,名或表):
	var t=C["数"]["颜色"][名或表] if 名或表 is String else 名或表;var p=C.get("色",PackedColorArray())
	if p.is_empty():p.resize(8)
	for i in 8:
		if t.has(顺序[i]):p[i]=t[顺序[i]] if t[顺序[i]] is Color else Color(t[顺序[i]])
	C["色"]=p
	for m in C["材质"]+[C["线"]]:m.set_shader_parameter("pal",p)
# 度：0 关着，60 全开。一边转一边往外推，前边才不会刮到车身
static func 开门(C,边:String,度:float):
	var a=clampf(度,0.,60.);var q=C["数"]["门"]["推"];var t=clampf(a/q[0],0.,1.);var o=(q[1]+q[2]*clampf((a-q[3])/q[4],0.,1.))*t*t*(3.-2.*t)+.004*minf(a,1.)
	var s=1. if 边=="右" else -1.;var n=C["件"]["门_"+边];n.position=v3(C["数"]["件"]["门_"+边]["轴心"])+Vector3(s*o,0,0);n.rotation.y=s*deg_to_rad(a)
# t：0 关着，1 降到底
static func 降玻璃(C,边:String,t:float):
	var g=C["件"]["玻璃_门_"+边];var v=v3(C["数"]["玻璃降"][边])*clampf(t,0.,1.);g.position=v;g.material_override.set_shader_parameter("drop_y",-v.y)
# 度：前轮转的角度，左正右负，最多 32；方向盘跟着转 14 倍
static func 转向(C,度:float):
	for k in ["轮_前左","轮_前右"]:C["件"][k].rotation.y=deg_to_rad(度)
	if C["件"].has("方向盘"):C["件"]["方向盘"].basis=Basis(v3(C["数"]["方向盘轴"]).normalized(),deg_to_rad(度)*14.)
# 走了多少米，轮子跟着滚
static func 滚(C,米:float):
	for k in C["件"]:
		if k.begins_with("轮"):C["件"][k].rotation=Vector3(-米/C["数"]["轮"]["半径"],C["件"][k].rotation.y,0)
# 前座前后滑：0 最后，.18 最前（身高 1.94 米用 0，1.75 米用 .09，1.60 米用 .15）
static func 滑座椅(C,边:String,米:float):
	var k="座_"+边;if C["件"].has(k):C["件"][k].position=v3(C["数"]["件"][k]["轴心"])+Vector3(0,0,-clampf(米,0.,.18))
# 灯：前灯、尾灯、转向灯、车里灯，0…1
static func 灯(C,前:float,尾:float,转:float,里:float):
	for m in C["材质"]:m.set_shader_parameter("lamps",Vector4(前,尾,转,里))
# 碰撞：车身一个、两扇门各一个（跟着门转）
static func 碰撞(C):
	var J=C["数"]["碰撞"]
	for k in ["车身","车窗前","门_左","门_右"]:
		var b=AnimatableBody3D.new();b.sync_to_physics=false;(C["件"][k] if k.begins_with("门") else C["架"]).add_child(b)
		for q in J[k]:
			var s=CollisionShape3D.new();var x=BoxShape3D.new();x.size=v3(q[1]);s.shape=x;s.position=v3(q[0]);b.add_child(s)
			if q.size()>2:s.rotation_degrees=v3(q[2])

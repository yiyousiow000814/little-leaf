extends RefCounted
# 把车的零件和材质装起来：build(父节点, 这个文件夹, "近" / "中" / "远")，回传 {件名: 节点}
# 材质用到 res://town/station/shaders/light.gdshaderinc 和 res://town/relative.gdshaderinc（站前街的光）
static func sh(p):
	var s=Shader.new();s.code=FileAccess.get_file_as_string(p);return s
static func glb(p):
	if ResourceLoader.exists(p):return load(p).instantiate()
	var g=GLTFDocument.new();var s=GLTFState.new();g.append_from_file(p,s);return g.generate_scene(s)
static func build(root:Node3D,dir:String,lv:="近"):
	var J=JSON.parse_string(FileAccess.get_file_as_string(dir+"/车.json"));var d=dir+"/材质/"
	var car=sh(d+"车身.gdshader");var pane=sh(d+"玻璃.gdshader");var ln=ShaderMaterial.new();ln.shader=sh(d+"线.gdshader")
	var cs=ShaderMaterial.new();var c=sh(d+"影子.gdshader");if lv=="远":c.code=c.code.replace("cull_front","cull_disabled")
	cs.shader=c
	var G=glb(dir+"/车_%s.glb"%lv);root.add_child(G);var N={}
	for mi in G.find_children("*","MeshInstance3D",true,false):
		var k=String(mi.name);if not J["件"].has(k):continue
		N[k]=mi;var a=J["件"][k]["轴心"];var gl=k.begins_with("玻璃")
		var m=ShaderMaterial.new();m.shader=pane if gl else car;m.set_shader_parameter("part_at",Vector3(a[0],a[1],a[2]))
		if k.begins_with("轮"):m.set_shader_parameter("is_wheel",1.)
		if gl and lv=="远":m.set_shader_parameter("solid",1.)
		if not gl:m.next_pass=ln
		mi.material_override=m;mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for k in N:
		if k.begins_with("玻璃"):continue
		var q=MeshInstance3D.new();q.mesh=N[k].mesh;q.material_override=cs;q.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY;N[k].add_child(q)
	return N

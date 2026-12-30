extends Node3D
# 古树两根大枝的近看:树皮、粗枝、小枝、叶簇、藤、木桥。每块约 50 米,照人和块的距离换精细程度。
# 用法: var n=load("res://town/elder_near/near.gd").new()
#       n.grain=district 的 grain 噪点图; n.receivers=sky.receivers   # 天色(sun_dir、daylight)照这张单子送进材质
#       add_child(n); n.build()
const NEAR=42.0      # 米:这以内用近的
const MID=170.0      # 米:这以内用中的,再远用远的
const HOLD=6.0       # 换回来要多走这么多,免得在边上闪
var folder="res://town/elder_near/"
var grain:Texture2D
var receivers=[]
var mats={}
var pieces=[]
var kit={}
func build(all_now=false):
	var j=JSON.parse_string(FileAccess.get_file_as_string(folder+"near.json"))
	for k in 4:
		for n in ["hi","lo","card","bush"]:kit[n+str(k)]=dress(load(folder+"meshes/tuft_"+n+str(k)+".res"))
	for b in j["块"]:
		var h=Node3D.new();h.name=b["名"];h.position=Vector3(b["原点"][0],b["原点"][1],b["原点"][2]);add_child(h)
		var x=b["盒"];pieces.append({b=b,node=h,box=AABB(Vector3(x[0],x[1],x[2]),Vector3(x[3]-x[0],x[4]-x[1],x[5]-x[2])),now=-1,made={}})
func picture(n):
	if ResourceLoader.exists(folder+n+".png"):return load(folder+n+".png")
	var raw=Image.load_from_file(folder+n+".png");raw.generate_mipmaps();return ImageTexture.create_from_image(raw)
func surface(key):
	if mats.has(key):return mats[key]
	var m=ShaderMaterial.new();m.shader=load(folder+"elder_near.gdshader")
	m.set_shader_parameter("mode",{"ElderGlow":2,"ElderBough":5,"ElderNearLeaf":6,"ElderVine":7,"ElderSpray":8,"ElderFoliage":9,"ElderPlank":10}[key]);m.set_shader_parameter("grain",grain)
	if key=="ElderBough":m.set_shader_parameter("bark_map",picture("bark"))
	if key=="ElderSpray":m.set_shader_parameter("spray_map",picture("tuft"))
	if key=="ElderFoliage":m.set_shader_parameter("spray_map",picture("foliage"))
	receivers.append(m);mats[key]=m;return m
func dress(m):
	for s in m.get_surface_count():m.surface_set_material(s,surface(m.surface_get_name(s)))
	return m
func make(p,l):
	var g=Node3D.new();p.node.add_child(g);var f=p.b["网格"][l]
	if f!="":
		var o=MeshInstance3D.new();o.mesh=dress(load(folder+"meshes/"+f+".res"));o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l<2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;g.add_child(o)
	if p.b.has("簇"):
		var bin=FileAccess.open(folder+"leaves.bin",FileAccess.READ);var t=p.b["丛" if l==2 else "簇"]
		for q in t:
			bin.seek(int(t[q][0]));var mm=MultiMesh.new();mm.transform_format=MultiMesh.TRANSFORM_3D
			mm.mesh=kit[["hi" if q[1]=="1" else "lo","card","bush"][l]+q[0]];mm.instance_count=int(t[q][2])
			mm.buffer=bin.get_buffer(int(t[q][1])).decompress(int(t[q][2])*48,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
			var o=MultiMeshInstance3D.new();o.multimesh=mm;o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if l==0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;g.add_child(o)
	return g
func distance(box,e):return e.distance_to(e.clamp(box.position,box.end))
func _process(_dt):
	var c=get_viewport().get_camera_3d()
	if c:look(c.global_position,2)
func look(e,budget=9999):
	# 每帧最多新做两块;还没做好以前,旧的那一层先留着
	for p in pieces:
		var d=distance(p.box,e);var l=0 if d<NEAR else (1 if d<MID else 2)
		if p.now>=0 and l<p.now and d>([NEAR,MID][l])-HOLD:l=p.now
		if l==p.now:continue
		if not p.made.has(l):
			if budget<=0:continue
			budget-=1;p.made[l]=make(p,l)
		for k in p.made:p.made[k].visible=k==l
		if p.now==0 and l!=0:p.made[0].queue_free();p.made.erase(0)
		p.now=l

class_name StationStreet
extends Node3D
# 小叶镇 站前街：照 street.json 把两段二十七间店的门面、货、人行道、街树摆出来。
# 房子坐标：x 往右（站在街上看），y 往上，z 朝街；原点是门面正中、一楼地板。
const DIR="res://town/station/"
const FAR_GOODS=70.      # 店里和门口的货，多远以后不画
const FAR_FLOWERS=90.
const FAR_PAVING=36.
var meshes={}
var shared={}
var doors={}
func mesh(k:String)->Mesh:
	if not meshes.has(k):meshes[k]=load(DIR+"meshes/"+k+".res") if ResourceLoader.exists(DIR+"meshes/"+k+".res") else null
	return meshes[k]
func image(k:String)->Texture2D:
	var p=DIR+"textures/"+k+".png"
	if ResourceLoader.exists(p):return load(p)
	var im=Image.load_from_file(p);im.generate_mipmaps();return ImageTexture.create_from_image(im)
func mat(key:String,shader:String,ps:={})->ShaderMaterial:
	if not shared.has(key):
		var m=ShaderMaterial.new();m.shader=load(DIR+"shaders/"+shader+".gdshader")
		for k in ps:m.set_shader_parameter(k,ps[k])
		shared[key]=m
	return shared[key]
func put(parent:Node3D,k:String,m:Material,far:=0.,at:=Transform3D())->MeshInstance3D:
	var ms=mesh(k)
	if ms==null:return null
	var n=MeshInstance3D.new();n.name=k+("" if at==Transform3D() else "_%d"%parent.get_child_count());n.mesh=ms;n.material_override=m;n.transform=at
	if far>0.:n.visibility_range_end=far;n.visibility_range_end_margin=4.
	parent.add_child(n);return n
static func frame(r:Array,i:Array)->Basis:
	return Basis(Vector3(r[0],0,r[1]).normalized(),Vector3.UP,-Vector3(i[0],0,i[1]).normalized())
func build(only:=[])->void:
	var d=JSON.parse_string(FileAccess.get_file_as_string(DIR+"street.json"))
	var trim=mat("trim","trim",{"wood":image("wood"),"rock":image("stone")});var soft=mat("soft","soft");var thin=mat("thin","soft",{"through":.5});var cloth=mat("cloth","soft",{"through":0.,"fill":.40})
	for h in d["房子"]:
		var id=str(int(h["编号"]));var o=h["门面正中"]
		if not only.is_empty() and not id in only:continue
		var n=Node3D.new();n.name="shop_"+id;add_child(n);n.transform=Transform3D(frame(h["往右"],h["往屋里"]),Vector3(o[0],h["地板海拔"],o[1]))
		put(n,id+"_front",trim);put(n,id+"_back",soft);put(n,id+"_awning",thin)
		var L=PackedVector3Array();var lm=h["吊灯"]
		for q in 4:L.append(Vector3(lm[q][0],-lm[q][2],lm[q][1]) if q<lm.size() else Vector3.ZERO)   # 着色器里用 (右, 往里, 上)
		put(n,id+"_goods",mat("in"+id,"inside",{"lamps":L,"nl":lm.size()}),FAR_GOODS);put(n,id+"_leaves",mat("leaf"+id,"inside",{"lamps":L,"nl":lm.size(),"through":.55}),FAR_GOODS)
		put(n,id+"_glass",mat("glass","glass"))
		var dr=h["门"];var leaf=Node3D.new();leaf.name="door";n.add_child(leaf);leaf.position=Vector3(dr["门轴"][0],dr["门轴"][1],dr["门轴"][2])
		put(leaf,id+"_door",trim);put(leaf,id+"_doorglass",mat("glass","glass"));doors[id]=[leaf,deg_to_rad(float(dr["推开往哪边转"])*78.),dr];door(id,dr["营业时开几度"]/78.)
		var s=put(n,id+"_steam",mat("steam","steam"),40.)
		if s:s.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for w in h["楼上的窗"]:
			var at=Transform3D(Basis(),Vector3(w["x"],w["y"],0));put(n,"window_dark",mat("dark","dark"),0.,at);put(n,"window_curtain",cloth,0.,at)
			if w["花箱"]:put(n,"window_leaves",soft,FAR_FLOWERS,at);put(n,"window_flowers",thin,FAR_FLOWERS,at)
	for p in d["人行道"]:
		var n=Node3D.new();n.name="paving_"+p["名"];add_child(n);n.transform=Transform3D(frame(p["往右"],p["往屋里"]),Vector3(p["原点"][0],p["原点"][1],p["原点"][2]))
		var bent=mesh("pavingfar_"+p["名"])!=null   # 第二段沿着弯的路边石，墙脚的暗已经在顶点上
		var stone=mat("pit","stone",{"wall_on":0.}) if bent else mat("stone","stone")
		var near=put(n,"paving_"+p["名"],stone);put(n,"joint_"+p["名"],stone)
		if bent:   # 远处换成平的石板，三角只有五十分之一。两边多叠一米，不留空
			near.visibility_range_end=FAR_PAVING+1.;put(n,"pavingfar_"+p["名"],stone).visibility_range_begin=FAR_PAVING
# ground(x,z) 给出地面高；人行道上那几棵在 street.json 里已有 y
func plant(ground:Callable)->void:
	var d=JSON.parse_string(FileAccess.get_file_as_string(DIR+"street.json"));var bark=mat("bark","bark");var leaf=mat("leaf","leaf",{"tex":image("leaf_spray")});var pit=mat("pit","stone",{"wall_on":0.})
	var base=frame(d["人行道"][0]["往右"],d["人行道"][0]["往屋里"])
	for t in d["新的街树"]:
		var y=t["y"] if t["y"]!=null else ground.call(t["x"],t["z"])+.145
		var n=Node3D.new();n.name="tree_%d_%d"%[t["x"],t["z"]];add_child(n);n.transform=Transform3D(base,Vector3(t["x"],y,t["z"]))
		var at=Transform3D(Basis(Vector3.UP,t["转"]).scaled(Vector3.ONE*float(t["大小"])),Vector3.ZERO)
		for k in ["wood","leaf"]:
			var q=put(n,"tree%d_%s"%[int(t["模型"]),k],bark if k=="wood" else leaf,0.,at);q.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		put(n,"tree_pit",pit)
# 门往店里推。much：0 关上，1 开到底。营业时开着的店 build() 已经打开，打烊全部 door(编号,0.)
func door(id:String,much:float)->void:
	if doors.has(id):doors[id][0].rotation.y=doors[id][1]*clampf(much,0.,1.)
# 店里和门口挡人的东西：street.json 里量好的盒子 [中心 x, y, z, 宽, 高, 深]，在每间店自己的坐标里
func solid(layer:=1)->void:
	var d=JSON.parse_string(FileAccess.get_file_as_string(DIR+"street.json"))
	for h in d["房子"]:
		var id=str(int(h["编号"]));var o=h["门面正中"];var b=StaticBody3D.new();b.name="solid_"+id;b.collision_layer=layer;add_child(b)
		b.transform=Transform3D(frame(h["往右"],h["往屋里"]),Vector3(o[0],h["地板海拔"],o[1]))
		for q in h["挡人的盒子"]:
			var c=CollisionShape3D.new();var s=BoxShape3D.new();s.size=Vector3(q[3],q[4],q[5]);c.shape=s;c.position=Vector3(q[0],q[1],q[2]);b.add_child(c)
		if doors.has(id):   # 门扇自己也挡人，跟着门转
			var dr=doors[id][2];var db=StaticBody3D.new();db.collision_layer=layer;doors[id][0].add_child(db)
			var c=CollisionShape3D.new();var s=BoxShape3D.new();s.size=Vector3(dr["宽"]-.06,dr["高"]-.05,.05);c.shape=s;c.position=Vector3(dr["推开往哪边转"]*dr["宽"]/2.,dr["高"]/2.,.02);db.add_child(c)
# 天色：门面、人行道、街树的暗部亮度照场景自己的太阳、月亮和环境光走。数字没有变就不重算
const NOON_AIR=Vector3(.188,.267,.657)     # 下午两点的环境光（线性颜色 × 强度）
const NOON_SUN=2.55                        # 下午两点的太阳亮度
var suns=[]
var seen:=Vector3(-1,-1,-1)
var seen_sun:=-1.
static func bright(c:Color,e:float)->Vector3:
	var l=c.srgb_to_linear();return Vector3(l.r,l.g,l.b)*e
func _process(_d)->void:
	var cam=get_viewport().get_camera_3d();if cam==null:return
	var e:Environment=cam.environment if cam.environment else get_world_3d().environment
	if e==null:return
	if suns.is_empty() or not is_instance_valid(suns[0]):suns=get_tree().root.find_children("*","DirectionalLight3D",true,false)
	var air=bright(e.ambient_light_color,e.ambient_light_energy);var s=Vector3.ZERO
	for l in suns:
		if is_instance_valid(l) and l.visible:s+=bright(l.light_color,l.light_energy)
	var lum=s.dot(Vector3(.3,.6,.1))
	if air.distance_to(seen)<.002 and absf(lum-seen_sun)<.004:return
	seen=air;seen_sun=lum
	var a=(air/NOON_AIR).clamp(Vector3.ZERO,Vector3.ONE*1.3);var k=clampf(lum/NOON_SUN,0.,1.)
	var sky=a*.45+Vector3.ONE*.55*k
	var warm=s/maxf(lum,.001);var ground=a*.35+warm.lerp(Vector3.ONE,.4)*.65*k
	var ev=1.-smoothstep(.22,.62,sky.dot(Vector3(.3,.6,.1)))
	for m in shared.values():
		m.set_shader_parameter("day_sky",sky);m.set_shader_parameter("day_ground",ground);m.set_shader_parameter("evening",ev)

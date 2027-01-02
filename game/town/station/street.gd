class_name StationStreet
extends Node3D
# 小叶镇 站前街两段：照 street.json 把二十七间店的门面、货、人行道、街树摆出来。
# 房子坐标：x 往右（站在街上看），y 往上，z 朝街；原点是门面正中、一楼地板。
const DIR="res://town/station/"
const FAR_GOODS=70.      # 店里和门口的货，多远以后不画
const FAR_FLOWERS=90.
const FAR_PAVING=36.
var panels := []
var doors := {}
var meshes={}
var shared={}
var profiles=preload("res://town/station/profiles.gd").new()
var hanging=preload("res://town/station/hanging.gd").new()
var curtains=preload("res://town/station/curtain.gd").new()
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
	if far>0.:get_node("/root/Quality").distance(n,"scenery",0.,far,4.)
	parent.add_child(n);return n
static func frame(r:Array,i:Array)->Basis:
	return Basis(Vector3(r[0],0,r[1]).normalized(),Vector3.UP,-Vector3(i[0],0,i[1]).normalized())
func build(only:=[])->void:
	var d=JSON.parse_string(FileAccess.get_file_as_string(DIR+"street.json"))
	var trim=mat("trim","trim",{"wood":image("wood"),"rock":image("stone")});var soft=mat("soft","soft");var thin=mat("thin","soft",{"through":.5});var cloth=mat("cloth","curtain",{"through":0.,"fill":.40,"gathered":1.,"vent":0.})
	for h in d["房子"]:
		var id=str(int(h["编号"]));var o=h["门面正中"]
		if not only.is_empty() and not id in only:continue
		var n=Node3D.new();n.name="shop_"+id;add_child(n);n.transform=Transform3D(frame(h["往右"],h["往屋里"]),Vector3(o[0],h["地板海拔"],o[1]))
		put(n,id+"_front",trim);put(n,id+"_back",soft)
		hanging.hem(put(n,id+"_awning",mat("hem","soft",{"through":.5,"edging":true})))
		var L=PackedVector3Array();var lm=h["吊灯"]
		for q in 4:L.append(Vector3(lm[q][0],-lm[q][2],lm[q][1]) if q<lm.size() else Vector3.ZERO)   # 着色器里用 (右, 往里, 上)
		put(n,id+"_goods",mat("in"+id,"inside",{"lamps":L,"nl":lm.size()}),FAR_GOODS);put(n,id+"_leaves",mat("leaf"+id,"inside",{"lamps":L,"nl":lm.size(),"through":.55}),FAR_GOODS)
		preload("res://town/station_rooms.gd").fit(n,id)
		put(n,id+"_glass",mat("glass","glass"))
		var leaf=preload("res://town/station/panel.gd").new()
		leaf.setup(h["门"])
		n.add_child(leaf)
		put(leaf,id+"_door",trim)
		put(leaf,id+"_doorglass",mat("glass","glass"))
		doors[id]=leaf
		panels.append(leaf)
		var wall=n.get_node(id+"_front")
		var face=hanging.facade(wall,id,shared)
		face.backface_collision=true
		barrier(wall,face,0.)
		profiles.attach(wall,id,shared)
		# Carry the sill through the bevel to the threshold of the apron.
		var slab:=BoxShape3D.new()
		slab.size=Vector3(1.17,.17,.47)
		var support=barrier(n,slab,-.06)
		support.position=Vector3(panels.back().centre,0.,-.085)
		var s=put(n,id+"_steam",mat("steam","steam"),40.)
		if s:s.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var window_index:=0
		for w in h["楼上的窗"]:
			var at=Transform3D(Basis(),Vector3(w["x"],w["y"],0));put(n,"window_dark",mat("dark","dark"),0.,at)
			curtains.install(put(n,"window_curtain",cloth,0.,at),id+"/"+str(window_index),shared)
			window_index+=1
			if w["花箱"]:put(n,"window_leaves",soft,FAR_FLOWERS,at);put(n,"window_flowers",thin,FAR_FLOWERS,at)
	for p in d["人行道"]:
		var n=Node3D.new();n.name="paving_"+p["名"];add_child(n);n.transform=Transform3D(frame(p["往右"],p["往屋里"]),Vector3(p["原点"][0],p["原点"][1],p["原点"][2]))
		var bent=mesh("pavingfar_"+p["名"])!=null   # 第二段沿着弯的路边石，墙脚的暗已经在顶点上
		var stone=mat("pit","stone",{"wall_on":0.}) if bent else mat("stone","stone")
		var near=put(n,"paving_"+p["名"],stone);put(n,"joint_"+p["名"],stone)
		if bent:   # 远处换成平的石板，三角只有五十分之一。两边多叠一米，不留空
			var quality=get_node("/root/Quality")
			quality.distance(near,"scenery",0.,FAR_PAVING+1.)
			quality.distance(put(n,"pavingfar_"+p["名"],stone),"scenery",FAR_PAVING,0.)
	spill(d["房子"])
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
			preload("res://town/station/canopy.gd").install(self,q,"tree%d_%s"%[int(t["模型"]),k])
		put(n,"tree_pit",pit)
		var stem:=CylinderShape3D.new()
		stem.radius=.15*float(t["大小"])
		stem.height=2.1
		barrier(n,stem,1.05)
# 店里和门口挡人的东西：street.json 里量好的盒子 [中心 x, y, z, 宽, 高, 深]，在每间店自己的坐标里
func solid(layer:=1)->void:
	var d=JSON.parse_string(FileAccess.get_file_as_string(DIR+"street.json"))
	for h in d["房子"]:
		var id=str(int(h["编号"]));var o=h["门面正中"];var b=StaticBody3D.new();b.name="solid_"+id;b.collision_layer=layer;add_child(b)
		b.transform=Transform3D(frame(h["往右"],h["往屋里"]),Vector3(o[0],h["地板海拔"],o[1]))
		if doors.has(id):doors[id].install_shape(h["门"])
		for q in preload("res://town/station_rooms.gd").boxes(h):
			var c=CollisionShape3D.new();var s=BoxShape3D.new();s.size=Vector3(q[3],q[4],q[5]);c.shape=s;c.position=Vector3(q[0],q[1],q[2]);b.add_child(c)


# 店里的光照到门前的石板上：开场算好一张从上往下看的小图，石板的着色器读一次，不另外点灯
const SPILL_CELL=.25
func spill(rows:Array)->void:
	var area:=Rect2(rows[0]["门面正中"][0],rows[0]["门面正中"][1],0.,0.)
	for h in rows:area=area.expand(Vector2(h["门面正中"][0],h["门面正中"][1]))
	area=area.grow(9.)
	var size:=Vector2i(area.size/SPILL_CELL)
	var im:=Image.create_empty(size.x,size.y,false,Image.FORMAT_L8)
	for h in rows:
		var pane=mesh(str(int(h["编号"]))+"_glass")
		var half:float=pane.get_aabb().size.x*.5 if pane else 2.2
		var o:=Vector2(h["门面正中"][0],h["门面正中"][1])
		var r:=Vector2(h["往右"][0],h["往右"][1]).normalized();var away:=-Vector2(h["往屋里"][0],h["往屋里"][1]).normalized()
		var box:=Rect2(o,Vector2.ZERO).grow(8.)
		for i in range(maxi(0,int((box.position.x-area.position.x)/SPILL_CELL)),mini(size.x,int((box.end.x-area.position.x)/SPILL_CELL))):
			for j in range(maxi(0,int((box.position.y-area.position.y)/SPILL_CELL)),mini(size.y,int((box.end.y-area.position.y)/SPILL_CELL))):
				var d:=area.position+(Vector2(i,j)+Vector2(.5,.5))*SPILL_CELL-o
				var z:=d.dot(away)
				if z<-.3 or z>4.6:continue
				z=maxf(z,0.)
				var k:=(1.-smoothstep(half*.6,half+.4+z*.4,absf(d.dot(r))))/(1.+z*z*.5)*(1.-smoothstep(2.6,4.6,z))
				if k>0.:im.set_pixel(i,j,Color.from_hsv(0.,0.,minf(1.,im.get_pixel(i,j).r+k)))
	var tex:=ImageTexture.create_from_image(im)
	for key in ["stone","pit"]:
		if shared.has(key):
			shared[key].set_shader_parameter("spill",tex);shared[key].set_shader_parameter("spill_area",Vector4(area.position.x,area.position.y,area.size.x,area.size.y))

func door(id:String, much:float) -> void:
	if not doors.has(id):return
	var leaf=doors[id]
	leaf.hold=0.
	leaf.resting=clampf(much,0.,1.)
	leaf.set_open(leaf.resting)

func set_trading(serving:bool, raining:=false) -> void:
	for key in ["stone","pit"]:
		if shared.has(key):shared[key].set_shader_parameter("serving",1. if serving else .7)
	for leaf in panels:
		var shop=leaf.get_parent()
		var covered:bool=shop.has_node(str(shop.name).trim_prefix("shop_")+"_awning")
		leaf.trading=serving
		leaf.resting=leaf.business_angle if serving and (not raining or covered) else 0.

func barrier(parent:Node3D,volume:Shape3D,y:float):
	var wall:=StaticBody3D.new()
	wall.collision_layer=8
	wall.collision_mask=0
	var solid_shape:=CollisionShape3D.new()
	solid_shape.shape=volume
	solid_shape.position.y=y
	wall.add_child(solid_shape)
	parent.add_child(wall)
	return wall

func _process(delta):
	update_daylight()
	var camera=get_viewport().get_camera_3d()
	if camera:
		profiles.tick(camera.global_position,get_node("/root/Quality"),delta)
		for panel in panels:panel.approach(camera.global_position,delta)

# 天色：门面、人行道、街树的暗部亮度照场景自己的太阳、月亮和环境光走。数字没有变就不重算
const NOON_AIR=Vector3(.188,.267,.657)     # 下午两点的环境光（线性颜色 × 强度）
const NOON_SUN=2.55                        # 下午两点的太阳亮度
var suns=[]
var seen:=Vector3(-1,-1,-1)
var seen_sun:=-1.
static func bright(c:Color,e:float)->Vector3:
	var l=c.srgb_to_linear();return Vector3(l.r,l.g,l.b)*e
func update_daylight()->void:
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

func curtain(id:String, index:int, opened:bool)->bool:
	return curtains.request(id+"/"+str(index),"gathered",1. if opened else 0.)

func window_open(id:String, index:int, opened:bool)->bool:
	return curtains.request(id+"/"+str(index),"vent",1. if opened else 0.)

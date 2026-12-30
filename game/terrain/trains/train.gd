extends Node3D
# 眠风的两列旅行火车。TravelTrain.make(2) 白天那列四节，make(1) 过夜那列六节
# 车头朝 -X，原点在第一节的正中、轨面上。车里地板在轨面上 1.12 米。第二列 +Z 那边朝海
const DIR:="res://terrain/trains/"
const FLOOR:=1.12
const PITCH:=20.0
const NAMES:={1:6,2:4}
const WARM:=["glow","glows","lamp","paper"]
const CLOTH:=["cream","linA","sheet","sea","linen","plas","nkA","nkB","sun","coral","rope","边","carpet","rug","tat","壁","壁2","纸"]
const VELVET:=["velT","velP","velG","curt","teal"]
const WOOD:=["wal","walz","waly","ash","ashz","ashy","floor","rat","ratd","dk"]
const STONE:=["marb","ivory","tile","milk","cel","clay","wht","terr","black","lac","水"]
const DAY:={"sky":Color(.84,.89,.96),"ground":Color(.72,.67,.60),"lamp":.20,"lo":Color(.72,.86,.95),"hi":Color(.28,.52,.82),"cloud":Color(.97,.98,1.),"land":Color(.36,.46,.36),"fill":1.}
const NIGHT:={"sky":Color(.20,.24,.42),"ground":Color(.14,.14,.24),"lamp":1.,"lo":Color(.24,.26,.46),"hi":Color(.08,.10,.24),"cloud":Color(.30,.32,.50),"land":Color(.06,.08,.12),"fill":.5}
const DUSK:={"sky":Color(.66,.54,.70),"ground":Color(.58,.44,.46),"lo":Color(.98,.66,.58),"hi":Color(.50,.38,.66),"cloud":Color(1.,.80,.76),"land":Color(.26,.20,.30)}   # 太阳刚下山，粉紫色的天
var kind:=2
var coaches:=[]
var skin:Array[ShaderMaterial]=[]
var glass:Array[ShaderMaterial]=[]
var rooms:Array[ShaderMaterial]=[]
var wheels:=[]
static var ready_globals:=false
static func _globals():
	if ready_globals:return
	ready_globals=true
	if not ProjectSettings.has_setting("shader_globals/train_lamp"):RenderingServer.global_shader_parameter_add("train_lamp",RenderingServer.GLOBAL_VAR_TYPE_FLOAT,.25)
	if not ProjectSettings.has_setting("shader_globals/train_wind"):RenderingServer.global_shader_parameter_add("train_wind",RenderingServer.GLOBAL_VAR_TYPE_VEC4,Vector4(1.,0.,.4,.02))
static func make(which:int,detail:="近")->Node3D:
	_globals()
	var t=load("res://terrain/trains/train.gd").new();t.kind=which;t.name="旅行火车_%d"%which
	for i in NAMES[which]:t._coach(i,detail)
	t.hour(14.)
	return t
func _coach(i:int,detail:String):
	var c:=Node3D.new();c.name="第%d节"%(i+1);add_child(c);c.position=Vector3(i*PITCH,FLOOR,0.);coaches.append(c)
	if skin.is_empty():
		for q in 3:
			var m:=ShaderMaterial.new();m.shader=load(DIR+("body" if q==0 else "glass")+".gdshader")
			if q==0:skin.append(m)
			else:
				glass.append(m);m.render_priority=2
				m.set_shader_parameter("tint_a",(.10 if kind==1 else .10) if q==1 else (.14 if kind==1 else .22))
				if kind==1:m.set_shader_parameter("base_a",.06);m.set_shader_parameter("band_a",.07);m.set_shader_parameter("fres",.42)
				m.set_shader_parameter("tint",Color(.20,.26,.28) if kind==1 else Color(.36,.54,.58))
	# 车底下的影子：贴着道砟的一片，边上慢慢淡掉
	var q:=MeshInstance3D.new();q.name="车底影子";var pm:=PlaneMesh.new();pm.size=Vector2(20.6,3.7);q.mesh=pm;q.position.y=-FLOOR-.09;q.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sm:=ShaderMaterial.new();sm.shader=load(DIR+"shadow.gdshader");q.material_override=sm;c.add_child(q)
	_doors(i)
	if detail!="":
		var l:=["近","中","远"].find(detail);show_part(i,"w",mini(l,1) if l<2 else 1,load(file("w",i,1 if l==2 else 0)));show_part(i,"n",l,load(file("n",i,l)))
# w = 外壳（0 近 1 远），n = 里面（0 近 1 中 2 远）
func file(what:String,i:int,level:int)->String:return DIR+"%s%d%d_%d.scn"%[what,kind,i+1,level]
func show_part(i:int,what:String,_level:int,scene:PackedScene):
	var n:=scene.instantiate();var c:Node3D=coaches[i];var name_:="外形" if what=="w" else "里面"
	var old:=c.get_node_or_null(name_)
	if old:c.remove_child(old);old.queue_free()
	n.name=name_
	if what=="n":_dress(n)
	else:
		for m in n.find_children("*","MeshInstance3D",true,false):
			var k:=str(m.name)
			m.material_override=glass[1] if k.begins_with("玻璃头") else glass[0] if k.begins_with("玻璃") else skin[0]
			if k.begins_with("玻璃"):m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	c.add_child(n)
	for d in doors:
		if d.coach==i:_place(d)
	if what=="n" and rooms.size()!=_lit:_lit=rooms.size();hour(now)
	wheels=find_children("动_轮*","MeshInstance3D",true,false)
var _made:={}
var _lit:=0
func _dress(root:Node):
	var light:=kind==2
	for m in root.find_children("*","MeshInstance3D",true,false):
		var soft:=1. if m.name.begins_with("动_窗帘") or m.name.begins_with("动_叶子") else 0.
		for i in m.mesh.get_surface_count():
			var o=m.mesh.surface_get_material(i) as StandardMaterial3D
			if o==null:continue
			var n:String=o.resource_name.trim_prefix("p_").get_slice(".",0);var key:=n+str(soft)
			if not _made.has(key):
				if n in ["glass","gls"]:
					var g:=StandardMaterial3D.new();g.albedo_color=Color(.92,.97,.98,.05 if n=="glass" else .22);g.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;g.roughness=.05;g.metallic_specular=.2;g.cull_mode=BaseMaterial3D.CULL_DISABLED;g.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;_made[key]=g
				else:
					var k:=1 if o.metallic>.5 else 7 if n in WARM else 2 if n in CLOTH else 3 if n in VELVET else 4 if n in WOOD else 5 if n in STONE else 6 if n.begins_with("leaf") or n.begins_with("petal") else 8 if n=="sheer" else 9 if n.begins_with("bk") else 10 if n=="wov" else 0
					var s:=ShaderMaterial.new();s.shader=load("res://terrain/trains/cloth.gdshader" if k==8 else "res://terrain/trains/room.gdshader")
					for p in [["base",o.albedo_color if k!=8 else Color(.93,.90,.84)],["kind",k],["sway",soft],["axis",1 if n in ["walz","ashz"] else 2 if n in ["waly","ashy"] else 0],["deep",1.6 if light else 1.15],["grain",.07 if light else .2],["shade",Color(.80,.72,.70) if light else Color(.67,.58,.68)]]:s.set_shader_parameter(p[0],p[1])
					if o.has_meta("tex"):s.set_shader_parameter("tex",load(DIR+str(o.get_meta("tex"))));s.set_shader_parameter("has_tex",true)
					_made[key]=s;rooms.append(s)
			m.set_surface_override_material(i,_made[key])
# —— 门。out 往外推多少，slide 往旁边滑多少，都是这一节车自己的方向
# 外门：先推出来 7 厘米，再沿车身滑开，踏板从地板里伸出来盖住和月台的缝
var doors:=[]
var platform:=0          # 哪一边是月台：-1 是 -Z，1 是 +Z，0 不开外门
func _doors(i:int):
	var last:int=NAMES[kind]-1
	for q in [-1,1]:
		if (i==0 and q<0) or (i==last and q>0):continue
		var x:float=q*(9. if kind==1 else 9.15)
		for z in [-1,1]:
			if kind==2 and z>0:continue
			var t:="%d%d"%[int(q>0),int(z<0)]
			_door({"coach":i,"in":"外形","names":["动_门_"+t,"玻璃门_"+t],"plate":"动_踏板_"+t,"at":Vector3(x,0,z*1.77),"size":Vector3(.9,2.1,.06),"out":Vector3(0,0,z*.07),"slide":Vector3(-q*.93,0,0),"far":Vector2(3.6,4.6),"side":z})
	if kind==2:
		for q in [-1,1]:
			if i==0 and q<0:continue
			_door({"coach":i,"in":"里面","names":["动_端门_%d"%int(q>0)],"at":Vector3(7.30 if i==last and q>0 else q*8.715,0,-1.02 if i==1 else 0.),"size":Vector3(.05,2.05,1.04),"out":Vector3.ZERO,"slide":Vector3(0,0,1.02),"far":Vector2(1.7,2.3)})
		if i==0:_door({"coach":i,"in":"里面","names":["动_洗手间门_7.3_1.0"],"at":Vector3(7.28,0,-.985),"size":Vector3(.72,2.,.04),"out":Vector3.ZERO,"slide":Vector3(.70,0,0),"far":Vector2(1.2,1.7)})
	elif i in [3,4]:
		for x in [["-5.8","-6.4",-5.77,-6.415],["-0.3","-0.9",-.29,-.935],["5.2","4.5",5.19,4.545]]:
			_door({"coach":i,"in":"里面","names":["动_房门_%s_-0.4"%x[0]],"at":Vector3(x[2],0,.42),"size":Vector3(.84,2.05,.04),"out":Vector3.ZERO,"slide":Vector3(.82,0,0),"far":Vector2(1.25,1.8)})
			_door({"coach":i,"in":"里面","names":["动_浴室门_%s_0.1"%x[1]],"at":Vector3(x[3],0,-.10),"size":Vector3(.03,1.96,.68),"out":Vector3.ZERO,"slide":Vector3(0,0,-.66),"far":Vector2(1.1,1.6)})
	elif i==5:_door({"coach":i,"in":"里面","names":["动_洗手间门_-7.4_0.6"],"at":Vector3(-7.36,0,-.555),"size":Vector3(.72,2.,.03),"out":Vector3.ZERO,"slide":Vector3(-.70,0,0),"far":Vector2(1.2,1.7)})
func _door(d:Dictionary):
	d.t=0.;d.want=false;d.body=StaticBody3D.new();d.body.collision_layer=8;d.body.collision_mask=0
	var cs:=CollisionShape3D.new();var bx:=BoxShape3D.new();bx.size=d.size;cs.shape=bx;cs.position=Vector3(0,d.size.y*.5,0);d.body.add_child(cs);coaches[d.coach].add_child(d.body)
	if d.has("plate"):
		d.step=StaticBody3D.new();d.step.collision_mask=0;var c2:=CollisionShape3D.new();var b2:=BoxShape3D.new();b2.size=Vector3(.9,.03,.62);c2.shape=b2;d.step.add_child(c2);d.step.position=Vector3(d.at.x,-.03,d.side*1.70);coaches[d.coach].add_child(d.step)
	doors.append(d);_place(d)
func _place(d:Dictionary):
	var push:float=smoothstep(0.,.24,d.t);var go:float=smoothstep(.20,1.,d.t) if d.out!=Vector3.ZERO else smoothstep(0.,1.,d.t)
	var move:Vector3=d.out*push+d.slide*go;d.body.position=d.at+move
	var root:=coaches[d.coach].get_node_or_null(d.in) as Node
	if root:
		for n in d.names:
			var m=root.get_node_or_null(n)
			if m:
				if not m.has_meta("rest"):m.set_meta("rest",m.position)
				m.position=m.get_meta("rest")+move
	if d.has("plate"):
		d.step.collision_layer=8 if d.t>.25 else 0
		var p=root.get_node_or_null(d.plate) if root else null
		if p:p.position.z=d.side*.385*smoothstep(0.,.45,d.t)
# 人在哪里：走近就开，走开就关。一扇门大概一秒半
func doors_near(eye:Vector3,dt:float):
	for d in doors:
		var c:Node3D=coaches[d.coach]
		var p:Vector3=c.global_transform.affine_inverse()*eye-d.at
		var far:=Vector2(p.x,p.z).length();var ok:bool=absf(p.y-1.2)<2.4 and (not d.has("side") or d.side==platform)
		d.want=ok and far<(d.far.y if d.want else d.far.x)
		var to:=1. if d.want else 0.
		if d.t!=to:d.t=move_toward(d.t,to,dt/(1.6 if d.has("side") else .8));_place(d)
# 人走近了才放进墙和家具的挡
func solid(i:int,on:bool):
	var c:Node3D=coaches[i];var old:=c.get_node_or_null("挡住")
	if on==(old!=null):return
	if not on:old.queue_free();old.name="旧";return
	var path:=DIR+"c%d%d.res"%[kind,i+1]
	if ResourceLoader.load_threaded_get_status(path)==ResourceLoader.THREAD_LOAD_INVALID_RESOURCE and not ResourceLoader.has_cached(path):ResourceLoader.load_threaded_request(path);return
	if ResourceLoader.load_threaded_get_status(path)==ResourceLoader.THREAD_LOAD_IN_PROGRESS:return
	var body:=StaticBody3D.new();body.name="挡住";body.collision_layer=8;body.collision_mask=0;var cs:=CollisionShape3D.new();cs.shape=ResourceLoader.load_threaded_get(path) if not ResourceLoader.has_cached(path) else load(path);body.add_child(cs);c.add_child(body)
# 时间：白天和夜里之间慢慢换
var now:=14.
func hour(h:float):
	now=h
	var d:=smoothstep(5.2,7.2,h)*(1.-smoothstep(17.8,19.4,h))
	var a:=func(k):return NIGHT[k].lerp(DAY[k],d) if NIGHT[k] is Color else lerpf(NIGHT[k],DAY[k],d)
	var g:=.9*maxf(smoothstep(17.3,18.2,h)*(1.-smoothstep(18.7,19.8,h)),smoothstep(4.6,5.3,h)*(1.-smoothstep(5.9,6.8,h)))
	var o:=func(k):return a.call(k).lerp(DUSK[k],g)     # 外面用的颜色，多一段黄昏
	skin[0].set_shader_parameter("sky",o.call("sky"));skin[0].set_shader_parameter("ground",o.call("ground"));skin[0].set_shader_parameter("lamps",Vector4(1.4-d,1.2-d,1.1-d,1.35-d*.45))
	for q in glass:
		for p in [["sky_lo","lo"],["sky_hi","hi"],["cloud","cloud"],["land","land"]]:q.set_shader_parameter(p[0],o.call(p[1]))
	for r in rooms:
		r.set_shader_parameter("sky",a.call("sky"));r.set_shader_parameter("ground",a.call("ground"));r.set_shader_parameter("fill",(.60 if kind==2 else .56)*a.call("fill"))
	var on:=1.-smoothstep(5.8,7.2,h)*(1.-smoothstep(16.6,17.9,h))   # 车里的灯比天黑早一点亮
	RenderingServer.global_shader_parameter_set("train_lamp",lerpf(DAY.lamp,1.25,on))
# 停在铁轨上：line 是轨面中线的点（跟火车同一个坐标），front 是第一节的正中离线头多少米，车头朝线头那边
# 每一节只看自己两个转向架下面的铁轨，所以上坡、转弯都贴着轨道
func on_track(line:PackedVector3Array,front:float):
	var at:=func(s:float)->Vector3:
		if s<=0.:return line[0]+(line[0]-line[1]).normalized()*-s
		for i in line.size()-1:
			var d:=line[i].distance_to(line[i+1])
			if s<=d:return line[i].lerp(line[i+1],s/d)
			s-=d
		return line[-1]+(line[-1]-line[-2]).normalized()*s
	transform=Transform3D.IDENTITY
	for i in coaches.size():
		var a:Vector3=at.call(front+i*PITCH-6.75);var b:Vector3=at.call(front+i*PITCH+6.75)
		var x:=(b-a).normalized();var z:=x.cross(Vector3.UP).normalized();var y:=z.cross(x)
		coaches[i].transform=Transform3D(Basis(x,y,z),(a+b)*.5+y*FLOOR)
# 走了多少米，轮子跟着转（半径 0.43）
func roll(metres:float):
	for w in wheels:w.rotation.z=metres/.43

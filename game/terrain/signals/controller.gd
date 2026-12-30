extends Node3D
## #740 f8a58fa9. Initial traffic directions differ by district.
## Keep that initial phase, including stand-alone pedestrian heads. All
## instances share the same elapsed time, even while a district is unloaded.
const Faces=preload("res://terrain/signals/faces.gd")
const DATA:="res://terrain/places/signal_moves.json"
const CHANGE:=.6
const HALF:=18.
# A 40 m offset crossing the 8192 m grid boundary can round up by 0.49 mm.
const NEAR:=40.
const POSITION_EPS:=.0005
var library:=preload("res://terrain/signals/library.gd").new()
var textures:={}
var sites:Array
var positions:=PackedVector3Array()
var banks:={}
var visible_posts:={}
var override_time:=-1.
var elapsed:=3.
var frame:=0
var quality
var contacts:Array[StaticBody3D]=[]

func _ready():
	name="Signals"
	quality=get_node("/root/Quality")
	sites=JSON.parse_string(FileAccess.get_file_as_string(DATA)).sites
	for row in sites:
		positions.append(Vector3(row[0],row[1],row[2]))
		install_contact(row,positions[-1])

# Dimensions measured from the source GLBs, in metres. Keep both the plinth
# and the shaft in the physics world across visibility/mesh transitions.
const EMBED:=.05
const FOOT:={
	"星川":Vector3(.210,.032,.270), "白鹤城":Vector3(.290,.28,.290),
	"剧场街":Vector3(.27375,.14,0.), "云端城市":Vector3(.34729,.142,0.),
	"沙漠绿洲":Vector3(.37511,.145,0.),
	"小叶镇":Vector3(.316,.13,0.), "枫林城":Vector3(.270,.18,.270),
	"灯河港":Vector3(.42,.09,0.)
}
const SHAFT:={"星川":.049,"白鹤城":.045,"剧场街":.074,"云端城市":.068,"沙漠绿洲":.132,
	"小叶镇":.065, "枫林城":.081, "灯河港":.074}

const COLLARS:={
	"小叶镇":[Vector2(.30,.098)],
	"枫林城":[Vector2(.37,.102)],
	"灯河港":[Vector2(.22,.172),Vector2(.5,.133),Vector2(.7,.101)]
}

func install_contact(site:Array,origin:Vector3):
	var place:=str(site[4]).get_slice("_",0)
	var size:Vector3=FOOT[place]
	var body:=StaticBody3D.new()
	body.position=origin
	body.rotation.y=site[3]
	body.collision_layer=16
	body.collision_mask=0
	var foot:=CollisionShape3D.new()
	foot.position=Vector3(0.,(size.y-EMBED)*.5,-.045 if place=="星川" else 0.)
	if size.z==0.:
		var cylinder:=CylinderShape3D.new()
		cylinder.radius=size.x*.5
		cylinder.height=size.y+EMBED
		foot.shape=cylinder
	else:
		var plate:=BoxShape3D.new()
		plate.size=size+Vector3.UP*EMBED
		foot.shape=plate
	body.add_child(foot)
	# The tapered base above the plinth is substantially wider than the
	# staff on the new designs. Follow its lower rings without inflating
	# the walking collision all the way up to the pedestrian signal.
	var low:=size.y
	if COLLARS.has(place):
		for band:Vector2 in COLLARS[place]:
			var ring:=CollisionShape3D.new()
			var hoop:=CylinderShape3D.new()
			hoop.radius=band.y
			hoop.height=band.x-low
			ring.position.y=(band.x+low)*.5
			ring.shape=hoop
			body.add_child(ring)
			low=band.x
	var shaft:=CollisionShape3D.new()
	var pillar:=CylinderShape3D.new()
	pillar.radius=SHAFT[place]
	pillar.height=2.-low
	shaft.position=Vector3(0.,1.+low*.5,foot.position.z)
	shaft.shape=pillar
	body.add_child(shaft)
	add_child(body)
	contacts.append(body)

# At 14 s both crossing directions stop admitting walkers. At 17 s the
# outgoing traffic turns red. Nobody starts on the next axis before 18 s.
static func phase(t:float,east_west:bool)->Array:
	var s:=fposmod(t+(0. if east_west else HALF),2.*HALF)
	var left:=lerpf(.80,.34,maxf(0.,s-17.)/19.)
	if s<14.:return ["车绿","清场",minf(1.,s/CHANGE),lerpf(.80,.34,s/14.)]
	if s<17.:return ["车黄","车绿",minf(1.,(s-14.)/CHANGE),lerpf(.80,.34,(s-14.)/3.)]
	if s<18.:return ["清场","车黄",minf(1.,(s-17.)/CHANGE),left]
	if s<32.:return ["人行","清场",minf(1.,(s-18.)/CHANGE),left]
	return ["清场","人行",minf(1.,(s-32.)/CHANGE),left]

# Little Leaf's baked east/west traffic was initially red. Use the same
# local clock for combined and stand-alone heads throughout that district.
static func local_phase(t:float,bank:Faces)->Array:
	return phase(t+HALF if bank.place=="小叶镇" else t,bank.east_west)

func _process(delta:float):
	elapsed+=delta
	var cam:=get_viewport().get_camera_3d()
	if cam==null:return
	var sky=get_parent().get_parent().get("sky")
	if sky==null:return
	update(cam.global_position,sky.day,elapsed if override_time<0. else override_time)

func mount(index:int,far:bool)->Dictionary:
	var site:Array=sites[index]
	var style:String=site[4]
	var axis:=absf(sin(site[3]))>absf(cos(site[3]))
	var key:=style+("/ew" if axis else "/ns")
	if not banks.has(key):
		banks[key]=Faces.new(style,axis,textures)
	var bank:Faces=banks[key]
	var pole:=MeshInstance3D.new()
	pole.name="Post%d"%(index+1)
	pole.position=positions[index]
	pole.rotation.y=site[3]
	pole.mesh=library.mesh(style,far)
	pole.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if far else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for j in pole.mesh.get_surface_count():
		pole.set_surface_override_material(j,bank.surface(pole.mesh.surface_get_name(j)))
	var halos:=[]
	var light:OmniLight3D
	if not bank.solo:
		for offset in ([Vector3.ZERO,Vector3(3.98,2.48,-.03)] if style.ends_with("_横臂") else [Vector3.ZERO]):
			var halo:=MeshInstance3D.new()
			halo.mesh=QuadMesh.new()
			halo.material_override=bank.halo
			halo.custom_aabb=AABB(-Vector3.ONE*2.,Vector3.ONE*4.)
			halo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			pole.add_child(halo)
			halos.append([halo,offset])
		if not far:
			light=OmniLight3D.new()
			light.visible=false
			light.light_specular=0.
			light.omni_range=3.5
			pole.add_child(light)
			quality.lamp(light,false)
	add_child(pole)
	var post:={"node":pole,"bank":bank,"halos":halos,"light":light,"far":far}
	visible_posts[index]=post
	return post

func update(eye:Vector3,day:float,t:float):
	frame+=1
	var reach:float=quality.reach("scenery",preload("res://terrain/stream_quality.gd").HOUSE_DETAIL)
	var night:float=(1.-smoothstep(.08,.65,day))*quality.amount("lamps")
	for i in positions.size():
		var d2:=eye.distance_squared_to(positions[i])
		if d2>reach*reach and not visible_posts.has(i):continue
		var far:=d2>(NEAR+POSITION_EPS)*(NEAR+POSITION_EPS)
		var post:Dictionary=visible_posts.get(i,{})
		if not post.is_empty() and (post.far!=far or d2>reach*reach):
			post.node.free()
			visible_posts.erase(i)
			post={}
		if d2>reach*reach:continue
		if post.is_empty():post=mount(i,far)
		var bank:Faces=post.bank
		if bank.seen!=frame or bank.daylight<0.:
			var p:=local_phase(t,bank)
			bank.pose(p[0],p[1],p[2],t,p[3],day)
			bank.seen=frame
		for halo in post.halos:
			halo[0].position=bank.bulb+halo[1]
		if post.light:
			var light:OmniLight3D=post.light
			light.visible=night>0.
			if light.visible:
				light.position=bank.bulb+Vector3(0.,0.,.12)
				light.light_color=bank.tint
				light.light_energy=.22*bank.power*night

extends Node3D
# One 26 m through-car in each surveyed shaft. Stations and lobby share
# the parent building's local frame: +x to the right and -z into the site.
const RISE := 26.
const CENTERS := [27.75,32.23]
const TRAVEL := 6.2
const V := 15.505
var frame:Node3D
var metal:StandardMaterial3D
var glass:StandardMaterial3D
var gold:StandardMaterial3D
var liner:StandardMaterial3D
var light:StandardMaterial3D
var gates: Array=[]
var tread:Node3D
var station:=0
var demand:=0
var progress:=0.
var aperture:=1.
var cooldown:=false
var aboard:=false
var y0:=0.
var hold:=0.

static func patch(key:String, out:=false):
	var f=FileAccess.open("res://terrain/places/star_lift.bin",FileAccess.READ)
	var spans=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var record=spans[key]
	f.seek(f.get_position()+int(record[0]))
	var size=f.get_32()
	var raw=f.get_buffer(f.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	if not out:return raw
	var n=int(record[1])*36
	return [raw.slice(0,n),raw.slice(n,2*n),raw.slice(2*n)]

static func stations(house:Node3D):
	var script=load("res://terrain/places/star_lift.gd")
	for u in CENTERS:
		var cab=script.new()
		cab.position=Vector3(u,0.,-V)
		house.add_child(cab)

func paint(color:String, metallic:=0.):
	var p=StandardMaterial3D.new()
	p.albedo_color=Color(color)
	p.metallic=metallic
	p.roughness=.46
	return p

func _ready():
	add_to_group("station_cars")
	metal=paint("2f454b",.28)
	gold=paint("c9995e",.41)
	liner=paint("9b6950")
	glass=paint("96c7d65c")
	glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	glass.cull_mode=BaseMaterial3D.CULL_DISABLED
	light=paint("ffebc8")
	light.emission_enabled=true
	light.emission=Color("ffe2a3")
	light.emission_energy_multiplier=.95
	frame=Node3D.new()
	add_child(frame)
	block(frame,Vector3(0,-.059,0),Vector3(2.,.15,2.71),liner,true)
	block(frame,Vector3(0,2.389,0),Vector3(2.,.13,2.71),metal)
	block(frame,Vector3(0,2.31,0),Vector3(1.77,.03,2.3),light)
	for side in [-1.,1.]:
		block(frame,Vector3(side*.97,1.2,0),Vector3(.035,2.4,2.7),glass,true)
		block(frame,Vector3(side*.86,1.,0),Vector3(.045,.044,2.56),gold)
		block(frame,Vector3(side*.965,.184,0),Vector3(.05,.32,2.7),liner)
		block(self,Vector3(side*1.105,14.,0),Vector3(.047,28.,2.9),glass,true)
		for way in [-1.,1.]:
			block(frame,Vector3(side*.942,1.172,way*1.275),Vector3(.094,2.34,.091),metal)
			block(self,Vector3(side*1.11,14.,way*1.423),Vector3(.085,28.,.085),gold)
	# Glass enclosures and fixed landings protect the opening between decks.
	block(self,Vector3(0,15.49,1.497),Vector3(2.19,26.25,.048),glass,true)
	block(self,Vector3(0,12.985,-1.497),Vector3(2.19,26.00,.048),glass,true)
	block(self,Vector3(0,25.917,-1.956),Vector3(1.78,.17,1.16),metal,true)
	# The car has a 21 mm expansion gap at the upper landing. A bridge
	# strip slides out across it together with the landing doors.
	tread=Node3D.new()
	add_child(tread)
	block(tread,Vector3(0,26.006,0),Vector3(1.78,.006,.116),gold,true)
	for level in 2:
		var sill = Vector3(0,level*RISE,2.91 if level==0 else -2.989)
		# Slim glazed transom and brass reveals outline each surveyed entrance.
		var width = 1.015 if level==0 else .9
		for sign_x in [-1.,1.]:
			block(self,sill+Vector3(sign_x*width,1.2,0),Vector3(.107,2.4,.113),metal)
			block(self,sill+Vector3(sign_x*(width-.052),1.2,0),Vector3(.021,2.4,.13),gold)
		block(self,sill+Vector3(0,2.394,0),Vector3(width*2+.11,.164,.14),metal)
		block(self,sill+Vector3(0,2.39,0),Vector3(.64,.056,.156),light)
		var v=1.394 if level==0 else -1.394
		for side in [-1.,1.]:
			var gate=Node3D.new()
			gate.position=Vector3(side*.54,level*RISE,v)
			add_child(gate)
			gates.append(gate)
			block(gate,Vector3(0,1.175,0),Vector3(1.08,2.35,.046),glass,true)
			block(gate,Vector3(0,.224,0),Vector3(1.08,.432,.05),metal)
			block(gate,Vector3(-side*.52,1.18,0),Vector3(.04,2.36,.062),gold)
			block(gate,Vector3(0,1.39,0),Vector3(1.08,.03,.055),gold)
	display()

func block(parent:Node3D,p:Vector3,d:Vector3,color:Material,solid:=false):
	var node=MeshInstance3D.new()
	var m=BoxMesh.new()
	m.size=d
	node.mesh=m
	node.material_override=color
	node.position=p
	parent.add_child(node)
	if solid:
		var body=StaticBody3D.new()
		var col=CollisionShape3D.new()
		col.shape=BoxShape3D.new()
		col.shape.size=d
		node.add_child(body)
		body.add_child(col)

func display():
	tread.position.z=-1.463+(.102*aperture if station==1 else 0.)
	for i in 4:
		var dist=.54
		if i>>1==station:
			dist+=1.08*smoothstep(0.,1.,aperture)
		gates[i].position.x=dist*(-1. if i%2==0 else 1.)

func ride(walk,dt:float)->bool:
	var p=to_local(walk.foot)
	if absf(p.x)>1.8 or absf(p.z)>5.:
		cooldown=false
		aboard=false
		return false
	var floor_id=1 if p.y>13. else 0
	if not aboard and absf(p.y-floor_id*RISE)>.25:return false
	if cooldown and absf(p.z)>1.83:cooldown=false
	if demand==station:
		aperture=minf(1.,aperture+dt*1.7)
		display()
		if aperture<1.:return aboard
		if not aboard:
			if floor_id!=station:
				demand=floor_id
			elif not cooldown and absf(p.x)<.86 and absf(p.z)<.84:
				aboard=true
				demand=1-station
				hold=.24
		else:
			cooldown=true
			aboard=false
		return aboard
	if hold>0.:
		hold-=dt
	elif aperture>0.:
		aperture=maxf(0.,aperture-dt*1.7)
		display()
	else:
		progress=minf(1.,progress+dt/TRAVEL)
		frame.position.y=lerpf(station*RISE,demand*RISE,smoothstep(0.,1.,progress))
		if aboard:walk.foot.y=frame.global_position.y+.016
		if progress>=1.:
			station=demand
			progress=0.
	return aboard

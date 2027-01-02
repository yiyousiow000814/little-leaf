extends Node3D
## Five silent displays. The reserved mall screen never plays character footage.
## x, z, centre above sea, facade normal, straight panel length, arc radius, height.
const SIGNS=[
 [4109,25384.7,10325.55,28.2,Vector3.BACK,7.,15.8,15.5,"a7ecd7","ffd0ab"],
 [4213,25690.45,10339.1,28.4,Vector3.BACK,9.,3.14,11.5,"68bdd9","ffac48"],
 [4134,25431.,10328.3,33.1,Vector3.LEFT,2.7,11.53,11.6,"fbc862","f27b61"],
 [18293,25367.6,10139.35,21.4,Vector3.FORWARD,8.2,0.,4.25,"7c92fa","ea947a"],
 [7047,25201.45,10303.1,24.2,Vector3.RIGHT,15.6,0.,8.7,"59dbbc","fed27a"]]
var stages=[]
var elapsed:=0.
var compat=RenderingServer.get_current_rendering_method()=="gl_compatibility"
var mall_rim=StandardMaterial3D.new()
var host
var quality
const GOLD=Color("ffba39")
const WHITE=Color("fff4da")
const INK=Color("182847")
const TEAL=Color("16768a")

func _ready():
	host=get_parent()
	if host.get_script()==preload("res://town/star_marks.gd"):host=host.scene
	quality=get_node("/root/Quality")
	quality.changed.connect(_screen_settings)
	for a in SIGNS:
		var n:Vector3=a[4]
		# 4134 curves from the south side to the west. The two other corners turn right.
		if a[0]==4134:n=Vector3.BACK
		var side=n.cross(Vector3.DOWN)
		var mid=Vector3(a[1],a[3],a[2])
		var m=StandardMaterial3D.new()
		m.metallic_specular=0.
		m.cull_mode=BaseMaterial3D.CULL_DISABLED
		m.albedo_color=Color.BLACK
		m.emission_enabled=true
		m.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
		m.emission=Color.WHITE
		var rim=SurfaceTool.new()
		if a[0]==4109:rim.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rail=SurfaceTool.new()
		var face=SurfaceTool.new()
		for st in [rail,face]:st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var path=PackedVector3Array()
		if a[6]==0.:
			path.append(mid-side*a[5]*.5)
			path.append(mid+side*a[5]*.5)
		else:
			if a[0]==4134:
				path.append(mid+n*a[6]+side*a[5])
				for i in 33:path.append(mid+(n*cos(i*PI/64.)-side*sin(i*PI/64.))*a[6])
				path.append(mid-side*a[6]-n*a[5])
				path.reverse()
			else:
				path.append(mid+n*a[6]-side*a[5])
				for i in 33:path.append(mid+(n*cos(i*PI/64.)+side*sin(i*PI/64.))*a[6])
				path.append(mid+side*a[6]-n*a[5])
		var length=0.
		for j in range(1,path.size()):length+=path[j].distance_to(path[j-1])
		var u=0.
		for j in range(1,path.size()):
			var x=path[j-1]
			var y=path[j]
			var v=u+x.distance_to(y)/length
			var up=Vector3.UP*a[7]*.5
			var inset=(y-x).normalized().cross(Vector3.UP)*.035
			if a[0]==4109:
				for edge in [-1.,1.]:
					var shift=(up+Vector3.UP*.16)*edge
					strip(rim,x+shift,y+shift,Vector3.UP*.054,u,v)
			strip(face,x,y,up,u,v)
			strip(rail,x-inset,y-inset,up+Vector3.UP*.28,u,v)
			u=v
		if a[0] in [4213,4134]:
			# Close the top, underside and exposed ends of the projecting
			# fascia. The return reaches the wall behind the balcony rails.
			var depth=2.2 if a[0]==4213 else 1.65
			var lip=Vector3.UP*(a[7]*.5+.28)
			var last=Vector3.ZERO
			for j in path.size():
				var normal=(path[mini(j+1,path.size()-1)]-path[maxi(j-1,0)]).normalized().cross(Vector3.UP)
				var inner=path[j]-normal*depth
				if j==0 or j==path.size()-1:strip(rail,path[j],inner,lip,0.,1.)
				if j>0:
					for sign_y in [-1.,1.]:
						var rise=lip*sign_y
						rail.set_normal(Vector3.UP*sign_y)
						for vtx in [path[j-1],last,path[j],path[j],last,inner]:
							rail.add_vertex(vtx+rise)
				last=inner
		for st in [rail,face]:
			var panel=MeshInstance3D.new()
			panel.mesh=st.commit()
			panel.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if st==rail:
				var trim=StandardMaterial3D.new()
				trim.albedo_color=Color("2a4361")
				trim.cull_mode=BaseMaterial3D.CULL_DISABLED
				panel.material_override=trim
			else:panel.material_override=m
			add_child(panel)
		if a[0]==4109:
			var border=MeshInstance3D.new()
			border.mesh=rim.commit()
			border.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mall_rim.cull_mode=BaseMaterial3D.CULL_DISABLED
			mall_rim.albedo_color=Color("2c6671")
			mall_rim.emission_enabled=true
			mall_rim.emission=Color("76f8ff")
			border.material_override=mall_rim
			add_child(border)
			var g=GradientTexture2D.new()
			g.gradient=Gradient.new()
			# The curved part spans 64% of the unrolled sign. Put both
			# colours on the corner itself, with a soft transition across it.
			g.width=512
			g.height=128
			g.gradient.colors=PackedColorArray([Color("8ff7d7"),Color("c8f9e2"),Color("fff3ce"),Color("ffbf8e")])
			g.gradient.offsets=PackedFloat32Array([0.,.34,.66,1.])
			g.fill_from=Vector2(.18,.37)
			g.fill_to=Vector2(.82,.46)
			m.texture_repeat=false
			m.emission_texture=g
		if "signs" in host:host.signs.append(m)
		# Sample the actual illuminated face including its turn, rather than
		# lighting the inside of the building or projecting along one axis.
		var spill=[]
		var count=ceili(length/14.)
		for k in count:
			var distance=length*(k+.5)/count
			for j in range(1,path.size()):
				var edge=path[j]-path[j-1]
				if distance>edge.length():
					distance-=edge.length()
					continue
				var light=OmniLight3D.new()
				var tangent=edge.normalized()
				light.position=path[j-1]+tangent*distance+tangent.cross(Vector3.UP)*5.5
				light.position.y=19.4
				light.omni_range=17.
				light.omni_attenuation=.85
				light.light_energy=0.
				quality.lamp(light,false)
				add_child(light)
				spill.append(light)
				break
		stages.append({"a":a,"centre":mid,"mat":m,"spill":spill,"show":null,"ratio":length/a[7],"tick":-1})
	_process(0.)

func strip(st,x,y,up,u,v):
	var norm=(y-x).normalized().cross(Vector3.UP)
	for c in [0,1,2,2,1,3]:
		st.set_uv(Vector2(u if c<2 else v,c%2))
		st.set_normal(norm)
		st.add_vertex((x if c<2 else y)+(up if c%2==0 else -up))

func spill_colour(id:int,t:float)->Color:
	match id:
		4134:
			var phase=fmod(t,18.)
			var scene=floori(phase/6.)
			var paint=[Color("62ede4"),Color("79b5ff"),Color("fa778a")]
			return paint[scene-1].lerp(paint[scene],smoothstep(0.,.84,fmod(phase,6.)))
		18293:
			var phase=fmod(t,15.)
			var moon=Color("7b9be6")
			var amber=Color("ffbf78")
			return moon.lerp(amber,smoothstep(3.55,4.27,phase)-smoothstep(8.49,9.2,phase))
		7047:return Color("86edbf").lerp(Color("fdc575"),smoothstep(7.9,8.65,fmod(t,12.))-smoothstep(11.,12.,fmod(t,12.)))
		4213:return Color("75ceff").lerp(Color("ffc76c"),smoothstep(1.,3.,fmod(t,13.26))-smoothstep(10.,12.,fmod(t,13.26)))
	return Color("a7ecd7")

func _screen_settings(keys:Array):
	if "scenery" in keys or "lamps" in keys:_process(0.)

func _process(delta):
	elapsed+=delta
	var active_lights=[]
	var outage=float(host.get_meta("screen_storm_mix",0.))
	for i in stages.size():
		var s=stages[i]
		var d=host.cam.global_position.distance_to(s.centre)
		var power=lerpf(.28,1.16,host.sky.day)*(1.-outage)
		if i==0:
			power=lerpf(.43,.98,host.sky.day)*(1.-outage*.3)
			mall_rim.emission_energy_multiplier=(1.-host.sky.day)*1.45*(1.-outage)
		var t=elapsed+i*2.17
		# Colour follows each scene, never individual high-contrast frames.
		var hue=spill_colour(s.a[0],t)
		var strength=(1.-host.sky.day)*power*(6.+3.*host.sky.rain)*(1.-smoothstep(72.,90.,d))
		for k in s.spill.size():
			var light=s.spill[k]
			light.light_color=Color(s.a[8]).lerp(Color(s.a[9]),k*.5) if i==0 else hue
			light.light_energy=strength
			light.visible=strength>.01
			if light.visible:active_lights.append(light)
		if i==0:
			# Compatibility scales the gradient in sRGB. Convert only the
			# multiplier on this screen, keeping spill lights in linear energy.
			s.mat.emission_energy_multiplier=Color(power,0,0).linear_to_srgb().r if compat else power
			continue
		s.mat.emission_energy_multiplier=power
		var active=d<quality.reach("scenery",115.) and power>.01 and (d<30. or host.cam.is_position_in_frustum(s.centre))
		if not active:
			if s.show==null:s.mat.emission=hue*.55
			continue
		if not s.show:
			s.show=Theatre.new()
			add_child(s.show)
			s.show.make(s.a[0],s.ratio)
			s.mat.emission_texture=s.show.get_texture()
			s.mat.emission=Color.WHITE
		var tick=floori(t*(24. if d<quality.reach("scenery",55.) else 10.))
		if s.tick==tick:continue
		s.tick=tick
		s.show.play(t,host.sky.rain,float(host.get_meta("temperature",18.)))

	if host.has_method("trim_lights"):
		host.trim_lights(active_lights)
	else:
		var allowed=ceili(active_lights.size()*quality.amount("lamps"))
		active_lights.sort_custom(func(a,b):return a.global_position.distance_squared_to(host.cam.position)<b.global_position.distance_squared_to(host.cam.position))
		for i in range(allowed,active_lights.size()):active_lights[i].visible=false

class Theatre extends SubViewport:
	var eye=Camera3D.new()
	var mats={}
	var scenes=[]
	var id
	var actors={}
	var digits=[]
	var step=[]
	func make(number,ratio):
		id=number
		own_world_3d=true
		size=Vector2i(roundi(352.*ratio),352)
		render_target_update_mode=SubViewport.UPDATE_DISABLED
		msaa_3d=Viewport.MSAA_2X # quality: ok - tiny animated billboard texture, separate from the player viewport.
		eye.projection=Camera3D.PROJECTION_ORTHOGONAL
		eye.size=5.5
		eye.position=Vector3(0,2.3,12)
		add_child(eye)
		var env=Environment.new()
		env.background_mode=Environment.BG_COLOR
		env.background_color=Color("a4dae7")
		env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color=Color("fff6ec")
		env.ambient_light_energy=.64
		eye.environment=env
		var key=DirectionalLight3D.new()
		add_child(key)
		key.rotation_degrees=Vector3(-34,-35,0)
		key.light_energy=1.25
		for i in {4213:1,4134:3,18293:5,7047:1}[id]:scenes.append(group(self,Vector3.ZERO))
		match id:
			4213:goose()
			4134:market()
			18293:cinema()
			7047:match_day()

	func group(root,p):
		var o=Node3D.new()
		root.add_child(o)
		o.position=p
		return o

	func shape(root,p,span,color,kind=0):
		var obj=MeshInstance3D.new()
		if kind==0:
			obj.mesh=SphereMesh.new()
			obj.mesh.radial_segments=16
			obj.mesh.rings=10
		elif kind==1:obj.mesh=BoxMesh.new()
		else:
			obj.mesh=CylinderMesh.new()
			obj.mesh.radial_segments=18
			obj.mesh.height=1.
			obj.mesh.top_radius=.5 if kind==2 else .035
		if not mats.has(color):
			var paint=StandardMaterial3D.new()
			paint.albedo_color=color
			paint.roughness=.63
			mats[color]=paint
		obj.material_override=mats[color]
		obj.scale=span
		obj.position=p
		root.add_child(obj)
		return obj

	func dot(root,x,y,z,w,h,d,col):return shape(root,Vector3(x,y,z),Vector3(w,h,d),col)
	func box(root,x,y,z,w,h,d,col):return shape(root,Vector3(x,y,z),Vector3(w,h,d),col,1)
	func post(root,x,y,z,w,h,d,col,tip=false):return shape(root,Vector3(x,y,z),Vector3(w,h,d),col,3 if tip else 2)
	func stage(root,wall,floor_color):
		box(root,0,2,-5,40,16,.2,wall)
		box(root,0,-.08,0,40,.16,13,floor_color)
	func face(parent,p,fox=false):
		var head=group(parent,p)
		dot(head,0,0,0,1.26,1.14,1.13,Color("dc7a38") if fox else WHITE)
		for x in [-1,1]:
			if fox:post(head,x*.45,.56,0,.43,.65,.34,Color("b84e32"),true).rotation.z=-x*.26
			dot(head,x*.25,.044,.525,.139,.16,.083,INK)
			dot(head,x*.25-.018,.085,.566,.047,.049,.036,Color.WHITE)
			dot(head,x*.402,-.082,.443,.16,.09,.064,Color("ff987e"))
		if fox:
			dot(head,0,-.16,.5,.6,.36,.34,WHITE)
			dot(head,0,-.077,.68,.2,.13,.11,INK)
		return head

	func number(parent,x,y,digit):
		for i in 7:
			var vert=i>=3
			var s=[Vector2(0,.22),Vector2.ZERO,Vector2(0,-.22),Vector2(-.12,.11),Vector2(.12,.11),Vector2(-.12,-.11),Vector2(.12,-.11)][i]
			var seg=box(parent,x+s.x,y+s.y,2.9,.049 if vert else .245,.194 if vert else .046,.04,WHITE)
			digits.append(seg)
		paint_digit(digits.size()-7,digit)

	func paint_digit(start,digit):
		for j in 7:digits[j+start].visible=["023456","46","01245","01246","1346","01236","012356","046","0123456","012346"][digit].contains(str(j))

	func shower(root,n):
		for i in n:
			var flake=box(root,sin(i*17.07)*4.6,0,-2.+i%5,.018,.22,.015,Color("bcdeed"))
			step.append(flake)

	func goose():
		var r=scenes[0]
		stage(r,Color("147199"),Color("4a91a9"))
		for side in [-1.,1.]:
			# Recesses at each end fully mask the bird until it steps through.
			for band in [0.,.15]:
				var c=WHITE if band==0 else Color("ffb86a")
				dot(r,side*3.79,2.87,2.12+band,2.8-band*2.,2.67-band*2.,.15,c)
				box(r,side*3.79,1.42,2.12+band,2.8-band*2.,3.,.15,c)
			box(r,side*5.94,2.35,2.46,2.45,7.,.07,Color("ffb86a"))
		var bird=group(r,Vector3.ZERO)
		var body=group(bird,Vector3(0,1.1,0))
		var coat=dot(body,0,0,0,1.72,1.45,1.65,GOLD)
		dot(body,0,.32,-.87,.54,.43,.63,WHITE)
		dot(body,0,.73,.12,.55,1.61,.55,WHITE)
		for i in 3:dot(body,0,.29-.24*i,.78,.092,.09,.09,WHITE)
		var head=face(body,Vector3(0,1.54,.13))
		dot(head,0,-.12,.66,.57,.2,.6,Color("ff8136"))
		var bill=dot(head,0,-.21,.64,.52,.102,.54,Color("db6428"))
		var brim=dot(head,0,.25,0,1.56,.119,1.50,GOLD)
		var hat=dot(head,0,.45,0,1.09,.77,1.06,GOLD)
		dot(head,0,.31,0,1.143,.143,1.1,TEAL)
		var scarf=dot(body,0,1.,.14,.8,.23,.75,Color("d35e53"))
		var minus=box(r,1.68,4.18,2.9,.22,.046,.04,WHITE)
		var wings=[]
		var feet=[]
		for side in [-1.,1.]:
			var wing=group(body,Vector3(side*.72,.28,0))
			for j in 4:dot(wing,side*.12,-.36+j*.048,.31-j*.18,.43,.95-j*.08,.34,WHITE)
			wings.append(wing)
			var foot=group(bird,Vector3(side*.28,.01,0))
			post(foot,0,.271,0,.105,.54,.105,Color("eb7634"))
			dot(foot,0,.064,.126,.335,.136,.57,Color("ff8733"))
			feet.append(foot)
		var shadow=dot(r,0,.018,0,1.77,.035,1.3,Color("316e86"))
		var pool=dot(r,-.92,.015,0,2.48,.07,1.74,Color("50dfe9"))
		var drops=[]
		for i in 25:drops.append(dot(r,0,0,0,.109,.212,.109,Color("90f0fd")))
		for i in 6:dot(r,-2.55+i*.7,4.72+sin(i)*.14,-1.,1.82,1.08+cos(i)*.4,1.3,WHITE)
		number(r,2.04,4.18,1)
		number(r,2.43,4.18,8)
		dot(r,2.7,4.38,2.85,.12,.12,.122,WHITE)
		shower(r,77)
		actors={"bird":bird,"body":body,"head":head,"feet":feet,"wings":wings,"drops":drops,"bill":bill,"scarf":scarf,"minus":minus,"pool":pool,"hat":hat,"brim":brim,"coat":coat,"shadow":shadow}

	func waddle(t,rain,temp):
		var a=actors
		var cold=temp<=0
		var wet=rain>.1 or cold
		for x in [a.hat,a.brim,a.coat]:
			x.material_override.albedo_color=Color("dc6143") if cold else GOLD if wet else Color("6fe2be")
		a.minus.visible=temp<0
		a.scarf.visible=cold
		a.brim.visible=not cold
		for x in step:
			x.visible=wet
			x.scale=Vector3(.076,.076,.076) if cold else Vector3(.018,.22,.015)
		paint_digit(0,abs(int(temp))/10%10)
		paint_digit(7,abs(int(temp))%10)
		var enter=clampf((t-.42)/2.65,0.,1.)
		var exit=clampf((t-9.99)/2.62,0.,1.)
		var u=clampf((t-6.69)/.88,0.,1.)
		var jump=4.*u*(1.-u)
		var flex=.30*(smoothstep(6.34,6.66,t)-smoothstep(6.65,6.84,t))+.24*(smoothstep(7.5,7.6,t)-smoothstep(7.6,7.94,t))
		var phase=TAU*4.*(enter+exit)
		var shaking=sin(38.*t)*smoothstep(4.38,4.65,t)*(1.-smoothstep(5.19,5.55,t))
		var honk=pow(maxf(0.,sin((t-8.01)*TAU*1.5)),2.) if t>=8.01 and t<9.3 else 0.
		var x=4.75-3.87*enter-1.73*smoothstep(0.,1.,u)-3.9*exit
		a.bird.position=Vector3(x,jump*1.27,0)
		a.bird.rotation.y=-1.36+1.24*smoothstep(2.62,3.35,t)-1.25*smoothstep(9.34,10.02,t)
		a.body.rotation.z=.095*sin(phase)+shaking*.115
		a.body.position.y=1.1-flex+.12*honk+.085*abs(sin(phase))+.026*sin(t*3.)
		a.head.rotation.y=sin((t-3.16)*4.7)*.84*smoothstep(3.,3.27,t)*(1.-smoothstep(4.15,4.57,t))+shaking*.5
		a.head.rotation.x=.55*(smoothstep(5.43,5.85,t)-smoothstep(6.25,6.67,t))-.26*honk
		a.bill.position.y=-.21-.147*honk
		a.shadow.position.x=x
		a.shadow.scale.x=1.74-.54*jump
		for j in 2:
			var side=j*2.-1.
			var f=fposmod((enter+exit)*4.+j*.5+.25,1.)
			var foot=a.feet[j]
			var walking=smoothstep(.0,.07,enter+exit)*(1.-smoothstep(1.92,2.,enter+exit))*(1.-smoothstep(.92,1.,enter)+smoothstep(0.,.08,exit))
			foot.position.z=walking*((f-.25)*-.97+smoothstep(.50,1.,f)*.97)
			foot.position.y=.02+.238*max(0.,-sin(TAU*f))*walking
			a.wings[j].rotation.z=side*(.205+1.72*jump+.35*abs(shaking)+.25*honk)
		var splash=t>7.
		for j in a.drops.size():
			var age=(t-(7.56 if splash else 4.58)-.019*(j%10))/(.56+.08*(j%6))
			var drop=a.drops[j]
			drop.visible=age>=0 and age<1
			if drop.visible:
				var radius=.56+age*(.91+.18*(j%5))
				drop.position=Vector3((-.85 if splash else .88)+cos(j*2.4)*radius,4.*age*(1.-age)*(1.+.24*(j%5))+(0. if splash else 1.92*(1.-age)),sin(j*2.4)*radius)
		a.pool.scale.x=2.48+.59*exp(-3.*max(0.,t-7.56))*maxf(0.,sin(12.*(t-7.56))) if splash else 2.48
		eye.position.y=4.22
		eye.rotation.x=-.151

	func market():
		var r=scenes[0]
		stage(r,Color("54babe"),Color("fbcd84"))
		var soda=group(r,Vector3(-1.,1.39,0))
		for row in [[0.,1.,1.68],[.76,1.,.32],[1.,.69,.26],[1.28,.45,.46]]:
			post(soda,0,row[0],0,row[1],row[2],row[1],Color("228d72"))
		post(soda,0,0,0,1.03,.93,1.03,WHITE)
		dot(soda,0,.02,.51,.69,.68,.1,Color("ec6450"))
		dot(soda,.095,.315,.59,.28,.19,.08,TEAL)
		var cap=post(soda,0,1.5,0,.516,.146,.52,Color("f2563c"))
		var fox=group(r,Vector3(1.67,1.02,0))
		dot(fox,0,0,0,1.63,2.08,1.44,Color("496ea5"))
		var head=face(fox,Vector3(0,1.21,0),true)
		head.scale=Vector3.ONE*1.53
		head.rotation.y=-.84
		var eyes=[]
		for k in [-1,1]:
			for a in [-.6,.6]:
				eyes.append(box(head,.25*k,.06,.61,.046,.197,.048,GOLD))
				eyes[-1].rotation.z=a
		for j in 7:box(r,-2.3+.43*j,.25,1.+.43*sin(j),.56,.66,.58,Color("9ee1eb")).rotation.y=j*.58
		var fizz=[]
		for j in 20:fizz.append(dot(r,0,0,0,.13,.13,.13,WHITE))
		var price=group(r,Vector3(-2.52,3.64,0))
		dot(price,0,0,2.74,1.48,1.29,.19,Color("df4b42"))
		number(price,-.2,0,1)
		number(price,.2,0,2)
		r=scenes[1]
		stage(r,Color("6094c1"),Color("4778a5"))
		var umbrellas=[]
		for j in 9:
			var root=group(r,Vector3(0 if j==8 else 2.72*cos(j*PI*.25),0,0 if j==8 else 2.36*sin(j*PI*.25)))
			post(root,0,1.54,0,.07,1.87,.07,INK)
			var cover=group(root,Vector3(0,2.47,0))
			for k in 10:
				var b=k*TAU/10.
				var petal=dot(cover,.53*cos(b),0,.53*sin(b),1.13,.23,.68,[TEAL,GOLD,Color("ef6052"),WHITE][(j+k%2)%4])
				petal.rotation.y=-b
				petal.rotation.z=-.45
			umbrellas.append([root,cover])
		face(umbrellas[8][0],Vector3(.25,1.68,0))
		dot(umbrellas[8][0],.25,.64,0,1.1,1.42,1.,Color("f59d4c"))
		shower(r,41)
		r=scenes[2]
		stage(r,Color("582f56"),Color("d57679"))
		post(r,0,.13,0,5.,.26,4.,GOLD)
		var coat=group(r,Vector3(0,2.25,0))
		var trim=[]
		for j in 9:
			var segment=post(coat,0,.81-j*.248,0,1.18+.106*j,.313,.78+.055*j,Color("a72e43"))
			trim.append(segment)
		for k in [-1,1]:
			dot(coat,k*.91,.058,0,.56,2.,.67,Color("bf334c")).rotation.z=.22*k
			box(coat,.285*k,.57,.55,.36,.96,.09,WHITE).rotation.z=-.55*k
			for j in 3:dot(coat,k*.24,-.08-.38*j,.62,.125,.125,.12,GOLD)
		actors={"soda":soda,"cap":cap,"head":head,"eyes":eyes,"fizz":fizz,"price":price,"umbrellas":umbrellas,"coat":coat,"trim":trim}

	func advert(t):
		var a=actors
		var scene=int(t/6.)
		var q=fmod(t,6.)
		for i in 3:scenes[i].visible=scene==i
		eye.size=5.5
		eye.position=Vector3(0,2.3,12)
		eye.rotation.x=0.
		for q1 in step:q1.visible=scene==1
		if scene==0:
			var lift=smoothstep(.18,.84,q)
			var sip=smoothstep(2.45,3.58,q)-smoothstep(4.14,4.89,q)
			a.soda.position=Vector3(-1.+.83*sip,.09+1.73*lift+.37*sin(lift*PI)+.32*sip,0.)
			a.soda.rotation.z=-1.68*sip
			a.head.rotation.x=-.31*sip
			a.price.visible=q>4.58
			a.price.scale=Vector3.ONE*(1.+.17*sin((q-4.58)*11.)*exp(-5.*max(0.,q-4.58)))
			var u=maxf(0.,q-.96)
			a.cap.position=Vector3(-u*1.98,1.5+u*5.7-u*u*5.2,0.)
			a.cap.rotation.z=u*6.1
			for j in 20:
				var b=a.fizz[j]
				var age=u-.032*j
				b.visible=age>0 and age<1.24
				b.position=Vector3(-1.+cos(j)*age,3.13+age*(3.6+.29*(j%5))-age*age*2.7,sin(j))
			for e in a.eyes:e.visible=q>4.04
		elif scene==1:
			var front=smoothstep(2.3,4.13,q)
			eye.rotation.x=lerpf(-1.46,-.13,front)
			eye.position=Vector3(0,2.1-12.*sin(eye.rotation.x),12.*cos(eye.rotation.x))
			eye.size=lerpf(7.9,4.3,front)
			for j in 9:
				var a1=a.umbrellas[j]
				var open=.045+smoothstep(j*.236,.6+j*.236,q)
				a1[1].scale=Vector3(open,1.,open)
				a1[0].rotation.y=TAU*smoothstep(3.62,5.65,q)
				a1[0].visible=j==8 or a1[0].position.z<=0. or front<.43
		else:
			a.coat.position.x=-4.2*(1.-smoothstep(.0,1.62,q))
			a.coat.position.y=1.73+.107*abs(sin(q*7.))*(1.-smoothstep(.95,1.93,q))
			a.coat.rotation.y=TAU*smoothstep(1.91,4.48,q)
			for j in 9:
				var u=q-.061*j
				a.trim[j].position.x=.022*j*sin(u*6.)*(1.-smoothstep(4.46,5.34,u))
				a.trim[j].scale.z=(.78+.055*j)*(1.+.039*j*sin(PI*smoothstep(2.,4.45,u)))

	func runner(r,p,c):
		var root=group(r,p)
		var head=face(root,Vector3(0,1.53,0))
		head.scale=Vector3.ONE*.61
		dot(root,0,.95,0,.65,.84,.61,c)
		var limbs=[]
		for j in 4:
			var side=1. if j%2 else -1.
			var limb=group(root,Vector3(side*(.325 if j<2 else .16),1.16 if j<2 else .656,0))
			dot(limb,0,-.251,0,.212,.662,.247,c if j<2 else INK)
			dot(limb,0,-.56,.042,.203,.19,.31,WHITE)
			limbs.append(limb)
		return [root,limbs]
	func stride(figure,phase):
		for j in 4:figure[1][j].rotation.x=.94*sin(phase)*(1. if j in [0,3] else -1.)

	func cinema():
		var r=scenes[0]
		stage(r,Color("1e2957"),Color("245388"))
		dot(r,1.68,3.5,-2.,1.86,1.86,.3,WHITE)
		for j in 34:dot(r,cos(j*5.)*5.,fmod(j*1.81,4.61),-3.,.034,.034,.034,WHITE)
		for j in 8:dot(r,1.81+.36*sin(j),-.01,1.5-j*.59,.2+j*.125,.085,.16,Color("9db3db"))
		var ship=group(r,Vector3.ZERO)
		dot(ship,0,0,0,3.43,.72,1.43,INK)
		post(ship,0,1.22,0,.1,2.43,.1,Color("6c4837"))
		post(ship,-.4,1.26,0,1.4,1.91,.4,Color("f5d09a"),true).rotation.z=-.23
		dot(ship,.9,.48,0,.34,.42,.36,GOLD)
		r=scenes[1]
		stage(r,Color("e57662"),Color("804248"))
		var train=group(r,Vector3.ZERO)
		for j in 5:
			box(train,-j*6.,1.77,-1.6,5.92,2.62,1.43,TEAL)
			for k in 5:box(train,2.26-1.16*k-6.*j,2.13,-.8,.94,.91,.22,Color("ffca75"))
			for k in [-2.,2.]:dot(train,k-6.*j,.465,-.91,1.,1.,.63,INK)
		var chase=runner(r,Vector3.ZERO,Color("e35736"))
		chase[0].rotation.y=1.41
		r=scenes[2]
		stage(r,Color("3c2e4d"),INK)
		box(r,0,2.34,-1.,2.57,4.69,.22,GOLD)
		var door=group(r,Vector3(-1.32,0.,-.73))
		box(door,1.32,2.34,0,2.64,4.69,.15,Color("71394b"))
		dot(door,2.29,2.13,.14,.23,.23,.23,WHITE)
		r=scenes[3]
		stage(r,Color("394b8e"),Color("2c4669"))
		for j in 20:
			var l=.095+fmod(j*.187,.41)
			dot(r,4.8*sin(j),.5+fmod(j*1.89,3.7),-1.4,l,l,.11,GOLD)
		var pair=[]
		for k in [-1,1]:
			var hero=runner(r,Vector3(k*1.51,.056,0),TEAL if k==1 else Color("f49556"))
			hero[0].rotation.y=-1.2*k
			hero[0].scale=Vector3.ONE*1.47
			pair.append(hero[0])
		shower(r,73)
		r=scenes[4]
		stage(r,Color("6e5d9c"),INK)
		var head=face(r,Vector3(0,2.25,0),true)
		head.scale=Vector3.ONE*3.36
		dot(head,-.245,-.1,.558,.063,.12,.071,Color("9ae2fd"))
		actors={"ship":ship,"train":train,"hero":chase,"door":door,"pair":pair,"head":head}

	func trailer(t):
		var scene=0 if t<3.55 else 1 if t<6.52 else 2 if t<8.49 else 3 if t<12.26 else 4
		for j in 5:scenes[j].visible=j==scene
		for rain in step:rain.visible=scene==3
		eye.position=Vector3(0,2.23,12.)
		eye.rotation.x=0.
		eye.size=5.5
		var a=actors
		match scene:
			0:
				a.ship.position=Vector3(-2.86+t*.84,.56+.11*sin(t*2.1),0)
				a.ship.rotation.z=.082*sin(t*2.3)
				eye.rotation.x=-.21
				eye.position.y=4.71
				eye.size=5.62-t*.36
			1:
				var u=t-3.55
				a.train.position.x=-1.+10.*u
				a.hero[0].position=Vector3(u*2.-3.21,.098*abs(sin(u*10.9)),0)
				stride(a.hero,u*10.9)
				eye.position=Vector3(u*1.18-1.56,1.54,12.)
				eye.size=3.61
			2:
				a.door.rotation.y=1.67*smoothstep(6.78,8.12,t)
				eye.size=lerpf(6.,2.14,smoothstep(6.56,8.46,t))
			3:
				var u=smoothstep(8.51,12.13,t)
				eye.position.x=.48-u
				eye.size=4.21-u*1.38
				for k in 2:
					a.pair[k].rotation.y=(1.19+.16*u)*(1. if k==0 else -1.)
			4:
				a.head.rotation.y=-.42+.48*smoothstep(12.38,13.92,t)
				eye.size=3.66-.73*smoothstep(12.27,14.94,t)

	func match_day():
		var r=scenes[0]
		stage(r,Color("384370"),Color("379563"))
		var crowd=[]
		for j in 3:
			for k in 16:
				crowd.append(dot(r,k*.68-5.,2.16+j*.65,-3.14-j*.68,.63,.83,.66,[WHITE,GOLD,TEAL,Color("f7543d")][(j*3+k)%4]))
		for j in range(-7,8):
			box(r,j*.47,1.42,-2.09,.025,2.84,.02,WHITE)
		for j in 7:box(r,0,.36*j+.3,-2.07,6.8,.028,.02,WHITE)
		for x in [-3.4,3.4]:post(r,x,1.44,-1.95,.156,2.88,.156,WHITE)
		box(r,0,2.88,-1.95,6.97,.146,.146,WHITE)
		box(r,0,.02,1.4,12.,.025,.13,WHITE)
		var keeper=runner(r,Vector3(0,0,-1.35),Color("ff9c3e"))
		var striker=runner(r,Vector3(-4,0,2.),Color("cc1748"))
		striker[0].rotation.y=1.64
		var ball=group(r,Vector3.ZERO)
		dot(ball,0,0,0,.644,.644,.644,WHITE)
		for j in 6:dot(ball,.237*cos(j*PI/3),.231*sin(j*PI/3),.217,.145,.145,.084,INK)
		dot(ball,0,0,.31,.18,.177,.04,INK)
		var scoreboard=group(eye,Vector3(-.73,.41,-1.))
		box(scoreboard,0,0,2.83,1.46,.85,.05,INK)
		number(scoreboard,-.344,.0,0)
		number(scoreboard,.344,.0,0)
		actors={"keeper":keeper,"striker":striker,"ball":ball,"score":scoreboard,"crowd":crowd}

	func football(t):
		var a=actors
		var u=smoothstep(.38,4.81,t)
		var shot=smoothstep(4.66,7.86,t)
		var dive=smoothstep(4.79,7.82,t)
		var cheer=smoothstep(7.96,8.59,t)
		var shoot=a.striker
		shoot[0].position=Vector3(-4.79+u*3.21,.096*abs(sin(u*13.)),2.4)
		stride(shoot,u*13.)
		shoot[1][2].rotation.x+=1.21*(smoothstep(4.1,4.58,t)-smoothstep(4.58,4.86,t)*2.+smoothstep(4.94,5.52,t))
		a.ball.position=Vector3(-4.12+3.32*u+3.71*shot,.34+.133*abs(sin(u*9.))+1.56*shot+2.16*shot*(1.-shot)-1.56*cheer,2.38-4.36*shot)
		a.ball.rotation.z=-u*8.-shot*17.
		a.keeper[0].position=Vector3(1.1*dive,.13+1.02*sin(dive*PI)+.34*dive,-1.51)
		a.keeper[0].rotation.z=-dive*1.45
		for j in 2:a.keeper[1][j].rotation.z=(-1. if j==0 else 1.)*(.67+1.79*dive)
		for j in a.crowd.size():
			a.crowd[j].position.y=2.16+(j/16)*.65+cheer*(.46+.26*sin(t*9.+j*.92))
		paint_digit(0,1 if t>7.9 else 0)
		var wide=1.-smoothstep(1.05,2.65,t)+smoothstep(5.,6.43,t)
		eye.size=3.55+wide*2.95
		eye.rotation.x=-.068-.17*wide
		eye.position=Vector3((a.ball.position.x-.47)*(1.-wide),1.23+wide*.63-12.*sin(eye.rotation.x),12)
		a.score.scale=Vector3.ONE*.121*eye.size
		a.score.position=Vector3(-.739*eye.size,.391*eye.size,-4.)

	func play(t,rain,temp):
		render_target_update_mode=SubViewport.UPDATE_ONCE
		for j in step.size():step[j].position.y=5.55-fposmod(t*(1.5 if temp<0 else 6.27)+j*1.39,5.9)
		match id:
			4213:waddle(fmod(t,13.26),rain,temp)
			4134:advert(fmod(t,18.))
			18293:trailer(fmod(t,15.))
			7047:football(fmod(t,12.))

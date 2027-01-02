extends RefCounted
## Shop-specific joinery. All dimensions below are in the building frame
## (x along the shopfront, +z outwards). Keep entrance holes and operable doors.
const Kit=preload("res://town/homes/homes.gd")
const SHOPS={
	864:["efe5d0","a08663","8a6f4d","8d8a6c","a5705a"],
	852:["ece0c8","ad9270","94784f","8b8468","ad7259","efe6d2","cdb98f"],
	17650:["e6d9bd","9d8262","85694a","857658","a06f5a"],
	17649:["eee4cf","b0926c","98794f","8f8368","ab7a62","eee4cf","d8c8a4"],
	17648:["e8dcc4","a48764","8b7050","8b7a5e","a5735c","eee4cf","c9b58f"],
	426:["ece2cf","7f6a53"]
}
# Packet offsets of walls, roof, moving door and signs.
const PACKETS={
	"town/leaf/houses00.bin":{373738:426,11722307:852,11714708:852,11718052:852,12024625:864,12016147:864,12019589:864},
	"town/leaf/houses01.bin":{4343266:17648,4336800:17648,4339075:17648,4355881:17649,4349331:17649,4351651:17649,4368804:17650,4362733:17650,4365048:17650}
}
const WALLS=[373738,11722307,12024625,4343266,4355881,4368804]
const ROOF=[11714708,12016147,4336800,4349331,4362733]
const FRONT={864:[-5.23,5.17,4.96,.035],852:[-6.34,1.26,5.23,-2.605],17650:[-3.17,3.23,4.45,-1.245],17649:[-2.96,2.94,4.52,-1.175],17648:[-3.25,3.15,4.48,-1.315]}
const DISPLAY={864:[[-4.01,-1.61],[1.62,4.02]],852:[[-5.70,-3.68],[-1.54,.62]],17650:[[.01,2.41]],17649:[[-.11,2.29]],17648:[[-.07,2.33]]}
const PANES={367806:426,11713519:852,12014934:864,4336023:17648,4349036:17649,4362349:17650}
var frames:={}
func _init():
	var anchors=JSON.parse_string(FileAccess.get_file_as_string("res://town/leaf/houses.json")).anchors
	for id in [737,17753,17756,17757,17758,17761,17762]:
		var r=anchors[str(id)]
		frames[id]=Transform3D(Basis(Vector3.UP,-r[5]),Vector3(r[0],r[1],r[2]))
	for id in SHOPS:
		var r=anchors[str(id)]
		frames[id]=Transform3D(Basis(Vector3.UP,-r[5]+(PI if id>=17648 else 0.)),Vector3(r[0],r[1],r[2]))

# Preserve the baked face shading, but take the red stain out of the timber.
static func sunwood(raw:Array, bounds:Rect2, shelter:=false):
	var v=raw[0].to_vector3_array()
	var c=raw[2].to_color_array()
	for i in range(0,v.size(),3):
		var p:Vector3=(v[i]+v[i+1]+v[i+2])/3.
		if not bounds.has_point(Vector2(p.x,p.z)):continue
		var t:Color=c[i]
		if t.r<t.g*1.14 or t.g<t.b*1.12 or t.r<.34 or t.r>.76:continue
		var shade=clampf(.55+t.r*.76,.84,1.11)
		var timber=Color("c9b490")*Color(shade,shade,shade,1.)
		if shelter and p.y>68.1:
			timber=Color("bc825f")
		for j in range(i,i+3):c[j]=timber
	raw[2]=c.to_byte_array()

func apply(source:String,key:int,raw:Array,homes,meshes:Array):
	if source=="town/leaf/yards00.bin" and key in [19619674,20398707,25747674]:
		sunwood(raw,Rect2(8863,7025,38,32))
		return
	if source=="town/leaf/town_traffic00.bin" and key==4863294:
		sunwood(raw,Rect2(8884,7028,5,7),true)
		carport(raw,homes,meshes)
		return
	if source=="town/leaf/houses01.bin" and key==6146907:
		tiled_faces(raw,homes,meshes,frames[17756],[null,null,null,null,"aa785e"])
		return
	if source=="town/leaf/houses00.bin" and key==8679557:
		windows(737,raw,homes,meshes)
		return
	if source=="town/leaf/houses01.bin" and key==6146172:
		windows(17756,raw,homes,meshes)
		return
	if source in CROSS and CROSS[source].has(key):
		crossing(CROSS[source][key],raw,homes,meshes)
		return
	if source in PACKETS and PANES.has(key):
		windows(PANES[key],raw,homes,meshes)
		return
	var awning:=source=="town/leaf/fixtures00.bin" and key==10535530
	if not awning and (not PACKETS.has(source) or not PACKETS[source].has(key)):return
	var id:int=17650 if awning else PACKETS[source][key]
	var at:Transform3D=frames[id]
	var palette:Array=SHOPS[id]
	var v=raw[0].to_vector3_array()
	var n=raw[1].to_vector3_array()
	var c=raw[2].to_color_array()
	var local:PackedVector3Array=at.affine_inverse()*v
	var keep:=0
	for i in range(0,v.size(),3):
		var p:Vector3=(local[i]+local[i+1]+local[i+2])/3.
		var dye:String=c[i].to_html(false)
		var col:Color=c[i]
		if awning:
			# Keep the three displays clear of the through walking line.
			var centre=(v[i]+v[i+1]+v[i+2])/3.
			if centre.x>8904.7 and centre.x<8906.54 and centre.z>7057.87 and centre.z<7071.65 and centre.y<64.1:
				for j in range(i,i+3):v[j].x+=.29 if centre.z<7067. else .36
			for shop in [17650,17649,17648]:
				var q:Vector3=frames[shop].affine_inverse()*v[i]
				if absf(q.x)>3.15 or q.z<4.25 or q.z>5.75 or q.y<1.95 or q.y>3.1:continue
				if shop==17650:
					col.a=0.
				elif dye in ["fff7df","f6edd6","b78c3e","957233"]:
					col=Color(SHOPS[shop][5])
				elif dye in ["d09e47","c79844","af863c","9b7735"]:
					col=Color(SHOPS[shop][6])
				break
			if col.a==0.:continue
		elif key in WALLS:
			if dye in ["f1e4c6","f4ead2","f5efe0","ecdcb8"]:
				col=Color(palette[0])
			elif dye in ["4a8069","7d6b90","bb604a","5d8ba3"]:
				col=Color(palette[1] if p.z>FRONT[id][2]-.12 else palette[0])
			elif dye in ["6b4636","55382b","4e3327","56382b"]:
				col=Color(palette[1]).darkened(.16)
			elif id!=426 and dye in ["5f8f78","6f8a55","77664a","a8583f","446656","4f633d","554935","783f2d"]:
				col=Color(palette[3]).darkened(.15 if dye in ["446656","4f633d","554935","783f2d"] else 0.)
			elif id==852 and dye in ["c8553d","fbf4e4"]:
				col=Color(palette[5 if dye=="fbf4e4" else 6])
		elif key in ROOF:
			col=Color(palette[4]).darkened(.19 if n[i].y<.1 else 0.)
		else:
			if id==864 and dye in ["f4ead2","f5dda7"]:continue
			if id==852 and dye in ["4d4a3b","f4ead2","f5dda7"]:
				# Set the roundel above the fabric, not through the pitch.
				for j in range(i,i+3):v[j].y+=.32
			if id==852 and dye=="6b4636" and p.z>5.61 and p.y>2.:
				for j in range(i,i+3):
					v[j].y-=.073*clampf((local[j].z-5.23)/1.4,0.,1.)
			if dye not in ["cda456","4d4a3b","f4ead2","f5dda7","6b4636","e4d6b4"]:
				col=Color(palette[2])
		for j in range(i,i+3):
			v[keep]=v[j]
			n[keep]=n[j]
			c[keep]=col
			keep+=1
	v.resize(keep)
	n.resize(keep)
	c.resize(keep)
	raw[0]=v.to_byte_array()
	raw[1]=n.to_byte_array()
	raw[2]=c.to_byte_array()
	if key in ROOF:tiled_faces(raw,homes,meshes,at,palette)
	if key in WALLS:
		build(id,at,homes,meshes)

func plank(b,x,y,z,w,h,d,colour,kind:=Kit.DRESSED):
	var halfsize=Vector3(w,h,d)*.5
	b.box(Vector3(x,y,z)-halfsize,Vector3(x,y,z)+halfsize,kind,colour)

func build(id:int,at:Transform3D,homes,meshes:Array):
	var b=Kit.Body.new()
	var parts={}
	var dice=RandomNumberGenerator.new()
	dice.seed=id
	var wood=Kit.ink(SHOPS[id][1])
	if id==426:
		apartment(b,wood,at,meshes,dice)
	else:
		var f=FRONT[id]
		var z:float=f[2]
		var door:float=f[3]
		var width:float=f[1]-f[0]
		for span in [[f[0],door-.59],[door+.59,f[1]]]:
			var count=maxi(1,roundi((span[1]-span[0])/.71))
			var step:float=(span[1]-span[0])/count
			for j in count:
				plank(b,span[0]+(j+.5)*step,.159,z+.027,step-.011,.37,.094,Kit.tone(Kit.ink("cdbba3"),dice,.04),Kit.DRESSED)
		for y in [2.65,3.13]:
			plank(b,f[0]+width*.5,y,z+.045,width,.088,.123,wood.darkened(.09))
		for j in ceili(width/.78)+1:
			plank(b,lerpf(f[0]+.05,f[1]-.05,j/ceilf(width/.78)),2.89,z+.028,.056,.393,.062,wood)
		for x in [f[0]+.085,door-.634,door+.634,f[1]-.085]:
			plank(b,x,1.474,z+.042,.115,2.57,.095,wood.darkened(.08))
		for opening in DISPLAY[id]:
			var w=opening[1]-opening[0]
			var x=opening[0]+w*.5
			plank(b,x,.48,z+.116,w+.23,.102,.29,Kit.ink("c9bba5"),Kit.DRESSED)
			for side in [-1.,1.]:
				plank(b,x+side*(w*.5+.034),1.53,z+.062,.076,2.05,.134,wood)
			plank(b,x,2.05,z+.039,w,.054,.076,wood)
			if id==864:
				for border in [-1.,1.]:
					plank(b,x+border*(w*.5+.067),1.523,z+.151,.026,2.011,.046,wood.darkened(.16))
				plank(b,x,2.54,z+.122,w+.12,.045,.046,wood.darkened(.16))
			for k in [1,2]:plank(b,opening[0]+w*k/3.,2.28,z+.032,.044,.39,.07,wood)
		for side in [-1.,1.]:
			plank(b,door+side*.575,1.29,z+.073,.062,2.58,.072,wood.darkened(.22))
		plank(b,door,2.566,z+.07,1.24,.085,.08,wood.darkened(.16))
		if id!=864:
			var eave_y={852:6.18,17648:6.15,17649:6.19,17650:6.13}[id]
			var fascia=wood.darkened(.33)
			var ridge=Vector3(f[0]+width*.5,eave_y+width*.5,z+.114)
			for side in [f[0],f[1]]:
				beam(b,Vector3(side,eave_y,z+.114),ridge,fascia)
				plank(b,side+signf(ridge.x-side)*.057,(3.17+eave_y)*.5,z+.065,.112,eave_y-3.17,.112,fascia)
			plank(b,ridge.x,eave_y-.046,z+.086,width,.161,.126,fascia)
			if id==852:
				plank(b,-1.657,3.659,5.275,.047,.098,.157,Kit.ink("4d4a3b"))
				# Recessed returns on either side of the barber entrance.
				for side in [-1.,1.]:
					plank(b,door+side*.545,1.11,z+.026,.043,2.22,.168,fascia)
				plank(b,door,2.365,z-.011,1.065,.308,.166,wood)
				# The windows are narrower than the backing slats. Keep
				# the rails on the shutters, never across the glass.
				for x in [-4.725,-2.535,-.345]:
					plank(b,x,3.982,z+.105,1.27,.092,.21,Kit.ink("c7b698"))
					for side in [-1.,1.]:
						for h in [4.116,5.441]:
							plank(b,x+side*.82,h,z+.147,.354,.049,.042,fascia)
						plank(b,x+side*.57,4.775,z+.097,.058,1.53,.084,fascia)
		if id in [864,17650]:
			# The opening is 2.2 m tall. The trim rises to 2.566 m.
			# Close the gap with a recessed lintel, leaving swing clearance.
			var drop:=.17 if id==864 else 0.
			plank(b,door,2.361-drop*.5,z-.014,1.105,.315+drop,.194,wood)
			for side in [-1.,1.]:
				plank(b,door+.534*side,1.103-drop,z-.012,.016,2.197,.16,wood.darkened(.13))
				# Outside stop overlaps the edge of the inward-opening leaf.
				plank(b,door+.529*side,1.103-drop,z+(-.189 if id==864 else .08),.043,2.197,.027,wood.darkened(.26))
			plank(b,door,2.193-drop,z+(-.189 if id==864 else .081),1.015,.05,.026,wood.darkened(.26))
			for y in [2.23,2.485]:
				plank(b,door,y,z+.098,1.075,.035,.035,wood.darkened(.19))
			var edges=[f[0]+.16,door-.666,door+.666,f[1]-.16]
			for opening in DISPLAY[id]:edges.append_array([opening[0]-.096,opening[1]+.096])
			edges.sort()
			for i in range(0,edges.size(),2):
				var span=edges[i+1]-edges[i]
				if span<.19:continue
				var bays=maxi(1,roundi(span/.52))
				for k in bays:
					var w=span/bays
					var x=edges[i]+(k+.5)*w
					plank(b,x,1.48,z+.066,w-.012,2.21,.039,wood.lightened(.088))
					for side in [-1.,1.]:
						plank(b,x+side*(w*.5-.023),1.48,z+.098,.031,2.2,.031,wood.darkened(.14))
						plank(b,x,1.48+1.08*side,z+.098,w-.073,.04,.031,wood.darkened(.14))
		if id==864:
			# Close the 3 cm joint between the surveyed street and the sill.
			plank(b,door,-.18,z+.014,1.056,.022,.071,Kit.ink("977053"))
			# Return the back door reveal down to the footing. The indoor
			# tile slab should never be exposed in the outside recess.
			plank(b,1.85,-.194,-5.025,.914,.386,.069,Kit.ink("cdbba3"),Kit.DRESSED)
			var fixtures=Kit.Body.new()
			restaurant(b,wood,fixtures)
			meshes.append([Kit._turn(fixtures,at.basis),homes.slot,"pendants",at.origin])
		eaves(id,homes,parts,dice)
	meshes.append([Kit._turn(b,at.basis),homes.slot,null,at.origin])
	if not parts.is_empty():meshes.append(["homes",at,parts,str(id)+"_joinery",null])

func eaves(id,homes,parts,dice):
	var tile=Kit.ink(SHOPS[id][4])
	if id==864:
		for side in [-1.,1.]:
			var out=Vector3(0,0,side)
			homes._eave(Vector3(-5.39,6.12,-.04+5.35*side),Vector3(5.33,6.12,-.04+5.35*side),out,(Vector3.UP+out*.71).normalized(),tile,parts,dice,{},0.)
		return
	var ends={852:[-6.69,1.61,5.83,-6.23,5.39],17648:[-3.6,3.51,5.8,-4.68,4.64],17649:[-3.32,3.30,5.84,-4.65,4.68],17650:[-3.52,3.58,5.78,-4.71,4.61]}
	var edge=ends[id]
	for i in 2:
		var out=Vector3.RIGHT*(2*i-1)
		homes._eave(Vector3(edge[i],edge[2],edge[3]),Vector3(edge[i],edge[2],edge[4]),out,(Vector3.UP+out).normalized(),tile,parts,dice,{},0.)

func apartment(b,wood,at,meshes,dice):
	# Narrow sills and lintels follow the floor courses on both elevations.
	for y in [3.04,6.08,9.12]:
		for h in [y+.205,y+.672]:
			plank(b,.015,h,-12.514,28.78,.058,.095,wood)
			plank(b,14.402,h,.06,.095,.058,25.25,wood)
	for height in [3.04,6.08,9.12,12.03]:
		plank(b,.015,height,-12.485,28.78,.16,.14,wood)
		plank(b,14.365,height,.06,.14,.16,25.25,wood)
	for x in [-14.18,-11.3,-8.,-3.8,.2,3.52,6.53,9.95,14.23]:
		plank(b,x,7.55,-12.514,.223,9.08,.14,wood)
	for z in [-12.36,-11.39,-8.17,-5.16,-1.65,1.72,5.32,7.93,11.08,12.5]:
		plank(b,14.401,7.55,z,.14,9.08,.223,wood)
	for y in [3.16,6.2,9.24]:
		for z in [-12.36,12.5]:
			for sign_y in [-1.,1.]:
				var p=Vector3(14.45,y+1.36+1.31*sign_y,z-signf(z)*.94)
				beam(b,p,Vector3(14.45,y+1.36,z),wood,Vector3.RIGHT)
		beam(b,Vector3(14.21,y,-12.57),Vector3(13.03,y+1.49,-12.57),wood)
		beam(b,Vector3(14.21,y+2.69,-12.57),Vector3(13.03,y+1.49,-12.57),wood)
	var leaves=Kit.Leaves.new()
	leaves.turn=at.basis
	# Climb the blind pier between the west pair of bays. Runners fan
	# out under the floor rails, keeping the panes clear.
	for k in 18:
		for j in (76-abs(k-8)*2):
			var h=.25+j*.148
			var spread=.21+.135*smoothstep(.5,3.6,h)-.12*smoothstep(7.4,11.,h)
			var p=Vector3(14.47,h,7.55+.28*sin(j*.18+k)+spread*(k-8.5))
			if absf(p.z-(6.71 if p.y<3. else 3.99))<.79 or absf(p.z-(10.34 if p.y<3. else 9.5))<.79:
				if absf(fposmod(p.y-.23,3.08)-1.5)<.91:continue
			if dice.randf()<.86:vine(leaves,p,dice,6)
	for rail in [3.04,6.08,9.12]:
		for sign_x in [-1.,1.]:
			var reach=dice.randi_range(10,28) if sign_x<0. else dice.randi_range(7,19)
			for j in reach:
				var p=Vector3(14.46,rail-.14+.25*sin(j*.31+rail*sign_x)-.22*cos(j*.52-rail),8.57+j*.19*sign_x)
				vine(leaves,p,dice,6 if j<reach-5 else 3)
				if j in [2,14,23] or dice.randf()<.15:
					for t in dice.randi_range(3,10):
						vine(leaves,p-Vector3(0,t*.137,.10*sin(t*.61)),dice,4)
	meshes.append(["homes",at,leaves.data,"426_vine",null])

func vine(leaves,p,dice,count):
	for i in count:
		var tip=p+Vector3(dice.randf_range(.01,.15),dice.randfn(0.,.105),dice.randfn(0.,.136))
		leaves.cluster(tip,Vector3.RIGHT,dice.randf_range(.14,.24),dice.randf_range(.53,.92),dice)

# Cross section of the painted bowl on both sides of the projecting board.
func emblem(b,x,sign_x):
	var tint=Kit.ink("ede1cb")
	var outline=[]
	for i in 19:
		var a=i*PI/18.
		outline.append(Vector3(x,2.91-.114*sin(a),5.56-.157*cos(a)))

	for i in range(0,outline.size()-1):
		b.face([Vector3(x,2.91,5.56),outline[i],outline[i+1]],Vector3.RIGHT*sign_x,[Vector2.ZERO,Vector2.RIGHT,Vector2.UP],Kit.DRESSED,tint,[1.,1.,1.])
	plank(b,x,2.797,5.56,.013,.021,.106,tint)
	plank(b,x,2.94,5.78,.014,.186,.016,tint)
	for i in 12:
		var a=i*TAU/12.
		var q=(i+1)*TAU/12.
		var centre=Vector3(x,2.83,5.78)
		b.face([centre,centre+Vector3(0,.043*sin(a),.027*cos(a)),centre+Vector3(0,.043*sin(q),.027*cos(q))],Vector3.RIGHT*sign_x,[Vector2.ZERO,Vector2.UP,Vector2.RIGHT],Kit.DRESSED,tint,[1.,1.,1.])

func restaurant(b,wood,fixtures):
	plank(b,-.912,2.89,5.55,.09,.456,.801,Kit.ink("86684a"))
	var iron=Kit.ink("514841")
	for z in [5.28,5.81]:plank(b,-.912,3.19,z,.022,.181,.022,iron,Kit.IRON)
	plank(b,-.912,3.31,5.47,.033,.034,1.073,iron,Kit.IRON)
	plank(b,-.912,3.42,4.997,.084,.397,.062,iron,Kit.IRON)
	beam(b,Vector3(-.912,3.529,5.013),Vector3(-.912,3.322,5.411),iron,Vector3.RIGHT,.024,.025)
	for side in [-1.,1.]:emblem(b,-.912+side*.053,side)
	for x in [-2.81,2.82]:
		var cloth_start=b.v.size()
		# B01. The lower sash spans .56 to 2.05. One continuous
		# hem at 40% height, carried by the rail inside the recess.
		var h:=lerpf(.56,2.05,.40)
		plank(b,x,h,4.736,2.417,.032,.111,wood.darkened(.16))
		for j in 36:
			var x0=x-1.18+j*.0655
			var z0=4.736+.046*cos(j*PI*.5)
			var z1=4.736+.046*cos((j+1)*PI*.5)
			b.face([Vector3(x0,.56,4.736),Vector3(x0+.0655,.56,4.736),Vector3(x0+.0655,h-.009,z1),Vector3(x0,h-.009,z0)],Vector3.BACK,[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.PLASTER,Kit.ink("e9d8bf"),[.78,.78,1.,1.])
		plank(b,x,.57,4.736,2.358,.032,.018,Kit.ink("dac4a8"),Kit.PLASTER)
		var cord=fixtures.v.size()
		plank(fixtures,x,2.493,3.9,.019,.934,.019,wood)
		plank(fixtures,x,1.866,3.9,.072,.087,.072,Kit.ink("fff2b9"),Kit.PLASTER)
		for i in 24:
			var a=i*TAU/24.
			var d=(i+1)*TAU/24.
			var p=Vector3(cos(a),0,sin(a))
			var q=Vector3(cos(d),0,sin(d))
			var top=Vector3(x,2.08,3.9)
			var low=top-Vector3.UP*.19
			fixtures.face([top+p*.061,top+q*.061,low+q*.247,low+p*.247],(p+q+Vector3.UP*1.8).normalized(),[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.PLASTER,Kit.ink("ffe1a4"),[1.,1.,.88,.88])
		for i in range(cord,fixtures.v.size()):
			var local:Vector3=fixtures.v[i]-Vector3(x,1.78,3.90)
			fixtures.uv2[i].y=.16 if i<cord+36 else (-2. if local.y<.14 and absf(local.x)<.05 and absf(local.z)<.05 else -.6)
		var table_start=b.v.size()
		plank(b,x,.796,3.85,1.31,.064,.76,wood)
		for end in [-1.,1.]:
			var bx=x+end*.83
			plank(b,bx,.444,3.85,.37,.074,.44,wood)
			for leg in [-1.,1.]:
				plank(b,bx+end*.154,.58,3.85+.185*leg,.046,1.16,.046,wood)
				plank(b,bx-end*.154,.206,3.85+.185*leg,.046,.412,.046,wood)
			for height in [.87,1.046]:
				plank(b,bx+end*.151,height,3.85,.04,.12,.334,wood)
		for u in [-.565,.565]:
			for v in [-.30,.30]:plank(b,x+u,.38,3.85+v,.065,.76,.065,wood)
		# Encode distance to the pendant for the indirect warm bounce.
		# Negative values are reserved for the bulb and its linen shade.
		for i in range(cloth_start,b.v.size()):
			var local:Vector3=b.v[i]-Vector3(x,1.78,3.90)
			var strength=clampf(1.18-.43*local.length(),.18,.96)
			if i<table_start:
				strength*=.76+clampf(local.z-.836,-.046,.046)*3.
			else:
				b.uv2[i].x=Kit.BOARD
			b.uv2[i].y=strength
	var dice=RandomNumberGenerator.new()
	dice.seed=864
	for j in 3:
		var x=-3.55+j*.763
		var y=-.023
		for t in [-1.,1.]:
			plank(b,x+t*.336,y+.17,5.205,.041,.337,.36,wood)
			for k in 3:plank(b,x,y+.06+k*.113,5.205+t*.185,.72,.087,.028,wood.darkened(.06*k))
		plank(b,x,y+.035,5.205,.645,.045,.342,wood)
		# One slatted bottom just below the fill, not a solid block of colour.
		plank(b,x,y+.244,5.205,.63,.035,.328,wood.darkened(.41))
		for k in 15:
			var p=Vector3(x+(k%5-2)*.119+dice.randf_range(-.008,.008),y+.303+dice.randf_range(-.013,.013),5.205+(floori(k/5.)-1)*.104)
			produce(b,p,j,dice)
		for u in [-.30,.30]:
			for v in [-.14,.14]:
				plank(b,x+u,y+.165,5.205+v,.046,.334,.054,wood.darkened(.13))

func produce(b,p,bin_id,dice):
	var radius=dice.randf_range(.046,.058)
	var tint=Kit.tone(Kit.ink(["ab5340","839249","ce914a"][bin_id]),dice,.105)
	var height=radius*[.95,1.21,.92][bin_id]
	for j in 10:
		var a=TAU*j/10.
		var q=TAU*(j+1)/10.
		var u=Vector3(cos(a),0.,sin(a))
		var w=Vector3(cos(q),0.,sin(q))
		for k in 4:
			var lat=-1.41+k*.707
			var low=lat+.707
			var normal=((u+w)*.5*cos(lat+.354)+Vector3.UP*sin(lat+.354)).normalized()
			var o=p+Vector3.UP*height*sin(lat)
			var t=p+Vector3.UP*height*sin(low)
			var lo=radius*cos(lat)
			var hi=radius*cos(low)
			b.face([o+u*lo,o+w*lo,t+w*hi,t+u*hi],normal,[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.PLASTER,tint,[.8,.8,.99,.99])
	var tip=p+Vector3.UP*height
	plank(b,tip.x,tip.y,tip.z,.007,.029,.007,Kit.ink("594333"))
	var angle=dice.randf()*TAU
	var blade=Vector3(cos(angle),.37,sin(angle))*.041
	var half=blade.cross(Vector3.UP)*.31
	b.face([tip,tip+blade*.48-half,tip+blade,tip+blade*.48+half],Vector3.UP,[Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.UP],Kit.PLASTER,Kit.ink("60783f"),[.65,.82,1.,.89])

# Extract only the outward faces of the pitched roofs. Original soffits,
# hips, ridges, side extensions and door cut-outs stay in their own batches.
# The original pairs of triangles are a single sheet per pitch. Reuse
# their ridge, run and board spacing on both sides, regardless of winding.
func carport(raw:Array,homes,meshes:Array):
	var frame=Transform3D(Basis(Vector3.UP,-.09395),Vector3(8886.9,68.11,7031.7))
	var v=raw[0].to_vector3_array()
	var n=raw[1].to_vector3_array()
	var c=raw[2].to_color_array()
	var keep=0
	var tiles=Kit.Body.new()
	var lining=Kit.Body.new()
	var local:PackedVector3Array=frame.affine_inverse()*v
	for i in range(0,v.size(),3):
		if absf(n[i].y)>.91 and absf(n[i].y)<.94 and local[i].length()<4.:
			var a:Vector3=local[i]
			var b:Vector3=local[i+1]
			var d:Vector3=local[i+2]
			var side=signf(a.x+b.x+d.x)
			var normal=Vector3(side*.42,1.,0.).normalized()
			var along=Vector3.BACK
			var up=normal.cross(along)*side
			var uv=[]
			for p in [a,b,d]:uv.append(Vector2(p.z,-p.dot(up)))
			tiles.face([a,b,d],normal,uv,0.,Kit.ink("bd8366"),[1.,1.,1.])
			# One sloping board for each strip. Only the triangle with two
			# eave corners creates the lining and its exposed cut ends.
			var apron=[]
			for p in [a,b,d]:
				if p.y<-.5:apron.append(p)
			if apron.size()==2:
				var z0=minf(apron[0].z,apron[1].z)
				var z1=maxf(apron[0].z,apron[1].z)
				var foot=Vector3((apron[0].x+apron[1].x)*.5,-.708,0.)
				var rise=-foot.normalized()
				var start=lining.v.size()
				var tone=.073*(1.+sin(8.9*z0+2.7*side))
				var run=foot.length()
				# Recessed tongue in each joint prevents seeing the lit tile
				# through the gap. End boards close the two gables.
				lining.box(Vector3(.0,-.044,z0),Vector3(run,-.002,z1),Kit.DRESSED,Kit.ink("846c50"),.68)
				lining.box(Vector3(.0,-.068,z0+.004),Vector3(run,-.044,z1-.004),Kit.DRESSED,Kit.ink("c6ac86").darkened(tone),.78)
				if absf((z0+z1)*.5)>2.48:
					var edge=z1 if z1>0. else z0-.051
					# Positive pitch reverses the board's longitudinal axis.
					# Mirror its gable trim too, or it lands one course in.
					if side>0.:edge=z0+z1-edge-.051
					lining.box(Vector3(-.016,-.119,edge),Vector3(run+.013,.005,edge+.051),Kit.DRESSED,Kit.ink("ae936b"),.91)
				var basis=Basis(rise,normal,along*side*-1.)
				for j in range(start,lining.v.size()):
					var p=lining.v[j]
					if side>0.:p.z=z0+z1-p.z
					lining.v[j]=foot+basis*p
					lining.n[j]=basis*lining.n[j]
			continue
		for j in range(i,i+3):
			v[keep]=v[j]
			n[keep]=n[j]
			c[keep]=c[j]
			keep+=1
	v.resize(keep)
	n.resize(keep)
	c.resize(keep)
	raw[0]=v.to_byte_array()
	raw[1]=n.to_byte_array()
	raw[2]=c.to_byte_array()
	for pair in [[tiles,1],[lining,0]]:
		if not pair[0].v.is_empty():meshes.append([Kit._turn(pair[0],frame.basis),homes.slot+pair[1],null,frame.origin])

func tiled_faces(raw:Array,homes,meshes:Array,at:Transform3D,palette:Array,slate:=false):
	var roof=Kit.Body.new()
	var v:PackedVector3Array=raw[0].to_vector3_array()
	var n:PackedVector3Array=raw[1].to_vector3_array()
	var c:PackedColorArray=raw[2].to_color_array()
	var local:PackedVector3Array=at.affine_inverse()*v
	var write=0
	for i in range(0,v.size(),3):
		var normal=at.basis.inverse()*n[i]
		# A second slope in these exports is the soffit. It is wound like
		# the outer slope, so using its normal alone also tiled the underside.
		var soffit=slate and c[i].to_html(false) in ["3a4c57","485a61","3f555d"]
		if slate and (soffit or c[i].to_html(false) in ["425663","48606a","52666e"]):
			for j in range(i,i+3):
				if soffit:n[j]=-n[j]
				c[j]=Color("c6b89f") if soffit else Color("97aab2")
		if not soffit and normal.y>.27 and normal.y<.98 and (v[i+2]-v[i]).cross(v[i+1]-v[i]).length()>2.:
			var along=Vector3.UP.cross(normal).normalized()
			var up=normal.cross(along)
			for j in range(i,i+3):
				var p=local[j]
				var st=Vector2(p.dot(along),p.dot(up))
				if slate:st*=Vector2(.18/.27,.205/.24)
				roof.corner(p,normal,st,1. if slate else 0.,Kit.ink(palette[4]),1.)
		else:
			for j in range(i,i+3):
				v[write]=v[j]
				n[write]=n[j]
				c[write]=c[j]
				write+=1
	if roof.v.is_empty():return
	v.resize(write)
	n.resize(write)
	c.resize(write)
	raw[0]=v.to_byte_array()
	raw[1]=n.to_byte_array()
	raw[2]=c.to_byte_array()
	meshes.append([Kit._turn(roof,at.basis),homes.slot+1,null,at.origin])

func door_glass(id:int,chunks:Array):
	if id not in [864,852,17650]:return
	var glass=chunks[2].to_color_array()
	for j in glass.size():
		glass[j]=Color(.0,.5,1.,.23) if id==864 else Color(.18,.107,.064,.32)
	chunks[2]=glass.to_byte_array()

func finish_door(id:int,chunks:Array):
	if not FRONT.has(id):return
	var paint=chunks[2].to_color_array()
	if id in [864,852,17650]:
		var at:Transform3D=frames[id]
		var local:PackedVector3Array=at.affine_inverse()*chunks[0].to_vector3_array()
		var normals=chunks[1].to_vector3_array()
		var door:float=FRONT[id][3]
		var face:float=FRONT[id][2]-.11
		var keep=0
		var fitted=false
		for i in range(0,local.size(),3):
			var p:Vector3=(local[i]+local[i+1]+local[i+2])/3.
			if paint[i].to_html(false)=="cda456" and absf(p.z-face)<.145 and absf(p.x-door)<.52:continue
			if absf(p.z-face)<.05 and absf(p.x-door)<.46 and p.y<2.22 and paint[i].to_html(false)!="cda456":
				if absf(local[i].y-local[i+1].y)>1.9 or absf(local[i].y-local[i+2].y)>1.9:
					fitted=true
					continue
			for j in range(i,i+3):
				local[keep]=local[j]
				normals[keep]=normals[j]
				paint[keep]=paint[j]
				keep+=1
		if fitted:
			local.resize(keep)
			normals.resize(keep)
			paint.resize(keep)
			var b=Kit.Body.new()
			var wood=Color(SHOPS[id][2])
			for side in [-1.,1.]:
				plank(b,door+.48*side,1.515,face,.083,1.331,.056,wood)
				plank(b,door+.241*side,.423,face+.041,.407,.706,.016,wood.darkened(.22))
				for edge in [-1.,1.]:
					plank(b,door+.241*side+.188*edge,.423,face+.056,.031,.707,.013,wood)
					plank(b,door+.241*side,.423+.338*edge,face+.056,.343,.031,.013,wood)
			for y in [.891,2.139]:plank(b,door,y,face,.875,.08,.056,wood)
			# Replace the flat horizontal latch with a vertical brass pull.
			var brass=Color("cda456")
			plank(b,door+.475,1.10,face+.12,.029,.285,.033,brass)
			for height in [.983,1.217]:
				plank(b,door+.475,height,face+.069,.038,.039,.093,brass)
			local.append_array(b.v)
			normals.append_array(Transform3D(at.basis,Vector3.ZERO)*b.n)
			paint.append_array(b.c)
			chunks[0]=(at*local).to_byte_array()
			chunks[1]=normals.to_byte_array()
	for i in paint.size():
		if paint[i].to_html(false)=="cda456":continue
		paint[i]=Color(SHOPS[id][2]).darkened(.14 if paint[i].get_luminance()<.37 else 0.)
	chunks[2]=paint.to_byte_array()

func windows(id:int,raw:Array,homes,meshes:Array):
	var at:Transform3D=frames[id]
	var local:PackedVector3Array=at.affine_inverse()*raw[0].to_vector3_array()
	var colour=raw[2].to_color_array()
	var body=Kit.Body.new()
	var parts={}
	for i in range(0,local.size()-5,6):
		var bounds=AABB(local[i],Vector3.ZERO)
		for j in range(i+1,i+6):bounds=bounds.expand(local[j])
		var w=maxf(bounds.size.x,bounds.size.z)
		var h=bounds.size.y
		var centre=bounds.get_center()
		if w>.98 and w<2.6 and h>1.30 and centre.y<2. and centre.z>4. and id in FRONT:
			for j in range(i,i+6):
				if id==864:
					colour[j]=Color(0.,(local[j].y-bounds.position.y)/h,1.,.23)
					local[j].z=FRONT[id][2]-.11
				else:colour[j]=Color(.035,.027,.018,.19)
			continue
		if id==864 and centre.y<2. and h>.69:
			# Side panes also look into the occupied dining room.
			for j in range(i,i+6):
				colour[j]=Color(0.,(local[j].y-bounds.position.y)/h,1.,.23)
			continue
		if w>1.25 or h<.69 or bounds.position.y<2.7 and id not in [426,17756,737]:continue
		if id==864:
			# Upper panes get one occupancy value each, stable at any camera angle.
			for j in range(i,i+6):
				var uv=(local[j].y-bounds.position.y)/h
				colour[j]=Color(0.,uv,(.68 if centre.z>4. else fposmod(float(i/6)*.618+.19,1.)),69./255.)
		var outward=Vector3.BACK*signf(centre.z) if bounds.size.x>bounds.size.z else Vector3.RIGHT*signf(centre.x)
		var u=Vector3.UP.cross(outward)
		var sill=centre-Vector3.UP*h*.5+outward*.12
		var room=Transform3D(Basis(u,Vector3.UP,outward),sill)
		Kit.add(parts,"window_curtain",room.scaled_local(Vector3(w,h/1.45,1.)))
		if id==864:continue # B17 already includes the white cross and sill.
		var trim=Kit.ink("795e45")
		# Return the lining down the recess and finish the outside sill.
		for dy in [-1.,1.]:
			var edge=centre+outward*.13+Vector3.UP*dy*(h*.5+.035)
			var depth=.21 if dy<0. else .117
			var dims=u.abs()*(w+.18)+outward.abs()*depth
			plank(body,edge.x,edge.y,edge.z,dims.x,.075,dims.z,Kit.ink("cdb997") if dy<0. else trim)
		for off in [-.48,0.,.48]:
			var p=centre+outward*.145+u*off*w
			plank(body,p.x,p.y,p.z,.039,h,.039,trim)
		var p=centre+outward*.172+Vector3.UP*h*.15
		plank(body,p.x,p.y,p.z,.048+absf(u.x)*w,.041,.048+absf(u.z)*w,trim)
	if id==864:raw[0]=(at*local).to_byte_array()
	raw[2]=colour.to_byte_array()
	if not body.v.is_empty():meshes.append([Kit._turn(body,at.basis),homes.slot,null,at.origin])
	if not parts.is_empty():meshes.append(["homes",at,parts,str(id)+"_curtains",null])

# The corner faces the other way from the retail frontage. Survey in
# building space, so a moved house keeps its gable, panes and bed.
const CROSS={
	"town/leaf/houses00.bin":{8684682:737},
	"town/leaf/houses01.bin":{6102537:17753,6154113:17756,6166154:17757,6179581:17758,6221460:17761,6249956:17762}}
# Shop-front paint is confined to the facade. The side and rear walls
# take the plaster specified for that shop's upper storey.
const COATS={17753:["5d8ba3","f1e4c6",-4.60],17756:["7d6b90","f4ead2",-4.54],
	17757:["94674c","f5efe0",-4.48],17758:["6b9672","ecdcb8",-4.48],
	17761:["5d8ba3","efdfbd",-4.53],17762:["bb604a","f4ead2",-4.53]}
func crossing(id:int,raw:Array,homes,meshes:Array):
	var at:Transform3D=frames[id]
	var local:PackedVector3Array=at.affine_inverse()*raw[0].to_vector3_array()
	var ink=raw[2].to_color_array()
	var b=Kit.Body.new()
	var timber=Kit.ink("72543c")
	for i in range(0,local.size(),3):
		var tri=[local[i],local[i+1],local[i+2]]
		var p:Vector3=(tri[0]+tri[1]+tri[2])/3.
		if COATS.has(id) and p.z>COATS[id][2]+.02 and ink[i].to_html(false)==COATS[id][0]:
			for j in range(i,i+3):ink[j]=Color(COATS[id][1])
		if id not in [737,17761,17762] or p.z> -4. or p.y<6.:continue
		if absf(tri[0].z-tri[1].z)>.01 or absf(tri[0].z-tri[2].z)>.01:continue
		tri.sort_custom(func(u,v):return u.x<v.x)
		var half:float=(tri[2].x-tri[0].x)*.5
		var rise:float=tri[1].y-tri[0].y
		if half<2. or rise<1.5:continue
		var left=tri[0]+Vector3.FORWARD*.046
		var right=tri[2]+Vector3.FORWARD*.046
		var tip=tri[1]+Vector3.FORWARD*.046
		var foot=(left+right)*.5
		beam(b,left,right,timber)
		beam(b,foot,tip,timber)
		beam(b,left.lerp(tip,.43),right.lerp(tip,.43),timber)
		for end in [left,right]:
			beam(b,end,tip,timber)
			beam(b,foot.lerp(end,.47),end.lerp(tip,.53),timber)
			beam(b,foot.lerp(end,.47),foot.lerp(tip,.43),timber)
	raw[2]=ink.to_byte_array()
	if id==17756:
		# Preserve the authored hood, pots and the roof flashing. Run
		# half-lapped brickwork up the exposed part of the flue only.
		for row in 26:
			var y=3.185+row*.093
			var half=.304
			var seam=.091 if row%2 else -.091
			for side in [-1.,1.]:
				var span=half+side*seam
				var tone=Kit.ink("bf896a").darkened(.015*((row+int(side)+2)%4))
				plank(b,-2.17+side*(half-span*.5),y,.627-half,span-.006,.086,.012,tone)
				plank(b,-2.17+side*(half-span*.5),y,.627+half,span-.006,.086,.012,tone)
				plank(b,-2.17-half,y,.627+side*(half-span*.5),.012,.086,span-.01,tone)
				plank(b,-2.17+half,y,.627+side*(half-span*.5),.012,.086,span-.01,tone)
		herbs(b,at,meshes)
		var parts={}
		var dice=RandomNumberGenerator.new()
		dice.seed=id
		homes._eave(Vector3(-3.07,2.85,-4.70),Vector3(-3.07,2.85,4.62),Vector3.LEFT,Vector3(-1,1,0).normalized(),Kit.ink("aa785e"),parts,dice,{},0.)
		meshes.append(["homes",at,parts,"17756_eaves",null])
	if not b.v.is_empty():meshes.append([Kit._turn(b,at.basis),homes.slot,null,at.origin])

func beam(b,p:Vector3,q:Vector3,wood:Color,face:=Vector3.BACK,web:=.104,depth:=.094):
	var u=(q-p).normalized()
	var basis=Basis(u,face.cross(u),face)
	var start=b.v.size()
	b.box(Vector3(0,-.5*web,-.5*depth),Vector3(p.distance_to(q),.5*web,.5*depth),Kit.DRESSED,wood)
	for j in range(start,b.v.size()):
		b.v[j]=p+basis*b.v[j]
		b.n[j]=basis*b.n[j]

func herbs(b,at,meshes):
	# Existing walk ends within 2 cm of half the wall. Keep the stone
	# edging on the remaining land, from local z 1.08 to 4.42.
	var parts={}
	var dice=RandomNumberGenerator.new()
	dice.seed=17756
	var leaves=Kit.Leaves.new()
	leaves.turn=at.basis
	for j in 6:
		var z=1.08+(j+.5)*.556
		var top=.57+.064*z
		var stone=Kit.tone(Kit.ink("cfbca2"),dice,.035)
		plank(b,-3.334,top-.214,z,.092,.428,.548,stone)
		plank(b,-3.005,top-.126,z,.568,.192,.556,Kit.ink("624834"))
		if j==0 or j==5:
			plank(b,-3.005,top-.214,z+(.228 if j else -.228),.557,.428,.09,stone)
		for k in 32:
			var p=Vector3(-3.02+dice.randf_range(-.18,.18),top+.055+.082*sin(j*2.55),z+dice.randf_range(-.21,.21))
			leaves.cluster(p,Vector3.UP,dice.randf_range(.19,.34),dice.randf_range(.5,.94),dice)
		var root=Vector3(-2.86,top+dice.randf_range(.055,.144),z)
		var pose=Transform3D(Basis(Vector3.UP,-PI*.5).scaled_local(Vector3(dice.randf_range(.41,.59),dice.randf_range(.7,1.),.86)),root)
		Kit.add(parts,"window_flowers",pose)
	meshes.append(["homes",at,leaves.data,"17756_leaf",null])
	meshes.append(["homes",at,parts,"17756_blossom",null])

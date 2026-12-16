extends RefCounted
## Disposable opening studies. All coordinates are screen space. Nothing
## lands on, queries or changes parcels, furniture or staff.
const LEAF = preload("res://assets/effects/opening_leaf.png")
var take = "birds"

func _init():
	for option in OS.get_cmdline_user_args():
		if option in ["--birds","--dawn","--rain","--menu"]:take = option.substr(2)

func travel(t:float) -> float:
	return smoothstep(2.82,5.82,t)

func offset(v:Vector2,t:float) -> Vector2:
	if take=="birds":return Vector2(0,v.y*1.16*(1.0-travel(t)))
	if take=="rain":return Vector2(0,v.y*.27*(1.0-smoothstep(2.45,5.75,t)))
	return Vector2.ZERO

func hidden(t:float) -> bool:
	return t>0 and t<{"birds":3.18,"dawn":1.34,"rain":1.76,"menu":3.08}[take]

func band(c,v:Vector2,a:Color,b:Color):
	c.draw_polygon(PackedVector2Array([Vector2.ZERO,Vector2(v.x,0),v,Vector2(0,v.y)]),PackedColorArray([a,a,b,b]))

func glow(c,m,p:Vector2,r:float,col:Color):
	c.draw_texture_rect(m,Rect2(p-Vector2.ONE*r,Vector2.ONE*2*r),false,col)

func oval(c,p:Vector2,r:Vector2,col:Color,rot=0.0):
	c.draw_set_transform(p,rot,Vector2(1.0,r.y/r.x))
	c.draw_circle(Vector2.ZERO,r.x,col,true,-1,true)
	c.draw_set_transform_matrix(Transform2D.IDENTITY)

func spark(c,p:Vector2,r:float,col:Color):
	var pts = PackedVector2Array()
	for i in 8:pts.append(p+Vector2.from_angle(i*PI/4.0)*r*(1.0 if i%2==0 else .25)*Vector2(.71,1))
	c.draw_colored_polygon(pts,col)

func bird(c,p:Vector2,scale:float,bank:float,phase:float):
	var ink = Color("344d54")
	var lift = sin(phase)
	var tip = sin(phase-.68)
	c.draw_set_transform(p,bank,Vector2.ONE*scale)
	for side in [-1,1]:
		var flap = lift*(.76 if side==-1 else 1.0)
		var base = -6.0-19.0*flap
		var wingtip = Vector2(-25+7*lift,-8-15*flap-22*tip)
		var elbow = Vector2(5,base)
		if side==1:
			c.draw_colored_polygon(PackedVector2Array([Vector2(-6,-2),Vector2(-33,-8),Vector2(-20,0),Vector2(-32,7),Vector2(-5,1)]),ink)
			c.draw_circle(Vector2(3,0),9,ink)
			c.draw_circle(Vector2(13,-3),7,ink)
			c.draw_colored_polygon(PackedVector2Array([Vector2(17,-5),Vector2(26,-3),Vector2(17,0)]),Color("e59c52"))
			c.draw_colored_polygon(PackedVector2Array([Vector2(-15,0),Vector2(16,-2),Vector2(8,7),Vector2(0,8)]),Color("fff2d7"))
			c.draw_circle(Vector2(14,0),3,Color("ce7043"))
			c.draw_circle(Vector2(15,-5),1.35,Color.WHITE)
		var tint = ink if side==1 else Color("64828a")
		var joint = Vector2(0,-2)
		if side<0:
			wingtip+=Vector2(16,-5)
			elbow+=Vector2(7,-5)
			joint+=Vector2(6,0)
		c.draw_line(joint,elbow,tint,9,true)
		c.draw_colored_polygon(PackedVector2Array([elbow+Vector2(5,0),wingtip,elbow+Vector2(-7,1)]),tint)
		c.draw_line(elbow,wingtip,tint,1.7,true)
	c.draw_set_transform_matrix(Transform2D.IDENTITY)

func birds(c,v,t):
	var h = minf(v.x,v.y)
	for i in [2,1,0]:
		var q = (t-1.36-i*.26)/3.38
		if q<0 or q>1:continue
		var x = -.13+1.29*q
		var y = .43+.14*sin(q*TAU*1.16-.58)+.071*i+.10*q
		var scale = h/850.0*(1.0+.52*sin(q*PI))*(1.0-.21*i)
		var beat = 20*t+i*2.5
		var glide = smoothstep(.25,.43,q)*(1.0-smoothstep(.57,.71,q))
		bird(c,v*Vector2(x,y),scale,.33*cos(q*TAU*1.16-.58),lerpf(sin(beat),.8,glide)*1.62)
		if i==0:
			c.draw_set_transform(v*Vector2(x,y)+Vector2(27,4).rotated(.33*cos(q*TAU*1.16-.58))*scale,.68+.19*sin(13*t))
			c.draw_texture_rect_region(LEAF,Rect2(-3*scale,-3*scale,29*scale,29*scale), Rect2(256,256,128,128))
			c.draw_set_transform_matrix(Transform2D.IDENTITY)

func dawn(c,v,t,m):
	var h = minf(v.x,v.y)
	var dark = 1.0-smoothstep(2.65,5.58,t)
	var opaque = 1.0-smoothstep(1.77,3.45,t)
	var alpha = maxf(opaque,dark*.63)
	if t>=5.82:return
	var upper = Color("192746").lerp(Color("965680"),1.0-dark)
	var lower = Color("515686").lerp(Color("ffc583"),1.0-dark)
	band(c,v,Color(upper,alpha),Color(lower,maxf(opaque,dark*.49)))
	for i in 97:
		var p = v*Vector2(fposmod(i*.61803+.05,1.0),fposmod(i*.761+.13,1.0)*.91-.14*travel(t))
		var power = (.6+.39*sin(t*3+i*2.31))*dark
		if i%6==0:spark(c,p,h*.008,Color(1,.92,.64,power))
		else:c.draw_circle(p,h*.0018,Color(.98,.95,.85,power),true,-1,true)
	var moon = v*Vector2(.80,.23-.41*smoothstep(1.5,3.8,t))
	glow(c,m,moon,h*.18,Color(1,.83,.51,.28*dark))
	# Two offset arcs form a slim moon.
	var outer = PackedVector2Array()
	for j in 45:outer.append(moon+Vector2.from_angle(lerpf(-1.62,-5.95,j/44.0))*h*.057)
	var a0 = outer[44]
	var a1 = outer[0]
	for j in range(1,28):outer.append(a0.bezier_interpolate(moon+Vector2(-.42,.42)*h*.057,moon+Vector2(-.54,-.3)*h*.057,a1,j/28.0))
	c.draw_colored_polygon(outer,Color(1,.94,.74,dark))
	var q = clampf((t-1.2)/1.93,0,1)
	var path = v*Vector2(.09+.84*q,.12+.33*q-.19*sin(q*PI))
	var fade = sin(q*PI)
	if fade>.01:
		for i in 28:
			var u = maxf(0,q-i*.007)
			var p = v*Vector2(.09+.84*u,.12+.33*u-.19*sin(u*PI))
			c.draw_circle(p,h*.003*(1-i/29.0),Color(1,.86,.46,fade*(1-i/29.0)),true,-1,true)
		glow(c,m,path,h*.055,Color(1,.72,.27,fade*.62))
		spark(c,path,h*.025,Color(1,1,.88,fade))
	var rise = smoothstep(2.50,5.64,t)
	var amber = sin(rise*PI)
	var sun = v*Vector2(.06+.5*rise,.65-.96*rise)
	glow(c,m,sun,h*.76,Color(1,.69,.27,amber*.61))
	glow(c,m,sun,h*.28,Color(1,.92,.65,amber*.73))
	for i in 6:
		var p = sun+Vector2(i*32-90,0)
		var d = Vector2(.1+.23*i,1.0)*v.y*1.42
		c.draw_colored_polygon(PackedVector2Array([p,p+d,p+d+Vector2(v.x*.08,0)]),Color(1,.9,.54,.082*amber))

func rain(c,v,t,m):
	if t>=5.8:return
	var h = minf(v.x,v.y)
	var wet = 1.0-smoothstep(2.7,5.27,t)
	var glass = 1.0-smoothstep(2.02,4.29,t)
	var overcast = maxf(wet*.42,glass)
	band(c,v,Color(.31,.47,.59,overcast),Color(.78,.88,.88,maxf(glass,.26*wet)))
	var bow = sin(PI*smoothstep(1.68,5.7,t))
	var sun = v*Vector2(.83,.23-.36*smoothstep(2.8,5.68,t))
	glow(c,m,sun,h*.56,Color(1,.97,.68,bow*.66))
	c.draw_circle(sun,h*.045,Color(1,1,.91,bow),true,-1,true)
	if bow>.001:
		var hues = ["fa9488","ffbe76","ffef98","97ddae","84cfe9","a9abdd"]
		for j in 6:
			c.draw_arc(v*Vector2(.29,1.05-.52*smoothstep(2.0,5.4,t)),v.x*(.516-.010*j),PI,TAU,100,Color(Color(hues[j]),bow*.50),v.x*.0108,true)
	for i in 142:
		var d = fposmod(i*.618,1.0)
		var y = fposmod(i*.35+t*(.64+.76*d),1.28)-.16
		var p = v*Vector2(fposmod(i*.733-.121*y-.13*t,1.22)-.11,y)
		c.draw_line(p,p+Vector2(-.14,1)*h*(.014+.042*d),Color(.91,.98,1,wet*(.28+.42*d)),.8+1.25*d,true)
	for j in 41:
		var q = fposmod(j*.73+t*.89,1.0)
		var p = v*Vector2(fposmod(j*.569+.12,1.0),.69+.31*fposmod(j*.653,1.0))
		c.draw_set_transform(p,0,Vector2(1,.32))
		c.draw_arc(Vector2.ZERO,h*(.003+.036*q),0,TAU,28,Color(.96,.99,1,.8*wet*(1-q)),1.9,true)
	c.draw_set_transform_matrix(Transform2D.IDENTITY)
	# Individual beads on glass drain down at different times.
	for i in 47:
		var d = fposmod(i*.747,1.0)
		var q = smoothstep(.85+d*2.8,2.04+d*2.8,t)
		var p = v*Vector2(fposmod(i*.391+.032,1.0)+.002*sin(i+13*t),fposmod(i*.567+.07,1.0)+q*q*1.18)
		var r = h*(.004+.013*d)
		if p.y>v.y+r:continue
		var a = wet*(.62+.28*d)
		if q>.15:c.draw_line(p,p-Vector2(0,minf(v.y*q*q,r*9)),Color(.9,.97,1,.16*a),r*.72,true)
		oval(c,p+Vector2(0,1.8),Vector2(r,r*1.22),Color(.11,.28,.39,.39*a))
		oval(c,p-Vector2(0,1.0),Vector2(r*.89,r*1.14),Color(.83,.95,.99,.58*a))
		c.draw_arc(p,r*.8,.65,2.16,10,Color(1,1,1,.83*a),maxf(1,r*.157),true)
		c.draw_circle(p-Vector2(r*.33,r*.52),r*.24,Color(1,1,1,.97*a),true,-1,true)

func pastry(c,p:Vector2,k:float,t:float):
	oval(c,p+Vector2(0,58)*k,Vector2(144,54)*k,Color("d9bc94"))
	oval(c,p+Vector2(0,49)*k,Vector2(148,55)*k,Color("97b3a0"))
	oval(c,p+Vector2(0,44)*k,Vector2(145,55)*k,Color("fffefa"))
	oval(c,p+Vector2(0,46)*k,Vector2(122,42)*k,Color("cde2cd"))
	for j in 3:
		var base = p+Vector2((j-1)*3,23-j*21)*k
		oval(c,base+Vector2(0,12*k),Vector2(97,38)*k,Color("a25b38"))
		oval(c,base+Vector2(0,6*k),Vector2(97,38)*k,Color("edb565"))
		oval(c,base,Vector2(96,36)*k,Color("cd8037"))
		oval(c,base-Vector2(0,2*k),Vector2(92,32)*k,Color("f2b34c"))
	oval(c,p-Vector2(3,21)*k,Vector2(69,24)*k,Color("b95a27"))
	for i in 3:
		var syrup = p+Vector2(i*29-31,-5)*k
		var tip = syrup+Vector2(0,16+i%2*22)*k
		c.draw_line(syrup,tip,Color("b95a27"),11*k,true)
		c.draw_circle(tip,5.5*k,Color("b95a27"),true,-1,true)
	oval(c,p-Vector2(2,34)*k,Vector2(30,13)*k,Color("ffe578"),-.14)
	oval(c,p-Vector2(2,39)*k,Vector2(29,12)*k,Color("fff3ad"),-.14)
	for i in 9:
		var berry = p+Vector2(57+22*cos(i*2.25)+i*3,34+sin(i*2.2)*12)*k
		c.draw_circle(berry,9*k,Color("4a526b"),true,-1,true)
		c.draw_circle(berry-Vector2(2,3)*k,3.0*k,Color("919aaa"),true,-1,true)
	for i in 3:
		oval(c,p+Vector2(-57+i*8,-48)*k,Vector2(22,8)*k,Color("759846"),.7+i*.91)
	for i in 3:
		var stream = PackedVector2Array()
		for j in 16:stream.append(p+Vector2(-22+25*i+6*sin(j*.41+t*4+i),-67-j*3)*k)
		c.draw_polyline(stream,Color(.59,.41,.27,.33),2.8*k,true)

func menu(c,v,t,font):
	var q = smoothstep(3.32,5.51,t)
	if q>=1:return
	var h = minf(v.x,v.y)
	var y = v.y*(1.09-1.71*q)
	var bend = sin(q*PI)
	var lip = minf(.44*v.y,v.y*1.5*q)
	var shadow = PackedVector2Array()
	var front = PackedVector2Array([Vector2(-2,-v.y),Vector2(v.x+2,-v.y)])
	var back = PackedVector2Array()
	for j in 49:
		var f = 1.0-j/48.0
		var pos = Vector2((v.x+4)*f-2,y+v.y*bend*(.24-.43*f+.074*sin(PI*f)))
		shadow.append(pos+Vector2(0,12*bend))
		front.append(pos)
		back.append(pos)
	if back[-1].y+12*bend>0:
		c.draw_colored_polygon(PackedVector2Array([Vector2(-2,-v.y),Vector2(v.x+2,-v.y)])+shadow,Color(.13,.12,.07,.24))
		c.draw_colored_polygon(front,Color("fff3d8"))
	var top = -1.71*q*v.y
	for side in [.037,.963]:
		c.draw_line(Vector2(side*v.x,0),Vector2(side*v.x,top+v.y),Color("dabe8b"),2,true)
	for j in 23:
		var at = Vector2((j+.5)*v.x/23.0,top+v.y*.046)
		c.draw_circle(at,h*.011,Color("856447"),true,-1,true)
		c.draw_line(at+Vector2(0,2),at-Vector2(0,h*.072),Color("3d6957"),h*.011,true)
	var reveal = smoothstep(1.48,2.65,t)
	var pos = Vector2(v.x*.5,top+v.y*(.73-.19*reveal))
	var k = h/765.0*(.82+.28*reveal)
	pastry(c,pos,k,t)
	if reveal>0:
		var baseline = pos.y-155*k
		c.draw_string(font,Vector2(0,baseline), "Morning Special",HORIZONTAL_ALIGNMENT_CENTER,v.x,int(42*k),Color(.21,.34,.24,reveal))
		c.draw_string(font,Vector2(0,pos.y+164*k),"Honey Pancakes",HORIZONTAL_ALIGNMENT_CENTER,v.x,int(29*k),Color(.52,.30,.14,reveal))
		for side in [-1,1]:
			spark(c,pos+Vector2(side*186,-47)*k,17*k,Color(.94,.56,.18,reveal))
			spark(c,pos+Vector2(side*209,4)*k,8*k,Color(.94,.56,.18,reveal))
	if bend>.001:
		var underside = PackedVector2Array()
		for i in 49:
			var f = i/48.0
			underside.append(back[48-i]-Vector2(0,lip*bend*(.19+.48*f)))
		c.draw_colored_polygon(back+underside,Color("eedab3"))
		c.draw_polyline(underside,Color("fff9e8"),4,true)
		c.draw_polyline(back,Color("ceae7d"),1.8,true)

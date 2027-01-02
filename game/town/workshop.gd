extends RefCounted
# Authored assets are in local metres. Only trim the known cap faces,
# retaining all handles, dye surfaces, tools, plinths and furniture bounds.
const VATS="四口染缸"
const BARRELS="两口染缸"
const OVEN="大烤炉_A"
const BREAD={"面包斜架_A@叶":[2204,62,42],"货架_bread":[2304,88,24],"货桌_bread":[1288,88,13],"柜台_bread":[336,88,3]}
const CRUST={4129:"cd7f36",62:"b46928",4127:"a95826",4128:"cd8840",1966:"cb8940",4130:"e1b468"}
var loaves=[]
# Work from the original rolls' centres and bases, including both ranks of
# the slanted display. Refuse to retessellate an unrecognised asset.
func separate_bread(arrays,key):
	var p=arrays[Mesh.ARRAY_VERTEX]
	var slots=arrays[Mesh.ARRAY_TEX_UV2]
	var size=BREAD[key]
	if p.size()!=size[0]:return
	var i=0
	while i<p.size():
		var slot=int(slots[i].x)
		if not CRUST.has(slot):
			i+=1
			continue
		var box=AABB(p[i],Vector3.ZERO)
		var stride=24 if slot==4129 else size[1]
		if i+stride>p.size():return
		for j in range(i+1,i+stride):
			if int(slots[j].x)!=slot:return
			box=box.expand(p[j])
		if box.size.x>(.30 if slot==4129 else .205) or box.size.y>.128 or box.size.z>.202:return
		loaves.append([box,Color(CRUST[slot])])
		i+=stride
	if loaves.size()!=size[2]:return
	var keep=PackedInt32Array()
	for idx in arrays[Mesh.ARRAY_INDEX]:
		if not CRUST.has(int(slots[idx].x)):keep.append(idx)
	arrays[Mesh.ARRAY_INDEX]=keep
	active=true

func bread():
	for j in loaves.size():
		var box=loaves[j][0]
		var phase=j*4.9+box.position.x*12.+box.position.y*7.
		var origin=box.get_center()-Vector3.UP*box.size.y*.5
		var r=box.size*.5
		var long_roll=box.size.x>.22
		if long_roll:r=Vector3(.122,.035,.049)
		var color=loaves[j][1].lightened(.05*sin(phase))
		var ring=[]
		# The scoring is cut into the dome and exposes lighter crumb.
		for k in 12:
			var t=k/11.
			var angle=t*1.87-.30
			var next=[]
			var shades=[]
			for i in 32:
				var a=TAU*i/32.
				var u=cos(a)*cos(angle)
				var v=sin(a)*cos(angle)
				var cut=absf(u+.26*v)
				if long_roll:cut=absf(fposmod(u+.16*v+.24,.48)-.24)
				elif j%3==0:cut=minf(cut,absf(v-.2*u))
				else:cut=absf(cut-.31)
				var opening=(1.-smoothstep(.024,.131,cut))*(1.-smoothstep(.55,.88,Vector2(u,v).length()))
				var h=box.size.y*((sin(angle)+.29552)/1.29552-.144*opening)
				var pos=Vector3(r.x*u*(.96+.035*cos(phase)),h*(.86+.08*sin(phase)),r.z*v*(.87+.09*cos(phase)))
				next.append(origin+pos.rotated(Vector3.UP,(.26 if long_roll else .55)*sin(phase)))
				shades.append(color.darkened(.2*(1.-t)).lerp(Color("f9c980"),opening*.78))
			if k>0:
				for i in 32:
					var l=(i+1)%32
					var tint=shades[i].lerp(shades[l],.5)
					if k==11:_triangle(ring[i],ring[l],next[0],tint)
					else:quad(ring[i],ring[l],next[l],next[i],tint)
			else:
				for i in 32:_triangle(origin,next[(i+1)%32],next[i],color.darkened(.3))
			ring=next

static func applies(region,id,key):
	return (region=="maple" and id=="10213" and key in [VATS,BARRELS]) or (region=="oldcity" and id=="5491" and (key==OVEN or BREAD.has(key)))

var surface=SurfaceTool.new()
var active=false

func open_mouth(arrays,key):
	if BREAD.has(key):
		separate_bread(arrays,key)
		return
	var points=arrays[Mesh.ARRAY_VERTEX]
	var ids=arrays[Mesh.ARRAY_INDEX]
	var mats=arrays[Mesh.ARRAY_TEX_UV2]
	var expected={VATS:[2668,400],BARRELS:[3236,220],OVEN:[96,14]}[key]
	if points.size()!=expected[0]:return
	var keep=PackedInt32Array()
	for i in range(0,ids.size(),3):
		var a=ids[i]
		var b=ids[i+1]
		var c=ids[i+2]
		var slot=int(mats[a].x)
		if key==VATS and slot>=2528 and slot<=2531:continue
		if key==BARRELS and slot in [630,635]:continue
		if key==OVEN:
			if slot==3268:continue
			if slot==614 and minf(points[a].z,minf(points[b].z,points[c].z))>.549:continue
		elif slot==(1915 if key==VATS else 629):
			var rim=.55 if key==VATS else .72
			if minf(points[a].y,minf(points[b].y,points[c].y))>rim-.001:continue
		keep.append(a)
		keep.append(b)
		keep.append(c)
	if ids.size()-keep.size()!=expected[1]*3:return
	arrays[Mesh.ARRAY_INDEX]=keep
	active=true

func _triangle(a,b,c,tint,heat=0.,seed=0.):
	var n=(c-a).cross(b-a).normalized()
	surface.set_normal(n)
	surface.set_color(tint.srgb_to_linear())
	surface.set_uv(Vector2(heat,seed))
	surface.add_vertex(a)
	surface.add_vertex(b)
	surface.add_vertex(c)

func quad(a,b,c,d,tint,heat=0.,seed=0.):
	_triangle(a,b,c,tint,heat,seed)
	_triangle(a,c,d,tint,heat,seed)

func vats(small):
	var segments=40 if small else 22
	var radius=.216 if small else .414
	var height=.55 if small else .72
	var tint=Color("67402e") if small else Color("8b593d")
	var centres=[-.85,-.28333,.28333,.85] if small else [-.432,.432]
	for x in centres:
		var origin=Vector3(x,height,0)
		for j in segments:
			var v=Vector3.BACK.rotated(Vector3.UP,TAU*j/segments)
			var w=Vector3.BACK.rotated(Vector3.UP,TAU*(j+1)/segments)
			var a=origin+v*radius
			var b=origin+w*radius
			var c=origin+w*(radius-.032)
			var d=origin+v*(radius-.032)
			var down=Vector3.DOWN*(.04 if small else .018)
			var level=origin+down
			var dye=Color(["304a83","3f619c","547cb2","91a9cf"][centres.find(x)]) if small else Color("263e81" if x<0. else "9b273a")
			var e=level+v*(radius-.048)
			var f=level+w*(radius-.048)
			_triangle(level,e,f,dye,-1.,x)
			quad(e,f,c+down*.82,d+down*.82,dye.darkened(.21),-1.,x)
			quad(a,b,c,d,tint.lightened(.06+.025*sin(j*2.)))
			quad(d,c,c+down*.82,d+down*.82,tint.darkened(.36))
			if not small:
				var band=Vector3.DOWN*.041
				a+=v*.004
				b+=w*.004
				quad(a,b,b+band,a+band,Color("684132").lightened(.028*cos(j)))

func front(y,t):
	return Vector3(.35*cos(t),y+.222*sin(t),.55)

func brick(a,b,c,d,tint,depth):
	var offset=Vector3.BACK*depth
	quad(a+offset,b+offset,c+offset,d+offset,tint)
	for edge in [[a,b],[b,c],[c,d],[d,a]]:
		quad(edge[0],edge[1],edge[1]+offset,edge[0]+offset,tint.darkened(.19))

func hearth():
	# Recess the fire into a vaulted firebox, in the 70 cm opening.
	var umber=Color("3d201d")
	var ash=Color("64423a")
	var mortar=Color("ac7b66")
	var sill=.992
	var shoulder=1.165
	var step=PI/32.
	var back=Vector3.FORWARD*.49
	for i in 32:
		var p=front(shoulder,i*step)
		var q=front(shoulder,(i+1)*step)
		quad(p,q,q+back,p+back,umber,.13)
		_triangle(Vector3(0,shoulder,.06),q+back,p+back,umber,.16)
		quad(p,q,Vector3(q.x,1.75,.55),Vector3(p.x,1.75,.55),mortar)
	for side in [-1.,1.]:
		var foot=Vector3(.35*side,sill,.55)
		var edge=Vector3(.35*side,shoulder,.55)
		quad(foot,edge,edge+back,foot+back,ash,.26)
		quad(foot,Vector3(.8*side,sill,.55),Vector3(.8*side,1.75,.55),Vector3(.35*side,1.75,.55),mortar)
	quad(Vector3(-.8,.85,.55),Vector3(.8,.85,.55),Vector3(.8,sill,.55),Vector3(-.8,sill,.55),mortar)
	quad(Vector3(-.35,sill,.06),Vector3(.35,sill,.06),Vector3(.35,shoulder,.06),Vector3(-.35,shoulder,.06),umber,.4)
	quad(Vector3(-.35,sill,.55),Vector3(.35,sill,.55),Vector3(.35,sill,.06),Vector3(-.35,sill,.06),ash,.42)
	# Segment the arch into fired clay voussoirs with recessed joints.
	for i in 13:
		var a=PI*i/13.+.006
		var b=PI*(i+1)/13.-.006
		var tint=Color("b6694c").lightened(.045*sin(3.2*i+1.))
		var p=front(shoulder,a)
		var q=front(shoulder,b)
		var u=Vector3(.475*cos(b),shoulder+.348*sin(b),.55)
		var v=Vector3(.475*cos(a),shoulder+.348*sin(a),.55)
		brick(p,q,u,v,tint,.052 if i==6 else .043)
	for row in 10:
		var y=.85+row*.09
		for j in range(-5,5):
			var x=.21*j+.105*(row%2)
			var half=0.
			if row>0 and row<=3:half=.35
			if row>3 and row<=5:half=.347
			var a=maxf(-.8,x)
			var b=minf(.8,x+.21)
			if half>0.:
				if a<0.:b=minf(b,-half)
				else:a=maxf(a,half)
			if b-a<.014:continue
			var tint=Color("995d4a").lightened(.035+.036*sin(row*32.+j*8.))
			brick(Vector3(a+.003,y+.003,.55),Vector3(b-.003,y+.003,.55),Vector3(b-.003,y+.087,.55),Vector3(a+.003,y+.087,.55),tint,.012)
	for sign_x in [-1.,1.]:
		for i in 2:
			var a=Vector3(.35*sign_x,sill+.086*i,.5625)
			var b=a+Vector3.RIGHT*.121*sign_x
			brick(a,b,b+Vector3.UP*.081,a+Vector3.UP*.081,Color("bd7656"),.029)
	var ledge=Vector3(-.515,.936,.563)
	brick(ledge,ledge+Vector3.RIGHT*1.03,ledge+Vector3(1.03,.055,0),ledge+Vector3.UP*.055,Color("8b7362"),.028)
	# Overlapping split logs under the ember bed.
	for i in 3:
		var p=Vector3(-.242+.019*i,1.028,.21+.09*i)
		for j in 9:
			var a=Vector3.UP.rotated(Vector3.RIGHT,j*TAU/9.)*.036
			var b=Vector3.UP.rotated(Vector3.RIGHT,(j+1)*TAU/9.)*.036
			var end=p+Vector3(.49,.015*i,-.04)
			var tint=Color("59291b").lightened(.036*sin(j*6.9+i))
			quad(p+a,end+a,end+b,p+b,tint,.35)
			_triangle(p,p+b,p+a,tint)
			_triangle(end,end+a,end+b,tint)
	for i in 58:
		var p=Vector3(.275*sin(i*13.),1.017,.16+.32*fposmod(i*.453,1.))
		var r=.027+.014*cos(i*2.)
		for j in 6:
			_triangle(p+Vector3.BACK.rotated(Vector3.UP,j*TAU/6.)*r,p+Vector3.BACK.rotated(Vector3.UP,(j+1)*TAU/6.)*r,p+Vector3.UP*r*.55,Color("a53716"),.68+.62*sin(i),i)
	for i in 12:
		var x=(i-5.5)*.044
		var p=Vector3(x,1.021,.285+.085*sin(14.*i))
		var high=.069+.129*(1.-absf(x)*2.7)+.06*cos(15.*i)
		var scale_x=.031+.017*sin(i*8.)
		var ring=[]
		for k in 10:
			var t=k/9.
			var radius=scale_x*(.87+.32*sin(t*PI*2.))*pow(1.-t,.72)
			var curl=t*.04*sin(i*23.+t*6.)
			var mid=p+Vector3(curl,t*high,t*.03*cos(i*5.))
			var next=[]
			for j in 8:
				var dir=Vector3.BACK.rotated(Vector3.UP,j*TAU/8.)
				next.append(mid+dir*radius)
			if k>0:
				for j in 8:
					var l=(j+1)%8
					if k==9:_triangle(ring[j],ring[l],mid,Color.WHITE,2.,i)
					else:quad(ring[j],ring[l],next[l],next[j],Color.WHITE,2.,i)
			ring=next

func finish(mesh,key):
	if not active:return
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	if key==OVEN:hearth()
	elif BREAD.has(key):bread()
	else:vats(key==VATS)
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://town/workshop.gdshader")
	surface.set_material(mat)
	surface.commit(mesh)

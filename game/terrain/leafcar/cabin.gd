extends RefCounted
## Leaf town compact. Dimensions in the original body frame, front toward -Z.
## 10 is the clean cabin bit, 11 powers the dial with the running lights.
const BODY := "车身"
const WHEEL := "方向盘"
const DARK := "293839"
const PINE := "406357"
const IVORY := "f8eac9"
const SADDLE := "9b6543"
const BRASS := "bb9458"
const TAPE := "494943"

static func build(kit,level:int):
	if level>1:return
	for side in [-1.,1.]:
		restraint(kit,side,level)
		visor(kit,side,level)
		if level==0:
			seat(kit,side)
			mat(kit,side)
	accelerator(kit,level)
	dashboard(kit,level)
	steering(kit,level)

# Counterclockwise boundary in the local XY plane. Front faces +Z.
static func loop(w:float,h:float,r:float)->PackedVector3Array:
	var a:=PackedVector3Array()
	for i in 4:
		var o:=Vector3((w*.5-r)*(1 if i==0 or i==3 else -1),(h*.5-r)*(1 if i<2 else -1),0.)
		for j in 3:
			var t:=PI*.5*(i+j*.5)
			a.append(o+Vector3(cos(t),sin(t),0.)*r)
	return a

# The rear is recessed into the host. Side and lip are real surfaces.
static func panel(kit,p:Vector3,b:Basis,w:float,h:float,r:float,depth:float,lip:float,edge:String,face:String,m:int=1,light:int=10):
	var a:=loop(w,h,r)
	var d:=loop(w-lip*2.,h-lip*2.,r-lip)
	var seat:=p-b.z*depth
	var ridge:=p-b.z*lip
	for i in a.size():
		var j:=(i+1)%a.size()
		var l:=b*a[i]
		var u:=b*a[j]
		var v:=p+b*d[i]
		var z:=p+b*d[j]
		kit.tri(BODY,seat+l,ridge+l,ridge+u,edge,m,10)
		kit.tri(BODY,seat+l,ridge+u,seat+u,edge,m,10)
		kit.tri(BODY,ridge+l,v,z,edge,m,10)
		kit.tri(BODY,ridge+l,z,ridge+u,edge,m,10)
		kit.tri(BODY,p,z,v,face,m,light)

# Fine, flush surface inlay. w and h are half spans, with w x h facing out.
static func inset(kit,p:Vector3,w:Vector3,h:Vector3,c:String,m:int=2,light:int=10,part:String=BODY):
	kit.tri(part,p-w-h,p-w+h,p+w+h,c,m,light)
	kit.tri(part,p-w-h,p+w+h,p+w-h,c,m,light)

static func visor(kit,s:float,level:int):
	# Original folding shade has a 9.74 degree rise, six mm either side.
	var b:=Basis(Vector3.RIGHT,-.17)
	var o:=Vector3(.34*s,1.468,-.605)
	var pin:=o+b.z*(-.071)
	kit.rod(BODY,pin-Vector3.RIGHT*.164,pin+Vector3.RIGHT*.164,.008,"91684b",4,6,10)
	for along:float in [-.134,.145]:
		var clip:=pin+Vector3.RIGHT*(along*s)
		kit.rod(BODY,clip,clip+Vector3.UP*.051,.009,"998572",1,6,10)
	if level!=0:return
	var face:=Basis(Vector3.RIGHT,b.z,-b.y)
	# The sewn sleeve takes two unprinted folded parking cards on the driver side.
	var q:=o-b.y*.006
	var at:=q+b.z*.012
	panel(kit,at-b.y*.003,face,.285,.106,.012,.006,.002,"b6956f","d8bc95",2)
	if s>0.:
		var holder:=at-b.y*.005
		var twist:=face*Basis(Vector3.BACK,-.064)
		kit.box(BODY,holder+face.x*.036+face.y*.012,Vector3(.091,.063,.002),"faf1d3",2,twist,10)
		kit.box(BODY,holder+face.x*.063+face.z*.002+face.y*.005,Vector3(.066,.055,.0017),"a8cbc3",2,face,10)
		panel(kit,holder+face.z*.005-face.y*.016,face,.257,.052,.009,.008,.002,SADDLE,"ad8356",2)
	else:
		panel(kit,at-b.y*.007,face,.173,.082,.011,.006,.002,"79563f","b9ab8f",2)
		kit.box(BODY,at-b.y*.009+Vector3.RIGHT*.077,Vector3(.011,.035,.006),BRASS,4,face,10)

static func restraint(kit,s:float,level:int):
	# Parked belt, from B-post guide down to the floor reel, behind the door.
	var a:=Vector3(s*.576,1.197,.373)
	var c:=Vector3(s*.624,.354,.327)
	var axis:=(a-c).normalized()
	var right:=axis.cross(Vector3.BACK).normalized()
	var belt:=Basis(right,axis,right.cross(axis))
	kit.box(BODY,(a+c)*.5,Vector3(.0038,a.distance_to(c),.046),TAPE,7,belt,10)
	kit.rod(BODY,a-Vector3.RIGHT*s*.009,a+Vector3.RIGHT*s*.049,.029,DARK,1,8,10)
	kit.rod(BODY,c-Vector3.RIGHT*s*.016,c+Vector3.RIGHT*s*.075,.042,DARK,1,8,10)
	var socket:=Vector3(s*.059,.492,.079)
	var angle:=Basis(Vector3.RIGHT,-.24)
	kit.rod(BODY,socket,socket+Vector3.DOWN*.226,.012,DARK,3,5,10)
	kit.box(BODY,socket,Vector3(.041,.067,.052),DARK,3,angle,10)
	kit.box(BODY,socket+angle.y*.034,Vector3(.029,.007,.023),"bc4939",1,angle,10)
	if level!=0:return
	# Latch plate slides on the strap. Thin bright edge, dark overmould.
	var latch:=c.lerp(a,.43)
	kit.box(BODY,latch,Vector3(.013,.038,.063),"39393b",3,belt,10)
	kit.box(BODY,latch-belt.z*.044,Vector3(.006,.027,.036),"adaba2",4,belt,10)
	kit.box(BODY,latch-belt.z*.049,Vector3(.007,.012,.011),DARK,3,belt,10)
	kit.rod(BODY,a-Vector3.RIGHT*s*.007,a-Vector3.RIGHT*s*.013,.013,"a7a391",4,8,10)
	# The short second-row belts are stowed against the sloping shoulders.
	var r:=Vector3(.485*s,.907,1.092)
	var foot:=Vector3(.499*s,.52,.829)
	var along:=(r-foot).normalized()
	kit.box(BODY,r.lerp(foot,.5),Vector3(.006,r.distance_to(foot),.036),TAPE,7,Basis(Vector3.RIGHT,along,Vector3.RIGHT.cross(along)),10)
	kit.rod(BODY,r-Vector3.RIGHT*s*.023,r+Vector3.RIGHT*s*.012,.021,DARK,1,6,10)
	kit.rod(BODY,foot-Vector3.RIGHT*s*.027,foot+Vector3.RIGHT*s*.013,.026,DARK,1,6,10)
# Stitches follow the actual raised rolls. The 220 mrad axis and local
# offsets are measured from the front and rear cushion meshes, not eye points.
static func seat(kit,s:float):
	var tilt:=Basis(Vector3.RIGHT,.22)
	var back:=Basis(tilt.x,-tilt.y,-tilt.z)
	var bucket:=Vector3(.34*s,.73,.195)
	var top:=Basis(Vector3.RIGHT,-PI*.5)
	quilt(kit,bucket+back.z*.035,back,.080,.185)
	quilt(kit,Vector3(.34*s,.511,-.05),top,.084,.200)
	for sign_x:float in [-1.,1.]:
		var off:=Vector3.RIGHT*(.16*sign_x)
		var head:=bucket+off+back.z*.035
		var pad:=Vector3(.34*s,.511,-.05)+off*1.05
		piping(kit,head+back.z*.004,back,.149)
		piping(kit,pad+top.z*.004,top,.167)
	# Rolled upper seam of each headrest and the pocket in the back.
	var cap:=Vector3(.34*s,1.13,.33)
	var rim:=cap-tilt.z*.046
	kit.rod(BODY,rim-tilt.x*.082-tilt.y*.043,rim+tilt.x*.082-tilt.y*.043,.0024,"e1c398",7,5,10)
	var pocket:=Vector3(.34*s,.725,.25)+tilt.z*.069-tilt.y*.097
	panel(kit,pocket,tilt,.333,.185,.038,.014,.007,"946142","b57b4a",8)
	kit.rod(BODY,pocket-tilt.x*.149+tilt.y*.087,pocket+tilt.x*.149+tilt.y*.087,.005,"e2be85",7,6,10)
	var aft:=Vector3(.293*s,.526,.77)
	# The rear bench has wider rolls than the bucket seats.
	piping(kit,aft,top,.163)
	piping(kit,tilt*Vector3(.287*s,.9193,.7995),back,.121)

# Continuous padded cover over the original five raised rolls. Its return
# curves into the supporting foam at each end, including the front corners.
static func quilt(kit,o:Vector3,b:Basis,pitch:float,length:float):
	var rows:=[-length-.003,-length+.001,-length+.013,-length+.023,length-.023,length-.013,length-.001,length+.003]
	var depth:=[-.036,-.015,-.004,0.,0.,-.004,-.015,-.036]
	var gradient:=[-3.,-1.32,-.52,0.,0.,.52,1.32,3.]
	var grid:=PackedVector3Array()
	var normals:=PackedVector3Array()
	var across:=21
	for j in rows.size():
		for i in across:
			var dx:float=pitch*(i*.25-2.5)
			var curve:float=[-.006,.001,.004,.001][i%4]
			var slope:float=[0.,-.25,0.,.25][i%4]
			if i==0 or i==across-1:
				slope=1.3*signf(dx)
				curve=-.015
			grid.append(o+b*Vector3(dx,rows[j],curve+depth[j]))
			normals.append((b*Vector3(slope,gradient[j],1.)).normalized())
	for j in rows.size()-1:
		for i in across-1:
			var q:=j*across+i
			var u:=q+1
			var v:=q+across
			var r:=v+1
			var color:="bc8c5c" if i<4 or i>15 else "d3ab79"
			kit.smooth(BODY,grid[q],grid[v],grid[r],normals[q],normals[v],normals[r],color,7,10)
			kit.smooth(BODY,grid[q],grid[r],grid[u],normals[q],normals[r],normals[u],color,7,10)

static func piping(kit,o:Vector3,b:Basis,half:float):
	var along:=b.y*half
	kit.rod(BODY,o-along,o+along,.0024,"9a6445",8,5,10)
	for j in 13:
		var at:=o+b.y*half*(j-6)*.155+b.x*.005+b.z*.0011
		inset(kit,at,b.x*.00085,b.y*.0058,IVORY,7)

static func mat(kit,s:float):
	var up:=Basis(Vector3.RIGHT,-PI*.5)
	# Floor y=.272. Leave the wheel arch, rails and both pedals clear.
	var foot:=Vector3(.318*s,.278,-.517)
	panel(kit,foot,up,.431,.443,.042,.009,.004,"393835","575450",3)
	panel(kit,foot+Vector3.UP*.003,up,.395,.411,.036,.005,.002,"82755e","454648",7)
	for track in 8:
		var x:float=(track-3.5)*.038
		kit.box(BODY,foot+Vector3(x,.004,-.014),Vector3(.012,.003,.288),"565650",3,Basis.IDENTITY,10)

static func dashboard(kit,level:int):
	# Glovebox fills the formerly open space under the passenger dash.
	var face:=Basis(Vector3.RIGHT,-.09)
	var o:=Vector3(-.366,.663,-.727)
	kit.box(BODY,o+Vector3.FORWARD*.109,Vector3(.436,.14,.196),"746551",2,Basis.IDENTITY,10)
	panel(kit,o,face,.448,.148,.026,.043,.007,"514a3e","688479",1)
	panel(kit,o+face.z*.005,face,.431,.134,.021,.011,.005,"536d67","9ab19c",1)
	var latch:=o+face.y*.037+face.z*.009
	panel(kit,latch,face,.107,.033,.01,.008,.003,"4a5245",DARK,1)
	kit.rod(BODY,latch-face.x*.039,latch+face.x*.039,.008,BRASS,4,8,10)
	# Three original walnut tuning knobs sit just below a glass tuning scale.
	var scale:=Vector3(-.02,.9,-.691)
	panel(kit,scale,Basis.IDENTITY,.227,.034,.01,.024,.004,"875a3a",BRASS,6)
	panel(kit,scale+Vector3.BACK*.002,Basis.IDENTITY,.211,.025,.008,.004,.001,DARK,"234944",1)
	# Two round vents on the passenger side, one added on the driver side.
	for x in [-.55,-.30,.573]:
		var vent:=Vector3(x,.86,-.7)
		if x>0.:kit.rod(BODY,vent+Vector3.FORWARD*.002,vent+Vector3.BACK*.010,.04,BRASS,4,16,10)
		var step:=.0118 if x>0. else .0092
		kit.rod(BODY,vent+Vector3.FORWARD*.004,vent+Vector3.BACK*step,.033,DARK,3,16,10)
		if level==0:
			for j in 4:
				var height:float=(j-1.5)*.012
				var width:=sqrt(.033*.033-height*height)
				kit.box(BODY,vent+Vector3(0,height,step+.004),Vector3(width*1.89,.004,.008),"537068",1,Basis(Vector3.RIGHT,.27),10)
			kit.box(BODY,vent+Vector3(.006,.006,step+.009),Vector3(.014,.007,.007),"d3bc8c",1,Basis.IDENTITY,10)
	if level!=0:return
	for j in 23:
		var line:=scale+Vector3((j-11)*.008,.002,.0032)
		var tall:=.0055 if j%5==1 else .0027
		inset(kit,line,Vector3.RIGHT*.0007,Vector3.UP*tall,"efd09b",5,11)
	var needle:=scale+Vector3(-.023,.0,.0044)
	kit.box(BODY,needle,Vector3(.003,.021,.002),"c24f3b",1,Basis.IDENTITY,10)
	for j in 3:
		var x:float=-.10+.08*j
		var p:=Vector3(x,.855,-.678)
		kit.rod(BODY,p,p+Vector3.BACK*.002,.012,"916141",6,10,10)
		var axis:=Basis(Vector3.BACK,(j-1)*.68)
		kit.box(BODY,p+axis.y*.007+Vector3.BACK*.002,Vector3(.002,.008,.002),IVORY,1,axis,10)
	# Defroster channels run along the front deck, behind the instruments.
	for s in [-1.,1.]:
		var p:=Vector3(.34*s,.966,-.899)
		var top:=Basis(Vector3.RIGHT,-PI*.5)
		panel(kit,p,top,.367,.039,.011,.005,.0008,"486359",DARK,1)
		for j in 5:
			kit.box(BODY,p+Vector3.RIGHT*.065*(j-2),Vector3(.005,.003,.038),"819c88",1,Basis.IDENTITY,10)
	instruments(kit)
static func instruments(kit):
	# Match the angled plane of the three factory dials.
	var dial:=Basis(Vector3.RIGHT,-.12)
	var centre:=Vector3(.34,.9658,-.6905)
	var row:=centre-dial.y*.0099-dial.z*.001
	for s:float in [-1.,1.]:
		var at:=row+dial.x*.07*s
		for j in 5:
			var a:=PI*.25+j*PI*.125
			var r:=dial.x*cos(a)+dial.y*sin(a)
			inset(kit,at+r*.0105+dial.z*.0011,r*.0017,dial.z.cross(r)*.0006,DARK)
		var hand:=dial*Basis(Vector3.BACK,.51*s)
		kit.box(BODY,at+hand.y*.003+hand.z*.0021,Vector3(.0016,.012,.0018),"b64a31",1,hand,10)
		kit.rod(BODY,at,at+dial.z*.0036,.0022,DARK,1,8,10)
	for j in 16:
		if j%2==0:continue
		var a:=PI*(-.15+1.30*j/16.)
		var r:=dial.x*cos(a)+dial.y*sin(a)
		inset(kit,centre+r*.035+dial.z*.0015,r*.0015,dial.z.cross(r)*.00073,"745343")
	kit.rod(BODY,centre,centre+dial.z*.006,.005,"654533",1,10,10)
	var meter:=centre-dial.y*.019+dial.z*.002
	kit.box(BODY,meter,Vector3(.034,.011,.002),DARK,1,dial,10)
	for i in 5:
		inset(kit,meter+dial.x*(i-2)*.006+dial.z*.0018,dial.x*.0019,dial.y*.0026,"d4c99b",5,11)
	# A slender brow shades the lenses; the tower's flat top begins at y=1.020.
	panel(kit,Vector3(.34,1.024,-.739),Basis(Vector3.RIGHT,-PI*.5),.231,.117,.022,.012,.003,"43594f","587268",8)

static func steering(kit,level:int):
	var at:=Vector3(.34,.945,-.565)
	var b:=Basis(Vector3.RIGHT,-atan2(.4392,.8984))
	kit.rod(WHEEL,at-b.z*.019,at-b.z*.012,.034,BRASS,4,16,10)
	kit.rod(WHEEL,at-b.z*.013,at-b.z*.007,.029,PINE,8,16,10)
	if level!=0:return
	# Pressed sprout on the horn button. Both halves follow the wheel.
	var o:=at-b.z*.0064-b.y*.011
	for s:float in [-1.,1.]:
		var tip:=o+b.x*.016*s+b.y*(.024 if s>0. else .018)
		var rib:=(tip-o).normalized().cross(b.z)*.006
		kit.tri(WHEEL,o,(o+tip)*.5-rib,tip,IVORY,4,10)
		kit.tri(WHEEL,o,tip,(o+tip)*.5+rib,"d8bd80",4,10)
		var a:=at+b.x*s*.037-b.z*.0229
		var c:=at+b.x*s*.162-b.z*.0008
		kit.rod(WHEEL,a,c,.0106,"483e37",8,8,10)
		kit.rod(WHEEL,a.lerp(c,-.02),a.lerp(c,.15),.0115,BRASS,4,8,10)
		# Fixed indicator and wiper stalks, separate from the spinning rim.
		var h:=at-b.z*.13
		var t:=h+b.x*.163*s+b.y*.019
		kit.rod(BODY,h,h.lerp(t,.97),.006,DARK,1,6,10)
		kit.rod(BODY,h.lerp(t,.78),t,.011,"4c5047",3,8,10)

# Raised pedal pad. The wheel tub blocks the original driver's right foot
# target at z=-.80. Dogleg along the inner side before moving back out.
static func accelerator(kit,level:int):
	var root:=Vector3(.42,.573,-.916)
	var bend:=Vector3(.382,.523,-.884)
	var nose:=Vector3(.382,.444,-.764)
	var tip:=Vector3(.42,.431,-.751)
	for pair in [[root,bend],[bend,nose],[nose,tip]]:
		kit.rod(BODY,pair[0],pair[1],.009,"7f8580",4,6,10)
	var b:=Basis(Vector3.RIGHT,-.29)
	var pedal:=Vector3(.42,.431,-.742)
	panel(kit,pedal,b,.063,.096,.011,.018,.004,"383a39","242b2c",3)
	if level==0:
		for j in 5:
			kit.box(BODY,pedal+b.y*(j-2)*.015+b.z*.001,Vector3(.044,.006,.003),"434546",3,b,10)

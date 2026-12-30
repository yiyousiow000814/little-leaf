extends RefCounted
## All parts are in body space. The small front opening is only 20 cm deep.
const BODY := "车身"
const IRON := "48575b"
const HOSE := "29343b"
const BRASS := "c99056"
const STEEL := "899695"

static func build(kit,level:int):
	if level>=2:return # The far model has opaque glass.
	_motor(kit,level==0)
	_load(kit,level==0)
	if level==0:_chassis(kit)

# Rings in increasing local Y. Each band gets its own dyed/painted edge.
# A negative taper and a downward return give a basket its hollow interior.
static func _profile(k,at:Vector3,r:Vector2,rows:Array,n:int,mat:int,basis:=Basis.IDENTITY,shape:=1.):
	var points:=PackedVector3Array()
	var normals:=PackedVector3Array()
	for j in n:
		var theta:=j*TAU/n
		var x:=cos(theta)
		var z:=sin(theta)
		points.append(Vector3(r.x*signf(x)*pow(absf(x),shape),0.,r.y*signf(z)*pow(absf(z),shape)))
		normals.append(Vector3(signf(x)*pow(absf(x),2.-shape)/r.x,0.,signf(z)*pow(absf(z),2.-shape)/r.y))
	for i in range(1,rows.size()):
		var a:Array=rows[i-1]
		var b:Array=rows[i]
		var dy:float=b[0]-a[0]
		var dr:float=b[1]-a[1]
		for j in n:
			var h:=(j+1)%n
			var p0:Vector3=at+basis*(points[j]*a[1]+Vector3.UP*a[0])
			var p1:Vector3=at+basis*(points[h]*a[1]+Vector3.UP*a[0])
			var p2:Vector3=at+basis*(points[h]*b[1]+Vector3.UP*b[0])
			var p3:Vector3=at+basis*(points[j]*b[1]+Vector3.UP*b[0])
			var v:=basis*(normals[j]*dy-Vector3.UP*dr).normalized()
			var w:=basis*(normals[h]*dy-Vector3.UP*dr).normalized()
			if a[1]>0.:k.smooth(BODY,p0,p1,p2,v,w,w,b[2],mat)
			if b[1]>0.:k.smooth(BODY,p0,p2,p3,v,w,v,b[2],mat)

static func _line(k,points:Array,r:float,color:String,mat:int,sides:=6):
	for i in range(1,points.size()):
		var d:Vector3=(points[i]-points[i-1]).normalized()*(r*.28)
		k.rod(BODY,points[i-1]-d,points[i]+d,r,color,mat,sides)

static func _motor(k,near:bool):
	# Cross member, cast block, stamped mint valve cover and filler cap.
	k.box(BODY,Vector3(0,.536,-1.354),Vector3(.783,.052,.33),"303c45",4)
	k.box(BODY,Vector3(.014,.65,-1.318),Vector3(.418,.219,.318),IRON,4)
	# Bolt the motor to the shell, with separate upper mounts for the filter
	# and radiator. Leave the hub carriers free to steer.
	for side in [-1.,1.]:
		k.box(BODY,Vector3(.286*side,.376,-1.311),Vector3(.066,.286,.092),"354347",4,Basis(Vector3.RIGHT,.132))
		k.box(BODY,Vector3(.347*side,.534,-1.522),Vector3(.037,.046,.073),IRON,4)
	k.box(BODY,Vector3(.31,.587,-1.216),Vector3(.124,.074,.095),IRON,4)
	var lid:=[[-.008,1.],[.047,1.,"427875"],[.066,.92,"6b9d8f"],[.066,0.,"76a89a"]]
	_profile(k,Vector3(.012,.755,-1.373),Vector2(.209,.109),lid,16 if near else 8,0,Basis.IDENTITY,.38)
	k.rod(BODY,Vector3(.143,.817,-1.412),Vector3(.143,.843,-1.412),.034,"d6a658",1,12 if near else 6)
	# Inboard service battery, washable intake and a translucent blue neck.
	k.box(BODY,Vector3(-.305,.664,-1.367),Vector3(.188,.206,.215),HOSE,3)
	k.box(BODY,Vector3(-.305,.764,-1.367),Vector3(.192,.025,.219),"606c72")
	k.box(BODY,Vector3(-.356,.787,-1.426),Vector3(.047,.027,.04),"c5543c")
	_profile(k,Vector3(.32,.556,-1.412),Vector2(.065,.073),[[0.,.92],[.176,1.,"b1c9bd"],[.205,.62,"e3e2c9"],[.205,0.,"efedd0"]],10 if near else 6,1)
	k.rod(BODY,Vector3(.32,.758,-1.412),Vector3(.32,.788,-1.412),.034,"468495",1,10 if near else 6)
	k.rod(BODY,Vector3(.319,.618,-1.203),Vector3(.319,.81,-1.203),.085,"3c4950",3,10 if near else 6)
	if not near:return
	k.box(BODY,Vector3(.143,.845,-1.412),Vector3(.052,.012,.012),"956b3b")
	for x in [-.16,-.017]:
		k.rod(BODY,Vector3(x,.818,-1.392),Vector3(x,.827,-1.392),.009,STEEL,4,6)
	for z in [-1.36,-1.382,-1.404,-1.426]:
		k.box(BODY,Vector3(-.040,.823,z),Vector3(.119,.008,.008),"a5c3af",4)
	# Three separate intake runners disappear behind the head.
	for x in [-.119,-.023,.073]:
		_line(k,[Vector3(x,.723,-1.47),Vector3(x,.701,-1.514),Vector3(x,.609,-1.525),Vector3(x,.591,-1.446)],.025,"879692",4,8)
		k.rod(BODY,Vector3(x,.726,-1.477),Vector3(x,.713,-1.493),.029,BRASS,4,8)
	_line(k,[Vector3(.078,.786,-1.314),Vector3(.119,.796,-1.243),Vector3(.301,.758,-1.215)],.028,HOSE,3,8)
	for x in [.159,.19,.221]:
		k.rod(BODY,Vector3(x,.79-(x-.159)*.21,-1.237+(x-.159)*.15),Vector3(x+.009,.788-(x-.159)*.21,-1.236+(x-.159)*.15),.032,STEEL,4,8)
	_line(k,[Vector3(.35,.699,-1.384),Vector3(.383,.742,-1.31),Vector3(.38,.718,-1.247)],.011,HOSE,3)
	k.box(BODY,Vector3(-.308,.779,-1.367),Vector3(.022,.008,.214),"a2aba5",4)
	k.rod(BODY,Vector3(-.252,.774,-1.425),Vector3(-.252,.792,-1.425),.014,STEEL,4)
	_line(k,[Vector3(-.356,.794,-1.426),Vector3(-.399,.799,-1.399),Vector3(-.418,.72,-1.338),Vector3(-.417,.671,-1.273)],.009,"a54e38",3)
	_line(k,[Vector3(-.252,.784,-1.425),Vector3(-.223,.796,-1.468),Vector3(-.208,.757,-1.496),Vector3(-.18,.726,-1.47)],.008,HOSE,3)
	# A lower radiator edge visible at a shallow angle.
	k.box(BODY,Vector3(0,.603,-1.559),Vector3(.734,.162,.028),"344146",4)
	for y in [.577,.61,.643,.676]:
		k.box(BODY,Vector3(0,y,-1.544),Vector3(.701,.008,.005),IRON,4)

static func _chassis(k):
	# Slim pressed channels sit inside the swept front tyre envelope.
	for side in [-1.,1.]:
		k.box(BODY,Vector3(.367*side,.218,-.021),Vector3(.058,.058,2.375),IRON,4)
		k.box(BODY,Vector3(.367*side,.19,-.021),Vector3(.026,.006,2.217),"313b42",4)
		for z in [-1.08,1.05]:
			k.rod(BODY,Vector3(.347*side,.235,z),Vector3(.648*side,.285,z),.028,"4b5151",4)
			k.rod(BODY,Vector3(.368*side,.216,z+(.144 if z<0 else -.144)),Vector3(.58*side,.242,z),.019,IRON,4)
	for z in [-1.08,-.476,.55,1.05]:
		k.box(BODY,Vector3(0,.218,z),Vector3(.69,.046,.048),"3c474b",4)
	k.box(BODY,Vector3(0,.197,-.889),Vector3(.526,.024,.623),"4e5757",4)
	for x in [-.17,0.,.17]:
		k.box(BODY,Vector3(x,.185,-.857),Vector3(.021,.012,.424),"363c41",4)
	_line(k,[Vector3(.09,.216,-.583),Vector3(.132,.182,-.461),Vector3(.143,.182,.587),Vector3(.268,.205,.846),Vector3(.27,.206,1.23)],.017,"776e60",4)
	k.rod(BODY,Vector3(.27,.217,1.144),Vector3(.27,.217,1.433),.054,"6c716d",4,10)
	k.rod(BODY,Vector3(.27,.201,1.422),Vector3(.27,.196,1.605),.022,STEEL,4)
	k.rod(BODY,Vector3(.27,.196,1.604),Vector3(.27,.196,1.607),.017,HOSE,3)

static func _load(k,near:bool):
	# Carpet is at y=.50, the original luggage lip begins at z=1.49.
	var basket:=Vector3(-.156,.5,1.344)
	var dyed:=[[0.,.81],[.02,.866,"99643e"],[.063,.9,"bb854f"],[.074,.906,"9b673e"],[.119,.946,"c69154"],[.13,.953,"b37b43"],[.176,.99,"d1a363"],[.181,1.,"ae7140"],[.198,.998,"e7b973"],[.2,.936,"e4b779"],[.045,.77,"93623e"],[.045,0.,"704427"]]
	if not near:dyed=[[0.,.82],[.181,1.,"bb874f"],[.2,.98,"e3b377"],[.052,.76,"85573a"],[.052,0.,"69442c"]]
	_profile(k,basket,Vector2(.188,.131),dyed,16 if near else 8,6,Basis.IDENTITY,.72)
	if near:
		# Narrow split willow ribs sit proud of the coloured horizontal bands.
		for i in 14:
			var t:=i*TAU/14.
			var q:=Vector3(.188*signf(cos(t))*pow(absf(cos(t)),.72),0.,.131*signf(sin(t))*pow(absf(sin(t)),.72))
			k.rod(BODY,basket+.834*q+Vector3.UP*.018,basket+.985*q+Vector3.UP*.187,.0038,"cd985a",6,5)
	# The bent cane swings back away from the loading edge.
	var handle:=[]
	var segments:=10 if near else 5
	for i in segments+1:
		var t:=i*PI/segments
		handle.append(basket+Vector3(.182*cos(t),.177+.146*sin(t),-.089*sin(t)))
	_line(k,handle,.007,"936037",6)
	for x in [-.338,.026]:
		k.rod(BODY,Vector3(x-.006,.678,1.344),Vector3(x+.006,.678,1.344),.012,BRASS,4,7)
	# Returnable bottles with different seals and neck heights.
	for i in 2:
		var cap:="55948a" if i==0 else "c35d44"
		var neck:=.243 if i==0 else .222
		var milk:=[[0.,.95],[.164,1.,"d5d9c0"],[neck-.036,.899,"f6ebcf"],[neck-.009,.54,"faf4de"],[neck+.017,.54,"e0ebd8"],[neck+.021,.64,cap],[neck+.034,.62,cap],[neck+.034,0.,cap]]
		if not near:milk=[[0.,1.],[.175,1.,"eee2c7"],[neck,.55,"f1edcf"],[neck+.03,.55,cap],[neck+.03,0.,cap]]
		_profile(k,Vector3(-.238+i*.09,.545,1.394),Vector2(.041,.041),milk,10 if near else 6,1)
	# A scored loaf in a loose folded kraft sleeve.
	var loaf:=Vector3(-.082,.549,1.345)
	var lean:=Basis(Vector3.BACK,-.246)
	var bread:=[[0.,.75],[.20,1.,"bd8146"],[.289,.95,"dda052"],[.335,.78,"e7b86c"],[.35,.44,"efbc71"],[.355,0.,"e4aa5d"]]
	_profile(k,loaf,Vector2(.042,.042),bread,10 if near else 6,2,lean)
	if near:
		_profile(k,loaf,Vector2(.05,.05),[[.096,.991],[.215,1.,"e5c484"],[.227,1.055,"c9a167"],[.237,.995,"f4d595"],[.224,.82,"aa7344"]],7,7,lean)
		for i in 3:
			var y:=.256+.031*i
			var z:=.040-.002*i
			_line(k,[loaf+lean*Vector3(-.021,y-.007,z-.006),loaf+lean*Vector3(0.,y,z),loaf+lean*Vector3(.02,y+.006,z-.006)],.0041,"ffdc8b",2,5)
	# A rolled wool picnic rug beside the groceries, secured by two old belts.
	var roll:=Vector3(.206,.5951,1.337)
	var side:=Basis(Vector3.BACK,-PI*.5)
	var wool:=[[-.146,0.],[-.146,.91,"4e7472"],[-.139,.963,"92af99"],[-.116,1.,"629486"],[-.108,1.,"e0bc82"],[-.103,1.,"a05441"],[.082,1.,"53847d"],[.09,1.,"deb475"],[.099,1.,"a55844"],[.14,.975,"609389"],[.146,.91,"9abcab"],[.146,0.,"476a6a"]]
	if not near:wool=[[-.14,0.],[-.14,1.,"416664"],[.14,1.,"579188"],[.14,0.,"476a6a"]]
	_profile(k,roll,Vector2(.092,.094),wool,14 if near else 8,7,side)
	if not near:return
	for x in [-.07,.066]:
		_profile(k,roll,Vector2(.095,.097),[[x-.014,.949],[x-.012,1.,"946040"],[x+.012,1.,"764330"],[x+.014,.949,"9e6940"]],14,8,side)
		k.box(BODY,roll+Vector3(x,.097,.005),Vector3(.029,.006,.027),"c09158",4)
		k.box(BODY,roll+Vector3(x,.1,.003),Vector3(.019,.004,.014),"67483a",8)

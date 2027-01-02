extends RefCounted
## Stamped shoulder, inset pull, door card and the four sets of moving hardware.
## Dimensions below are millimetres on the closed body. The kit offsets each joint.
const BODY := "车身"
const SEAL := "283a38"
const STEEL := "788584"
const BRASS := "c29559"
const CREAM := "ead7ab"
const INK := "375549"

# Ease the inner return of the front arch away from the fender. Only the return
# and its immediate pressed edge move. Avoid a fixed step at a particular row.
static func fit(part:String,v:Vector3)->Vector3:
	if (part!="门_左" and part!="门_右") or v.y<.34 or v.y>.685 or v.z>-.53:return v
	var falloff:=smoothstep(.340,.400,v.y)*(1.0-smoothstep(.565,.685,v.y))*(1.0-smoothstep(-.710,-.530,v.z))
	v.z+=falloff*(.003+.010*(1.0-smoothstep(.735,.785,absf(v.x)))+.004*smoothstep(.545,.580,v.y))
	return v

static func build(kit, level:int):
	if level >= 2:return
	for side in [-1,1]:
		var door := "门_右" if side==1 else "门_左"
		_shoulder(kit,side,door,level)
		_pull(kit,side,door,level)
		_mirror(kit,side,door,level)
		if level==0:
			_card(kit,side,door)
			_edge(kit,side,door)
			_joints(kit,side,door)
	_hatch(kit,level)
	_filler(kit,level)

static func _p(s:int,x:float,y:float,z:float)->Vector3:
	return .001*Vector3(x*s,y,z)

static func _face(k,part:String,a:Vector3,b:Vector3,c:Vector3,d:Vector3,s:int,tone:String,mat:int):
	if s==1:
		k.tri(part,a,b,c,tone,mat)
		k.tri(part,a,c,d,tone,mat)
	else:
		k.tri(part,a,c,b,tone,mat)
		k.tri(part,a,d,c,tone,mat)

# A shallow folded rib. Independent folded ends follow the sloping front cut,
# and die into the panel before the fuel flap. Rear and front offsets differ.
static func _shoulder(k,s:int,door:String,level:int):
	var lines := [
		[[-1290,749,.06],[-1250,756,.48],[-1190,763,.8],[-1120,771,1],[-1050,777,1],[-1019,779,1]],
		[[-1003,780,1],[-950,781,1],[-780,782,1],[-560,783.4,1],[-305,785.6,1],[-60,786.3,1],[145,785.9,1],[344,785.3,1]],
		[[365,785.3,1],[540,784.6,1],[726,783.5,1],[875,783,.84],[986,782.6,.54],[1035,781.6,.32],[1062,780,.06]]]
	var profile := [[-8,11],[2,8],[7,4],[8,-4],[6,-9],[-6,-14]]
	var colors := ["82aa95","b8cfac","69917b","476f60","577d68"]
	if level==1:
		profile=[[-8,11],[7,4],[7,-5],[-6,-14]]
		colors=["aac4a6","69917b","476f60"]
	for j in lines.size():
		var name := door if j==1 else BODY
		var prev := PackedVector3Array()
		var line:Array=lines[j]
		for i in line.size():
			var cut := (i==0 and j==1) or (j==0 and i==line.size()-1)
			var z:float=line[i][0]
			var x:float=line[i][1]
			var w:float=line[i][2]
			var h:=789+.01*z+.000006*z*z
			var ring:=PackedVector3Array()
			for v in profile:
				var dy:float=w*v[1]
				ring.append(_p(s,x+v[0]*w-2.3*(1-w),h+dy,z-(dy*.58 if cut else 0.0)))
			for a in range(ring.size()-1):
				if prev.size():
					_face(k,name,prev[a],prev[a+1],ring[a+1],ring[a],s,colors[a],0)
				if (i==0 or i==line.size()-1) and a>0:
					if (s>0)==(i==0): k.tri(name,ring[0],ring[a+1],ring[a],INK,0)
					else:k.tri(name,ring[0],ring[a],ring[a+1],INK,0)
			prev=ring

# Lenticular solid with a rolled upper lip. Rings run along +Z in local space.
static func _cast(k,name:String,base:Vector3,frame:Basis,rows:Array,n:int,tone:String,mat:int):
	var old:=PackedVector3Array()
	var normals:=PackedVector3Array()
	for j in rows.size():
		var v:Array=rows[j]
		var row:=PackedVector3Array()
		var ns:=PackedVector3Array()
		var prev:Array=rows[maxi(j-1,0)]
		var next:Array=rows[mini(j+1,rows.size()-1)]
		for i in n:
			var t:=TAU*i/n
			var c:=cos(t)
			var d:=sin(t)
			row.append(base+frame*Vector3(v[1]+c*v[2],d*v[3],v[0])*.001)
			var tangent:=Vector3(-d*v[2],c*v[3],0)
			var run:=Vector3(next[1]-prev[1]+c*(next[2]-prev[2]),d*(next[3]-prev[3]),next[0]-prev[0])
			ns.append((frame*tangent.cross(run)).normalized())
		var mid:=base+frame*Vector3(v[1],0,v[0])*.001
		for a in n:
			var b:=(a+1)%n
			if j>0:
				k.smooth(name,old[a],row[a],row[b],normals[a],ns[a],ns[b],tone,mat)
				k.smooth(name,old[a],row[b],old[b],normals[a],ns[b],normals[b],tone,mat)
			if j==0:k.tri(name,mid,row[a],row[b],tone,mat)
			elif j==rows.size()-1:k.tri(name,mid,row[b],row[a],tone,mat)
		old=row
		normals=ns

static func _pull(k,s:int,door:String,level:int):
	# Retain the source dark pull as the backing escutcheon.
	var origin:=_p(s,0,915,0)
	var shape:=[[94,747*s,6,7],[110,762*s,19,13],[130,781*s,11,11],[170,788*s,8,9],[231,786*s,9,10],[254,774*s,16,12],[268,753*s,14,10],[274,746*s,6,6]]
	_cast(k,door,origin,Basis.IDENTITY,shape,10 if not level else 6,"e0c998",4)
	if level:return
	k.rod(door,_p(s,740,916,289),_p(s,754,916,289),.011,SEAL,3,12)
	k.rod(door,_p(s,753,916,289),_p(s,755,916,289),.008,BRASS,4,10)
	k.box(door,_p(s,755,916,289),Vector3(.0015,.010,.0025),SEAL,4)

static func _mirror(k,s:int,door:String,level:int):
	# Bezel bridges the original 2mm gap and leaves the mirror face unobstructed.
	var border:=[[48,19],[44,28],[39,31],[-39,31],[-44,28],[-48,19],[-48,-19],[-44,-28],[-39,-31],[39,-31],[44,-28],[48,-19]]
	var old:=PackedVector3Array()
	for row in [[1.05,-863],[1.0,-851],[.965,-846],[.86,-846],[.84,-852]]:
		var pts:=PackedVector3Array()
		for pt in border:
			pts.append(_p(s,845+pt[0]*row[0],1084+pt[1]*row[0],row[1]))
		if old.size():
			for i in pts.size():
				var j:=(i+1)%pts.size()
				_face(k,door,old[i],pts[i],pts[j],old[j],s,SEAL,3)
		old=pts
	if not level:
		k.rod(door,_p(s,786,1068,-920),_p(s,807,1068,-920),.026,INK,3,10)

static func _card(k,s:int,door:String):
	# Raised piping, satin timber arm rest end blocks and two return brackets
	# behind the old floating brass release and map pocket.
	for z in [-295,155]:
		k.rod(door,_p(s,670,625,z),_p(s,710,625,z),.022,"674928",6,8)
	for z in [-295,-145]:
		k.rod(door,_p(s,678,905,z),_p(s,707,905,z),.012,"705232",4,8)
	for z in [-370,170]:
		k.rod(door,_p(s,680,425,z),_p(s,705,425,z),.021,INK,1,8)
	# Welt around the pocket opening, and an inset window rocker on the arm.
	_cast(k,door,_p(s,0,471,0),Basis.IDENTITY,[[-421,668*s,4,4],[-403,668*s,22,10],[203,668*s,22,10],[221,668*s,4,4]],8,"a1855e",8)
	_cast(k,door,_p(s,0,473,0),Basis.IDENTITY,[[-409,668*s,4,3],[-399,668*s,16,9],[199,668*s,16,9],[209,668*s,4,3]],8,"395047",8)
	_cast(k,door,_p(s,0,477,0),Basis.IDENTITY,[[-412,651*s,2,3],[-399,651*s,5,8],[199,651*s,5,8],[212,651*s,2,3]],6,"ceaf79",8)
	_cast(k,door,_p(s,0,650,0),Basis.IDENTITY,[[-307,653*s,8,2],[-300,653*s,16,4],[-246,653*s,16,4],[-239,653*s,8,2]],6,INK,1)
	k.box(door,_p(s,653,654,-274),Vector3(.019,.007,.036),STEEL,4,Basis(Vector3.RIGHT,.1))
	var seam:=[[-549,713,780],[-510,705,800],[-395,701,815],[-150,699,819],[82,701,814],[196,704,801],[219,706,785]]
	for i in range(1,seam.size()):
		var a:Array=seam[i-1]
		var b:Array=seam[i]
		k.rod(door,_p(s,a[1],a[2],a[0]),_p(s,b[1],b[2],b[0]),.003,CREAM,8,5)

static func _edge(k,s:int,door:String):
	# Factory weather seal stays on the body. This second lip is on the
	# moving door return, recessed from its painted edge in a 5–6 mm gap.
	var lip:=[[714,375,312],[725,409,353],[730,443,369],[735,479,377],[735,510,379.5],[735,540,378],[735,575,375],[735,640,366],[740,710,357],[750,753,353],[751,786,351],[748,835,351],[726,884,352],[697,918,354],[679,967,356],[670,1010,358],[651,1100,361],[643,1194,362],[627,1280,358],[610,1370,350],[593,1440,339],[579,1466,334]]
	for i in range(1,lip.size()):
		var a:Array=lip[i-1]
		var b:Array=lip[i]
		k.rod(door,_p(s,a[0],a[1],a[2]),_p(s,b[0],b[1],b[2]),.0026,SEAL,3,5)
	# Latch and striker on different halves, a bevel follows the swept jamb.
	var rot:=Basis(Vector3.RIGHT,-.14)
	k.box(door,_p(s,727,672,362),Vector3(.021,.056,.003),"87897d",4,rot)
	k.box(door,_p(s,727,672,363),Vector3(.014,.021,.003),SEAL,3,rot)
	for h in [-18,18]:
		k.rod(door,_p(s,727,672+h,361-.14*h),_p(s,727,672+h,364-.14*h),.0025,INK,4,6)
	k.box(BODY,_p(s,727,672,366.5),Vector3(.018,.028,.002),STEEL,4,rot)

static func _joints(k,s:int,door:String):
	# Three knuckles sharing each original centre. The leaves belong to
	# separate pieces, so the moving knuckle cannot pull away from the pin.
	for h in [747,772]:
		var axis:=_p(s,772,h,-1045)
		_pin(k,door,axis,Vector3.UP*.55,.00445)
		var end:=_p(s,752,738,-943) if h==747 else _p(s,748,782,-982)
		k.rod(door,axis,end,.0042,"608571",0,8)
		for offset in [-7,7]:
			k.rod(BODY,axis+Vector3.UP*offset*.001,_p(s,749,h+offset,-1071),.0036,INK,4,6)
	for part in ["引擎盖","尾门"]:
		var rear:bool=part=="尾门"
		var axis:=_p(s,312,1475,1460.8) if rear else _p(s,340,985,-1352)
		_pin(k,part,axis,Vector3.RIGHT,.008)
		k.rod(part,axis,axis+Vector3(0,-.023,.027 if rear else -.021),.007,STEEL,4,8)
		for dx in [-.012,.012]:
			var tip:Vector3=axis+Vector3.RIGHT*dx
			k.rod(BODY,tip,tip+Vector3(0,.008,-.025 if rear else .020),.005,INK,4,6)

static func _pin(k,part:String,axis:Vector3,d:Vector3,r:float):
	k.rod(BODY,axis-d*.020,axis+d*.020,r*.55,BRASS,4,8)
	k.rod(part,axis-d*.008,axis+d*.008,r,STEEL,4,8)
	for off in [-.0135,.0135]:
		k.rod(BODY,axis+d*(off-.005),axis+d*(off+.005),r,INK,4,8)

static func _hatch(k,level:int):
	var axis:=Basis(Vector3.UP,PI*.5)
	_cast(k,"尾门",Vector3(0,.945,0),axis,[[-101,-1653,5,6],[-79,-1667,14,11],[-58,-1681,10,10],[0,-1685,8,9],[58,-1681,10,10],[79,-1667,14,11],[101,-1653,5,6]],10 if not level else 6,"e0c998",4)
	if not level:
		k.rod("尾门",Vector3(0,.903,1.648),Vector3(0,.903,1.665),.014,SEAL,3,12)
		k.rod("尾门",Vector3(0,.903,1.664),Vector3(0,.903,1.666),.010,BRASS,4,10)
		k.box("尾门",Vector3(0,.903,1.666),Vector3(.003,.010,.0018),SEAL)

# Return lip follows the actual change of curvature above the rear wheel.
static func _filler(k,level:int):
	var xx:=[761,757,753,750,747,744,742,741.3,741.5,742.7,745,748,751.5,755.4,759.7,764.1,768.3,772.2,776,780.6,783.4,779.9,776.6,775,773.8,773.3,773.2,774.4,777,773.9,768.7,764.8]
	var arc:=PackedVector3Array()
	var row:=[[92,-4],[89,2],[84,2],[82,4],[78,-2]]
	var colors:=["6b8d79","30483d","b2ceb2","7fa793"]
	var n:=32 if level==0 else 16
	for i in n+1:
		var t:=i*TAU/n
		var x:float=xx[(i*32/n)%32]
		var base:=Vector3(x,853+86*sin(t),1173+86*cos(t))
		var axis:=Vector3((.28 if base.y<793 else -.27)*sin(t)-.055*cos(t),sin(t),cos(t))
		var prev:=arc
		arc=PackedVector3Array()
		for r in row:arc.append((base+axis*(r[0]-86)+Vector3.RIGHT*r[1])*.001)
		if i==0:continue
		for j in row.size()-1:
			_face(k,BODY,prev[j],arc[j],arc[j+1],prev[j+1],1,colors[j],3 if j==1 else 0)

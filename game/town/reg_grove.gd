extends "res://town/coast_grove.gd"
## Species variants share the town canopy and the crop weather material.
## One cached pair of meshes per species/variant, instanced by the district.

const REGIONAL := {
	"mango":["23483a","346242","528444","81ae49","acd053"],
	"breadfruit":["245346","39764b","609c50","96c157","c2d761"],
	"palm": ["5c8f66", "72a46c", "8bb977", "a7cb88", "c3da9f"],
	"banana": ["70a067", "87b370", "9fc57d", "b8d48f", "cfe0a5"],
	"acacia":["485735","607944","7f9a55","93a862","afb977"],
	"olive":["354937","4e6646","788b5f","9eae7d","c5d3a1"],
	"pear":["2d4935","507238","73943c","a4b946","c7d764"],
	"apple":["284736","466237","678435","9eb33c","b7cc5e"],
	"fir": ["557a62", "638769", "749774", "8aa983", "a5bd98"],
	"canopy":["21463d","345d38","58843f","80a94b","afc958"],
	"ancient":["1c4039","2a5941","45794e","709851","a9c66f"],
	"lime":["364f38","516f38","819b4d","a5bc55","c5d66d"],
	"sakura":["b4769b","e79db7","ffbccd","ffcfdb","ffe1e8"],
	"ginkgo":["775730","ae7d23","d49c21","efbe37","ffdd6a"],
	"windpine":["274346","3b6154","528164","83a773","b3ca88"],
	"cloudtree":["526777","788f95","aec0bd","e2e4ce","fff6db"],
	"windleaf":["384e3f","576a3e","74874a","99a757","bdca72"],
	"snowfir":["22364a","32515c","4b6e72","95b4d0","eaf5fa"],
	"snowbirch":["4a5464","626f81","8fa4bc","aac5d7","e8f4f8"],
	"sapling": ["66936a", "78a570", "8fb87c", "a8ca8d", "c0d9a2"],
}
var month := 4
var _orchard := preload("res://town/oasis_fruit.gd").new()


func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	if kind=="date":
		return _orchard.model(crops,kind,variant,far)
	if not REGIONAL.has(kind):
		return super.model(crops,kind,variant,far)
	var key := "%s.%s.%s"%[kind,variant,far]
	if kind=="sakura" and month!=4:
		key += ".leaf"
	if not _cache.has(key):
		_palette.clear()
		var palette_kind := "canopy" if kind=="sakura" and month!=4 else kind
		for tint in REGIONAL[palette_kind]:
			_palette.append(Color(tint).darkened(.032*variant))
		_far = far
		_out = crops._start()
		if kind in ["palm","banana","bamboo_t","fir","sapling"]:_fronds=crops._start()
		match kind:
			"palm": _coconut(variant)
			"banana": _banana(variant)
			"mango","breadfruit": _roadside(kind,variant)
			"acacia": _acacia(variant)
			"olive","apple","pear": _orchard_tree(kind,variant)
			"fir","snowfir","sapling": _conifer(kind,variant)
			"windpine","cloudtree","windleaf": _wind_tree(kind,variant)
			"snowbirch": _winter(variant)
			"sakura": _sakura(variant)
			"canopy","ancient","lime","ginkgo": _deciduous(kind,variant)
		_cache[key] = crops._finish(_out,1)
		if _fronds:
			finish_fronds(_fronds,_cache[key])
			_fronds=null
		_out = null
	return _cache[key]


func _fruit(at: Vector3, r: float, stretch: float, hue: Color, bend:=.027):
	for j in 5:
		var u := _dir(j*TAU/5.)
		var v := _dir((j+1)*TAU/5.)
		var n := (u+v).normalized()
		var a := at+r*(u*.84-UP*.51*stretch)
		var b := at+r*(v*.84-UP*.51*stretch)
		var c := at+r*(u*.92+UP*.42*stretch)
		var d := at+r*(v*.92+UP*.42*stretch)
		_tri(a,b,at-UP*r*stretch,hue.darkened(.14),(n-UP).normalized(),bend)
		_tri(a,c,d,hue,n,bend)
		_tri(a,d,b,hue,n,bend)
		_tri(c,d,at+UP*r*stretch,hue.lightened(.12),(n+UP).normalized(),bend)


func _coconut(variant: int):
	var lean := _dir(TURN*variant)*(.136+variant*.082)
	var height := 2.43+.111*variant
	var steps := 4 if _far else 17
	var previous := -UP*.126
	for i in steps:
		var t := (i+1)/float(steps)
		var end := lean*t*(1.6-.6*t)+UP*(height*t)
		var radius := .061-.023*t+.033*pow(1.-t,8.)
		var bark := Color("977250").darkened(.052+.049*cos(.78*i))
		_stem(previous,end,radius+.006,radius,bark,5 if _far else 7)
		previous = end
	var crown := previous
	for i in 17:
		var t := i/16.
		var d := _dir(TURN*i+variant*.62)
		var side := d.cross(UP)
		var reach := .84+.092*cos(i*2.73+variant)-.34*t*t
		var hue := _palette[1+mini(2,int(3.*t))]
		if i<2:
			hue=_palette[0]
		var count := 3 if _far else 10
		var last := crown
		var last_width := .016
		for j in count:
			var u := (j+1)/float(count)
			var tip := crown+d*u*reach+UP*(u*(.21+1.175*t)-u*u*.778)
			var n := (UP+d*(1.55*u-.21-1.175*t)).normalized()
			var w := .014+.142*sin(u*PI)
			var sway := u*u*.135
			for s in [-1.,1.]:
				var wing: Vector3 = side*s
				var forward := .058 if not _far else .043
				var edge := tip+wing*w+d*forward-UP*w*.51
				var root := last+wing*last_width*.95-UP*.063
				_tri(last,tip,edge,hue,n,sway)
				if not _far:
					_tri(last,edge,root,hue.darkened(.13),n,sway)
			last_width = w
			last = tip
	if _far:
		return
	for i in 7:
		var p := crown+_dir(i*TURN)*(.067+.03*sin(i*4.3))-UP*(.069+.048*cos(i))
		_fruit(p,.041+.006*sin(i),1.18,Color("818b32").lerp(Color("b49a3a"),i/7.),.009)


func _banana(variant: int):
	# Younger shoots beside a mature pseudostem. The large blades split
	# irregularly at the edges and hang down on either side of the midrib.
	for k in 2:
		var d := _dir(variant*TURN+k*PI)
		var base := d*(.09+.14*k)-UP*.14
		var top := base+UP*(1.47-.54*k)+d*.094
		_stem(base,top,.105-.025*k,.062,_palette[1],5 if _far else 8)
		for j in 9:
			var axis := _dir(TURN*j+variant*.29+k)
			var right := axis.cross(UP)
			var t := j/8.
			var last := top
			var width := .013
			var steps := 3 if _far else 7
			for m in steps:
				var u := (m+1)/float(steps)
				var length := .82-.17*k-.37*t*t
				var tip := top+axis*length*u+UP*(u*(.38+1.18*t)-u*u*.77)
				var n := (UP+axis*(u*1.54-.38-1.18*t)).normalized()
				var w := .013+.201*sin(u*PI)
				for s in [-1.,1.]:
					var wing: Vector3 = right*s-UP*.36
					var cut := .097 if not _far and (j+m+int(s))%4==0 else .0
					var edge := tip+wing*w-axis*cut
					var hue := _palette[1+int(t*2.71)]
					_tri(tip,edge,last,hue,n,u*.081)
					_tri(last,edge,last+wing*width,hue.darkened(.075),n,u*.081)
				width = w
				last = tip


func _roadside(kind: String, variant: int):
	var mango := kind=="mango"
	var wood := Color("785038")
	var lean := _dir(variant*TURN)*.094
	var fork := UP*.692+lean
	_stem(-UP*.09,fork,.084,.056,wood,5 if _far else 9)
	for i in 9:
		var a := i*TURN+variant*.427
		var d := _dir(a)
		var top := i>=6
		var elbow := fork+d*(.12 if top else .273)+UP*(.41+.064*cos(i*4.))
		var end := elbow+d*(.158 if top else .282)+UP*(.312+.119*cos(i+variant)+(.29 if top else .0))
		_stem(fork,elbow,.041,.03,wood,3 if _far else 6)
		_stem(elbow,end,.03,.013,wood,3 if _far else 5)
		var scale := .416+.05*sin(i*4.+variant)
		_crown(end,scale,.86 if mango else .97,a,i+variant*3.,.87 if top else .38)
		if i%2:
			var p := end+d.cross(UP)*.259-UP*.064
			_crown(p,scale*.78,.75,a+.84,i+5.,.56)
		if _far:
			continue
		for j in 6:
			var ray := d.rotated(UP,(j-3)*.54)
			var root := end+ray*scale*.71-UP*.081
			_brush(root,ray-UP*(.61+.53*cos(j+i)),.185,.045 if mango else .093,
					_palette[1+(j+i)%3],.043)
			if j%3!=variant%3 or top:
				continue
			var stem := root-UP*(.13+.033*cos(i*4.1+j*1.9))
			_tri(root-d*.01,root+d*.01,stem,wood,ray,.029)
			_tri(root-d.cross(UP)*.007,root+d.cross(UP)*.007,stem,wood,ray,.029)
			if mango:
				_fruit(stem,.021,1.43,Color("e58231").lerp(Color("ecc34e"),j/6.))
			else:
				_fruit(stem,.037,1.18,Color("99ad41"))
	_crown(fork+UP*1.11,.432,.81,variant*TURN,variant*.71,1.)


func _acacia(variant: int):
	# The fork is about 27% of the total height. Keep the 5–7 limbs
	# and the spaces between the fans in both detail levels.
	var wood := Color("8a6f52")
	var lean := _dir(TURN*variant)*.066
	var fork := UP*.328+lean
	var knee := UP*.146-lean*.25
	var sides := 4 if _far else 7
	_stem(-UP*.085,knee,.052,.037,wood,sides)
	_stem(knee,fork,.039,.032,wood,sides)
	var count := 5+variant%3
	for i in count:
		var phase := TURN*variant+TAU*i/count
		var d := _dir(phase+.134*sin(i*7.7+variant))
		var sway := sin(i*1.7+variant)
		var middle := fork+d*(.255+.058*sway)+UP*(.367+.099*cos(phase))
		var end := d*(.613+.083*sway)+UP*(1.06+.025*cos(phase*2.))
		var arm := end.lerp(middle,.38)+UP*.065
		var inner := end.lerp(UP*1.085,.62)+d.cross(UP)*.068
		if _far:
			_stem(fork,end,.024,.012,wood,3)
		else:
			_stem(fork,middle,.026,.019,wood,5)
			_stem(middle,arm,.021,.012,wood,5)
			_stem(arm,end,.014,.005,wood,4)
			_stem(middle,inner,.012,.005,wood,4)
			var twig := arm+d.cross(UP)*.159+UP*.101
			_stem(arm,twig,.008,.003,wood,3)
			for q in 4:
				_brush(twig,d.rotated(UP,(q-1.5)*.84)+UP*.18,.088,.017,_palette[2],.037)
		_crown(end,.268-.028*sway,.47 if _far else .348,phase,i+variant*.36,.48+.22*sway)
		if i%2==0:
			_crown(inner,.226,.47 if _far else .36,phase+.59,i+.48,.84)


func _orchard_tree(kind: String, variant: int):
	var olive := kind=="olive"
	var wood := Color("776044")
	var bend := _dir(TURN*variant)*.089
	var fork := UP*.55+bend
	var knee := UP*.29-bend*.28
	var radius := .137 if olive or kind=="pear" else .072
	_stem(-UP*.115,knee,radius,radius*.73,wood,6)
	_stem(knee,fork,radius*.78,radius*.61,wood,6)
	var count := 9
	for i in count:
		var a := TURN*i+variant*.46
		var d := _dir(a)
		var cool := cos(i*5.27+variant)
		var middle := fork+d*.303+UP*(.15+.054*cool)
		var end := middle+d*(.27+.09*cool)+UP*(.16+.112*cos(i*2.1))
		end += UP*(.28+.124*sin(i*1.6+variant))
		if _far:
			_stem(fork,end,.035,.016,wood,3)
		else:
			_stem(fork,middle,.042,.029,wood,6)
			_stem(middle,end,.03,.017,wood,5)
		var r := .344+.079*sin(i*1.43+variant)
		_crown(end,r,.87,a,i+.99*variant,.54+.36*cool)
		if _far:
			continue
		for j in 4:
			var axis := d.rotated(UP,(j-1.5)*.86)
			var p := end+axis*r*.755-UP*.073
			if olive:
				for m in 4:
					_brush(p,axis.rotated(UP,(m-2)*.88)+UP*.36,.163,.032,
							_palette[4 if m==0 else 2],.085)
			elif j%2==i%2:
				var center := p-UP*.085
				_tri(p-axis*.011,p+axis*.011,center,wood,axis.cross(UP),.027)
				if kind=="pear":
					_fruit(center,.028,1.26,Color("c8af39"))
				else:
					_fruit(center,.027,.94,Color("bd4628"))
	_crown(fork+UP*.923,.408,.9,variant,7.,1.)


func _deciduous(kind: String, variant: int):
	var tall := kind in ["canopy","ancient"]
	if not tall:
		_tree("round",variant)
		return
	var top := 2.94+.156*variant
	var wood := Color("705036")
	var thick := .137 if kind=="ancient" else .081
	var pole := _dir(variant*TURN)*.076+UP*(top*.62)
	_stem(-UP*.145,pole,thick,thick*.61,wood,5 if _far else 9)
	_stem(pole,UP*top,thick*.61,.026,wood,5 if _far else 8)
	if not _far:
		for i in 7:
			var d := _dir(i*TAU/7.)
			_stem(pole*.31,d*.263-UP*.059,thick*.68,.027,wood,5)
	for i in 11:
		var a := i*TURN+.27*variant
		var d := _dir(a)
		var t := i/10.
		var fork := pole.lerp(UP*top,t*.91)
		var branch := fork+d*(.627+.116*sin(i*1.6+variant)-.32*t*t)+UP*(.19+.072*cos(i*2.))
		_stem(fork,branch,.046,.013,wood,3 if _far else 5)
		_crown(branch,.422+.07*cos(i+variant),1.06,a,i+.38*variant,t)
	_crown(UP*(top+.397),.433,.962,2.41,13.,1.)


func _conifer(kind: String, variant: int):
	# Long bare boles frame the lower storeys of the forest streets.
	var snow := kind=="snowfir"
	var height := 4.15+.24*variant if kind=="fir" else 3.18+.13*variant
	var first := .49 if kind=="fir" else .164
	var radius := .088 if kind=="fir" else .067
	var wood := Color("77513a")
	_stem(-UP*.155,UP*height,radius,.014,wood,5 if _far else 9)
	if not _far:
		for j in 6:
			_stem(UP*.37,_dir(j*TAU/6.)*radius*2.4-UP*.066,.054,.018,wood,4)
			if j%2==0:
				var dock := UP*height*(.27+j*.03)
				_stem(dock,dock+_dir(j*TURN)*.13+UP*.052,.023,.012,wood,4)
	var layers := 6 if _far else 10
	var count := 7 if _far else 11
	for i in layers:
		var t := i/float(layers)
		var center := UP*height*lerpf(first,.98,t)
		var span := (1.-.84*t)*(.894+.101*sin(i*4.2+variant))
		var upper := center+UP*minf(height-center.y,.51+.17*span)
		var tone := _palette[1].lerp(_palette[2],t)
		var previous := Vector3.ZERO
		for j in range(count+1):
			var q := j%count
			var a := TAU*q/count+i*TURN+variant
			var d := _dir(a)
			var variation := .917+.109*sin(q*4.51+i)
			var fall := span*(.164+.093*cos(q*3.21+i))
			var tip := center+d*span*variation-UP*fall
			var inner := tip if _far else center.lerp(tip,.66)
			if j>0:
				var n := (UP+d*.74).normalized()
				var sun := _palette[4] if snow else _palette[2].lerp(_palette[3],t)
				_tri(center,inner,previous,_palette[0],(d-UP*.84).normalized(),.018)
				_tri(upper,inner,previous,sun if snow or q%3==0 else tone,n,.044)
				if not _far:
					# Downturned, separate sprays emerge from a darker core.
					# Leave gaps at the outer third of each level.
					var spray := center.lerp(tip,.23)+UP*.21
					var side := d.cross(UP)
					for k in 6:
						var u := k*.145
						var origin := spray.lerp(tip,u)+UP*.047*sin(PI*u)
						for sign_x in [-1.,1.]:
							var width := span*(.135+.162*sin(PI*(u+.045)))
							var barb: Vector3 = origin+side*sign_x*width+d*.128*span-UP*.139*span
							var tint := sun if k<4 else tone
							_tri(origin,barb,spray.lerp(tip,u+.33),tint,n,.064)
					if snow:
						var p := spray.lerp(tip,.61)
						_tri(p-side*span*.22,p+side*span*.22,tip+UP*.034,_palette[4],n,.05)
			previous=inner


func _wind_tree(kind: String, variant: int):
	# World +X is east. The district preserves this heading on windy ridges.
	var pine := kind=="windpine"
	var wood := Color("715340") if pine else Color("897364")
	var knee := Vector3(.087,.42,.06)
	var fork := Vector3(.327,.925,-.032)
	var tip := Vector3(.613,1.52+.074*variant,.027)
	_stem(-UP*.153,knee,.091,.07,wood,7)
	_stem(knee,fork,.071,.057,wood,6)
	_stem(fork,tip,.06,.029,wood,6)
	for i in 8:
		var t := i/8.
		var a := i*TURN+variant*.52
		var d := _dir(a)
		var start := fork.lerp(tip,t)
		var end := start+d*(.49-.13*t)+Vector3(.325,.244+.122*t,0.)
		_stem(start,end,.033,.011,wood,3 if _far else 5)
		_crown(end,.448+.05*sin(i),.534 if pine else .75,.16*cos(i),i+variant*.66,t)


func _winter(variant: int):
	var wood := Color("928481")
	var top := UP*2.46+_dir(variant*TURN)*.082
	_stem(-UP*.15,top,.064,.018,wood,6)
	for i in 10:
		var d := _dir(i*TURN+variant*.53)
		var fork := top*(.39+i*.05)
		var elbow := fork+d*(.44+.08*sin(i))+UP*.24
		var end := elbow+d*.224+UP*.52
		_stem(fork,elbow,.027,.019,wood,4)
		_stem(elbow,end,.02,.007,wood,4)
		if not _far:
			_stem(elbow,elbow+d.cross(UP)*.172+UP*.458,.015,.004,wood,4)
		_crown(elbow,.29,.44,i*TURN,i+variant,1.)
		if i%2==0:
			_crown(end,.238,.625,i*TURN,i*.6,1.)


func _sakura(variant: int):
	# Branches share the same elbows and crown centres in both detail levels.
	# Four habits range from a horizontal double fan to a taller open vase.
	var wood := Color("67434b")
	var n := 4 if _far else 8
	var angle := TURN*variant
	var fork := UP*(.61+.043*variant)
	var bend := fork + _dir(angle)*(.171-.025*variant) + UP*.289
	var leader := bend + UP*(.476+.081*variant) - _dir(angle)*.164
	_stem(-UP*.17,fork,.103,.077,wood,n)
	_stem(fork,bend,.081,.063,wood,n)
	_stem(bend,leader,.064,.042,wood,n)
	if not _far:
		for i in 5:
			_stem(UP*.182,_dir(1.257*i)*.24-UP*.034,.068,.024,wood,5)
	for i in 8:
		var a := i*TURN+angle+.21*cos(variant*4.+i)
		var axis := _dir(a)
		var high := float(i)/7.
		var reach := (.649-.156*high+.08*cos(a-angle)-variant*.019) if i<7 else .02
		var joint := fork if i<3 else bend if i<6 else leader
		var at := axis*reach+UP*(1.166+.745*high+.083*variant+.107*sin(a*2.+variant))
		var elbow := joint.lerp(at,.58) + axis.cross(UP)*.071-UP*.113
		if _far:
			_stem(joint,at,.044,.014,wood,3)
		else:
			_stem(joint,elbow,.055,.033,wood,6)
			_stem(elbow,at,.036,.013,wood,5)
		var size := .463+.052*sin(i*8.71+variant)
		_cherry_cloud(at,a,size,high)
		if not _far:
			# Small sunlit sprays break the outline of the larger flowering branches.
			for k in 3:
				var theta := a+float(k-1)*1.47+.38*sin(i*7.2)
				var offset := _dir(theta)*(.70+.12*sin(i+k*2.1))+UP*(.1+.29*cos(i+k*4.2))
				_cherry_cloud(at+size*offset,theta,size*(.29+.077*cos(i*1.94+k)),high)
		if not _far and i<6:
			var tip := elbow+axis.cross(UP)*.211+axis*.124+UP*.157
			_stem(elbow,tip,.023,.007,wood,4)
			_cherry_cloud(tip,a+1.84,.214,high*.7)


func _cherry_cloud(at: Vector3,a: float,r: float,tier: float):
	var upper := at+UP*r*.763
	var lower := at-UP*r*.423
	var last := Vector3.ZERO
	var last_inner := Vector3.ZERO
	var n := 6 if _far else 11
	for i in range(n+1):
		var t := TAU*(i%n)/n+a
		var d := _dir(t)
		var wave := cos(3.*t+a)*.111+.054*sin(5.*t)
		var edge := at+r*(d*(1.+wave)+UP*(.101*sin(4.*t+a)))
		var inner := at+r*(d*(.71+wave)+UP*(.491+.077*cos(3.*t)))
		if i:
			var rim := _dir(t-PI/n)
			var lit := .55+.28*tier+.16*sin(3.*t)
			var shadow := _palette[0].lerp(_palette[1],lit)
			var mid := _palette[1].lerp(_palette[2],lit)
			var bright := _palette[2].lerp(_palette[3],lit)
			var cap := _palette[3].lerp(_palette[4],lit)
			var normal := (UP+rim*.36).normalized()
			_tri(lower,last,edge,shadow,(rim-UP*.42).normalized(),.024)
			if _far:
				_tri(upper,last,edge,cap if i%3 else bright,normal,.026)
			else:
				_tri(last_inner,last,edge,mid,rim,.026)
				_tri(last_inner,edge,inner,bright,(rim+UP*.66).normalized(),.026)
				_tri(upper,last_inner,inner,cap,normal,.026)
				if i%2:
					var root := (last+edge)*.5
					if month==4:
						# Five rounded petals carried on the rim, warm pink below.
						var right := rim.cross(UP)
						var eye := root+rim*r*.073
						for j in 5:
							var p := j*TAU/5.+a
							var axis := right*cos(p)+UP*sin(p)
							var tip := eye+axis*r*.192+rim*.064*r
							var wing := axis.cross(rim)*r*.091
							var waist := eye.lerp(tip,.626)
							_tri(eye,waist+wing,tip,cap,rim,.031)
							_tri(eye,tip,waist-wing,bright,rim,.031)
					else:
						_spray(root,rim,r*.31,bright,-.28)
		last=edge
		last_inner=inner

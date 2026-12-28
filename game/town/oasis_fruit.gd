extends RefCounted
## Mesh units are one crown radius. District scales the Y axis to the surveyed
## height and uses the standard crop material for both levels of detail.

const UP := Vector3.UP
const TURN := 2.39996323
var _models := {}
var _out: SurfaceTool


func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	var key := Vector3i(int(kind=="date"),variant,int(far))
	if not _models.has(key):
		_out = crops._start()
		if kind=="date":
			_date(variant,far)
		else:
			assert(kind=="pomegranate")
			_pomegranate(variant,far)
		_models[key] = crops._finish(_out,1)
		_out = null
	return _models[key]


func _dir(a: float) -> Vector3:
	return Vector3(cos(a),0.,sin(a))


func _vertex(p: Vector3, c: Color, n: Vector3, flex: float):
	_out.set_normal(n)
	_out.set_color(c)
	_out.set_uv(Vector2(flex,1. if flex>0. else 0.))
	_out.add_vertex(p)


func _tri(a: Vector3,b: Vector3,c: Vector3,hue: Color,n: Vector3,flex: float=0.):
	var front := (c-a).cross(b-a).dot(n)>0.
	_vertex(a,hue,n,flex)
	_vertex(b if front else c,hue,n,flex)
	_vertex(c if front else b,hue,n,flex)


func _rod(a: Vector3,b: Vector3,r: float,s: float,hue: Color,sides: int=5):
	var axis := (b-a).normalized()
	var first := axis.cross(Vector3.RIGHT if absf(axis.x)<.8 else UP).normalized()
	for i in sides:
		var u := first.rotated(axis,i*TAU/sides)
		var v := first.rotated(axis,(i+1)*TAU/sides)
		var n := (u+v).normalized()
		_tri(a+u*r,b+u*s,b+v*s,hue,n)
		_tri(a+u*r,b+v*s,a+v*r,hue,n)


func _date(variant: int, far: bool):
	var lean := _dir(variant*TURN)*(.086+.038*variant)
	var height := 2.47+variant*.086
	var steps := 5 if far else 31
	var sides := 6 if far else 9
	var bark := Color("986944").lerp(Color("806044"),variant*.23)
	for i in steps:
		var t := float(i)/steps
		var u := float(i+1)/steps
		var a := UP*(height*t-.052)+lean*t*t
		var b := UP*(height*u-.052)+lean*u*u
		var r := .079-.027*t+.016*pow(absf(2.*t-1.),5.)
		var s := .079-.027*u+.016*pow(absf(2.*u-1.),5.)
		for j in sides:
			var d := _dir(j*TAU/sides)
			var e := _dir((j+1)*TAU/sides)
			var n := (d+e).normalized()
			var shade := bark.darkened(.07+.064*sin(i*6.73+j*1.45))
			if far:
				_tri(a+d*r,b+d*s,b+e*s,shade,n)
				_tri(a+d*r,b+e*s,a+e*r,shade,n)
			else:
				# A raised scar remains at each old leaf base.
				var stud := a.lerp(b,.51+.09*sin(j*1.65+i))+n*(r+.003)
				_tri(a+d*r,stud,a+e*r,shade.darkened(.147),n)
				_tri(a+e*r,stud,b+e*s,shade,n)
				_tri(b+e*s,stud,b+d*s,shade.lightened(.047),n)
				_tri(b+d*s,stud,a+d*r,shade.darkened(.075),n)
	var crown := lean+UP*(height-.052)
	for i in 22:
		var t := i/21.
		var d := _dir(TURN*i+variant*.34)
		var side := d.cross(UP)
		var reach := .965-.51*pow(t,1.83)+.057*sin(i*5.47+variant)
		if far:
			reach += .085
		var hue := Color("395737").lerp(Color("8c9c49"),t*.72+.12*sin(i*3.18))
		if i<3:
			hue = Color("99733d").lerp(Color("72763b"),i*.36)
		var count := 4 if far else 12
		var last := crown
		var prev_w := .009
		for j in count:
			var f := float(j+1)/count
			var pos := crown+d*reach*f+UP*(f*(.24+1.15*t)-.74*f*f)
			var n := (UP+d*(1.48*f-.24-1.15*t)).normalized()
			var w := .012+.162*sin(f*PI)
			var flex := f*f*.116
			if far:
				for sign_x in [-1.,1.]:
					var a: Vector3 = last+side*sign_x*prev_w-UP*.046
					var b: Vector3 = pos+side*sign_x*w-UP*.046
					_tri(last,a,b,hue,n,flex)
					_tri(last,b,pos,hue,n,flex)
			else:
				# A narrow midrib carries pairs of pinnae. Slightly arched
				# leaflets meet at the stem but separate towards the tips.
				_tri(last-side*.008,last+side*.008,pos,hue.lightened(.12),n,flex)
				for sign_x in [-1.,1.]:
					var tip: Vector3 = pos+side*sign_x*w+d*(.055+.05*f)-UP*(w*.43+.023)
					var fold := last.lerp(tip,.61)+n*.013
					var c := hue.darkened(.065+.049*cos(j*2.12+i))
					_tri(last,fold,pos,c,n,flex)
					_tri(pos,fold,tip,hue,n,flex)
			prev_w = w
			last = pos
	if far:
		return
	for i in range(3+variant%2):
		var d := _dir(i*TURN+variant)
		var side := d.cross(UP)
		var joint := crown+d*.137-UP*.036
		_rod(crown,joint,.013,.009,Color("b08033"),4)
		for j in 4:
			var axis := joint+side*(j-1.5)*.031+d*(.019+.033*sin(j*3.+i))
			var end := axis-UP*(.133+.047*cos(i*2.+j))
			_tri(joint-side*.004,joint+side*.004,end,Color("a37129"),d,.017)
			for k in 4:
				var at := joint.lerp(end,.39+.2*k)+side*(.006 if k%2 else -.006)
				var tint := Color("924428").lerp(Color("da8329"),.43+.42*sin(j+k*1.77+i))
				_berry(at,.012+.0017*cos(i+k),tint,true)


func _berry(at: Vector3,r: float,hue: Color,date: bool):
	var count := 4 if date else 7
	var length := 1.56 if date else 1.01
	var bend := .017 if date else .027
	for j in count:
		var u := _dir(j*TAU/count)
		var v := _dir((j+1)*TAU/count)
		var n := (u+v).normalized()
		var a := at+r*(u*.87-UP*.49*length)
		var b := at+r*(v*.87-UP*.49*length)
		var c := at+r*(u*.93+UP*.45*length)
		var d := at+r*(v*.93+UP*.45*length)
		_tri(a,b,at-UP*r*length,hue.darkened(.12),(n-UP).normalized(),bend)
		_tri(a,c,d,hue,n,bend)
		_tri(a,d,b,hue,n,bend)
		_tri(c,d,at+UP*r*length,hue.lightened(.07),(n+UP).normalized(),bend)
		if not date:
			# The dried flower remains on the bottom of a pomegranate.
			_tri(at+r*(u*.16-UP*.93),at+r*(v*.16-UP*.93),at+r*(n*.3-UP*1.27),
					Color("803e26"),n,bend)


func _pomegranate(variant: int, far: bool):
	var wood := Color("715038")
	var dark := Color("355535")
	var light := Color("8d9d43")
	# Several trunks rise from a shared root. Branches carry loose clusters
	# of pointed, folded leaves and occasional fruit just below the foliage.
	for j in 4:
		var heading := j*TAU/4.+variant*.37+.21*sin(variant+2.63*j)
		var d := _dir(heading)
		var knee := d*.105+UP*(.64+.09*cos(j+variant))
		var top := d*(.364+.075*sin(j+variant))+UP*(1.46+.117*cos(1.93*j+variant*.91))
		_rod(d*.047-UP*.1,knee,.041,.031,wood,4 if far else 7)
		_rod(knee,top,.031,.013,wood,4 if far else 6)
		for i in 6:
			var along := _dir((i-2.5)*.78+heading)
			var side := along.cross(UP)
			var base := knee.lerp(top,.62+.354*cos(i*2.21+j*1.27+variant*1.83))
			var end := base+along*(.452+.142*sin(i*3.15+j)) + UP*(.32+.114*cos(1.12*i+j*3.9))
			if not far:
				_rod(base,end,.016,.005,wood,4)
			var hue := dark.lerp(light,clampf((end.y-.62)*.46,.06,.89))
			if far:
				var tip := end+along*.21
				var n := (along+UP).normalized()
				_tri(base,end-side*.29,tip,hue,n,.024)
				_tri(base,end+side*.29,tip,hue.lightened(.055),n,.024)
				_tri(end-side*.23,end+side*.23,end+UP*.26,hue,n,.024)
				continue
			for leaf in 17:
				var dir := _dir(i*.77+leaf*TURN)
				var axis := dir.cross(UP)
				var foot := base.lerp(end,.43+.57*leaf/16.)
				var half := axis*(.061+.029*sin(leaf*1.17))
				var tip := foot+dir*(.189+.093*sin(leaf+j))+UP*(.056+.139*cos(i+leaf*2.43))
				var center := foot.lerp(tip,.51)+UP*.038
				var n := (UP*.82+dir*.49).normalized()
				var tint := hue.lerp(light,.19+.19*cos(i+leaf*3.1))
				_tri(foot,center-half,tip,tint,n,.027)
				_tri(foot,tip,center+half,tint.darkened(.092),n,.027)
			if (j+i+variant)%3!=0 and end.y<2.02:
				var radius := .051+.009*cos(j+i*1.15)
				var neck := end-UP*.044
				_tri(end-side*.007,end+side*.007,neck,wood,along,.027)
				_tri(end-along*.007,end+along*.007,neck,wood,side,.027)
				var red := Color("ba2d1b").lerp(Color("e46b21"),.31+.27*sin(i+j*2.1))
				_berry(neck-UP*radius,radius,red,false)

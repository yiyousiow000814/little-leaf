extends "res://town/reg_grove.gd"
## Street and orchard cherries share a silhouette and seasonal mesh cache.

func _sakura(variant: int):
	# Branches share the same elbows and crown centres in both detail levels.
	# Four habits range from a horizontal double fan to a taller open vase.
	if month==4:
		_out.set_uv2(Vector2.ZERO)
	var wood := Color("6b5a55")
	var n := 4 if _far else 8
	var angle := TURN*variant
	var fork := UP*(.61+.043*variant)
	var bend := fork + _dir(angle)*(.171-.025*variant) + UP*.289
	var leader := bend + UP*(.476+.081*variant) - _dir(angle)*.164
	var start := fork*.45+_dir(angle)*.042
	_stem(-UP*.17,start,.098,.078,wood,n)
	_stem(start,fork,.082,.068,wood,n)
	_stem(fork,bend,.081,.063,wood,n)
	_stem(bend,leader,.064,.042,wood,n)
	if not _far:
		for i in 5:
			_stem(UP*.108,_dir(1.257*i)*.148-UP*.026,.042,.021,wood,5)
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
		_cherry_cloud(at,a,size*.88,high)
		if not _far:
			# Small sunlit sprays break the outline of the larger flowering branches.
			for k in 5:
				var theta := a+float(k-2)*1.26+.38*sin(i*7.2)
				var offset := _dir(theta)*(.78+.15*sin(i+k*2.1))+UP*(-.105+.32*cos(i+k*4.2))
				_cherry_cloud(at+size*offset,theta,size*(.433+.108*cos(i*1.94+k)),high)
		if not _far and i<6:
			var tip := elbow+axis.cross(UP)*.211+axis*.124+UP*.157
			_stem(elbow,tip,.023,.007,wood,4)
			_cherry_cloud(tip,a+1.84,.214,high*.7)


func _blossom_face(a: Vector3,b: Vector3,c: Vector3,center: Vector3,hue: Color):
	var flip := (c-a).cross(b-a).dot(a-center)<0.
	for p: Vector3 in [a,c if flip else b,b if flip else c]:
		var n := ((p-center)*Vector3(1.,1.4,1.)).normalized()
		_out.set_normal((n+UP*.34).normalized())
		_out.set_color(hue.lerp(_palette[4],.21+.19*n.y))
		_out.set_uv(Vector2(.028,1.))
		_out.add_vertex(p)


func _sprig(at: Vector3, normal: Vector3, span: float, tint: Color):
	# Two crossed flowering sprays follow each twig rather than the camera.
	var side := normal.cross(UP).normalized()
	var rise := side.cross(normal)
	for k in 2:
		var u := (side if not k else normal)*span
		var v := rise*span*.85
		var outward := normal if not k else -side
		var vertices := [at-u-v,at+u-v,at+u+v,at-u+v]
		var corners := [Vector2(-1.,-1.),Vector2(1.,-1.),Vector2(1.,1.),Vector2(-1.,1.)]
		for i in [0,1,2,0,2,3]:
			_out.set_normal((outward*.34+normal+UP*.53).normalized())
			_out.set_color(tint)
			_out.set_uv(Vector2(.03,1.))
			_out.set_uv2(corners[i])
			_out.add_vertex(vertices[i])
	_out.set_uv2(Vector2.ZERO)


func _cherry_cloud(at: Vector3,a: float,r: float,tier: float):
	var upper := at+UP*r*.806
	var lower := at-UP*r*.48
	var last := Vector3.ZERO
	var last_inner := Vector3.ZERO
	var n := 6 if _far else (14 if r>.31 else 8)
	for i in range(n+1):
		var t := TAU*(i%n)/n+a
		var d := _dir(t)
		var wave := cos(3.*t+a)*.099+.07*sin(5.*t)+.04*cos(7.*t+2.*a)
		var edge := at+r*(d*(1.+wave)+UP*(.163*sin(4.*t+a)-.068))
		var inner := at+r*(d*(.76+wave*.8)+UP*(.495+.097*cos(3.*t)))
		if i:
			var rim := _dir(t-PI/n)
			var lit := .46+.37*tier+.12*sin(3.*t)
			var shadow := _palette[0].lerp(_palette[1],lit)
			var bright := _palette[2].lerp(_palette[3],lit)
			var cap := _palette[3].lerp(_palette[4],lit)
			_blossom_face(lower,last,edge,at,shadow)
			if _far:
				_blossom_face(upper,last,edge,at,bright)
			else:
				_blossom_face(last_inner,last,edge,at,_palette[1].lerp(bright,lit*.77))
				_blossom_face(last_inner,edge,inner,at,bright)
				_blossom_face(upper,last_inner,inner,at,cap)
				var root := last.lerp(edge,.48)
				if month==4 and i%2:
					var plane := (rim+UP*.45*sin(t*4.+a)).normalized()
					var spray := root+plane*.025
					_sprig(spray,plane,minf(.139,r*.51),bright.lerp(cap,.42))
				if month==4 and r>.3 and i%2:
					# Small sprays break the tips of the crown, including its underside.
					var right := rim.cross(UP)
					var eye := root+rim*r*.042
					var size := (.038+.011*sin(t*7.+a)) if r>.31 else .029
					var normal := (rim+UP*(.61*cos(t*4.))).normalized()
					var vertical := right.cross(normal)
					for j in 5:
						var p := j*TAU/5.+a
						var axis := right*cos(p)+vertical*sin(p)
						var tip := eye+axis*size+normal*.012
						var wing := axis.cross(normal)*size*.35
						var waist := eye.lerp(tip,.76)
						_tri(eye,waist+wing,tip,cap,normal,.033)
						_tri(eye,tip,waist-wing,bright,normal,.033)
					if r>.31 and i%2:
						_brush(root,rim*.57-UP*.87,.097,.038,bright,.028)
				elif month!=4 and i%2:
					_spray(root,rim,r*.31,bright,-.28)
		last=edge
		last_inner=inner

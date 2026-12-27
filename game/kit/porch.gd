extends RefCounted
## Local dimensions in metres. The front wall faces +Z.
## One indexed surface for tinted pieces and one for the shared brass fittings.

const REED := Color("d59d58")
const FIBRE := Color("f3cd82")
const CANE := Color("946037")
const CORD := Color("c1996c")
const OXIDE := Color("bb5133")
const SEA := Color("438e88")
const SHADE := Color("37474a")
const CHALK := Color("ffedc8")

var _paint: SurfaceTool
var _brass: SurfaceTool
var _buf: SurfaceTool


func dress(parent: Node3D, clay: bool, mats: Dictionary, plants, _climate) -> void:
	_paint = SurfaceTool.new()
	_brass = SurfaceTool.new()
	for tool: SurfaceTool in [_paint, _brass]:
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	_buf = _paint
	if clay:
		_hanging_pot(parent, plants)
		_sweep()
		_watering_can()
	else:
		_creel()
		_drying_net()
		_hawser()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = .74
	_paint.set_material(mat)
	_brass.set_material(mats.brass)
	var item := MeshInstance3D.new()
	item.name = "Gardening" if clay else "Fishing"
	var mesh := ArrayMesh.new()
	for tool: SurfaceTool in [_paint, _brass]:
		tool.index()
		tool.commit(mesh)
	item.mesh = mesh
	parent.add_child(item)
	_paint = null
	_brass = null
	_buf = null


func _point(p: Vector3, normal: Vector3, tint: Color) -> void:
	_buf.set_color(tint)
	_buf.set_normal(normal)
	_buf.add_vertex(p)


func _join(a: Array, b: Array, n: Array, m: Array, tint: Color) -> void:
	for i in a.size():
		_point(a[i-1], n[i-1], tint)
		_point(a[i], n[i], tint)
		_point(b[i], m[i], tint)
		_point(a[i-1], n[i-1], tint)
		_point(b[i], m[i], tint)
		_point(b[i-1], m[i-1], tint)


# Continuous sections follow the bend. Transport each cross-section so that
# tight basket handles and full rings have neither open elbows nor internal caps.
func _tube(path: Array, r: float, tint: Color, sides := 6, tip := -1., closed := false) -> void:
	var old := []
	var normals := []
	var axis := Vector3.ZERO
	var last := path.size()-1
	for j in path.size():
		var here: Vector3 = path[j]
		var before: Vector3 = path[last-1 if closed and j==0 else maxi(0,j-1)]
		var after: Vector3 = path[1 if closed and j==last else mini(last,j+1)]
		var tangent := (after-before).normalized()
		if j == 0:
			axis = Vector3.RIGHT if absf(tangent.x)<.85 else Vector3.BACK
		axis = axis.slide(tangent).normalized()
		var lateral := axis.cross(tangent)
		var width := r if tip<0. else lerpf(r,tip,float(j)/last)
		var ring := []
		var row := []
		for i in sides:
			var angle := i*TAU/sides
			var outward := axis*cos(angle)+lateral*sin(angle)
			row.append(outward)
			ring.append(here+width*outward)
		if j>0:
			_join(old,ring,normals,row,tint)
		if not closed and (j==0 or j==last):
			var face := tangent if j==last else -tangent
			var sign_i := 1 if j==last else -1
			for i in sides:
				_point(here,face,tint)
				_point(ring[i],face,tint)
				_point(ring[(i+sign_i+sides)%sides],face,tint)
		old = ring
		normals = row


func _round(at: Vector3, r: float, wire: float, tint: Color, segments := 24) -> void:
	var path := []
	for i in segments+1:
		var a := TAU*i/segments
		path.append(at+Vector3(cos(a),0,sin(a))*r)
	_tube(path,wire,tint,6,-1.,true)


# Radius/height profile. Each turn has its own crease and smooth radial normals.
func _throw(at: Vector3, profile: Array, tint: Color, segments := 24) -> void:
	for j in range(1,profile.size()):
		var a: Vector2 = profile[j-1]
		var b: Vector2 = profile[j]
		var lo := []
		var hi := []
		var norm := []
		for i in segments:
			var t := TAU*i/segments
			var d := Vector3(cos(t),0,sin(t))
			lo.append(at+a.x*d+Vector3.UP*a.y)
			hi.append(at+b.x*d+Vector3.UP*b.y)
			norm.append((d*(b.y-a.y)+Vector3.UP*(a.x-b.x)).normalized())
		_join(lo,hi,norm,norm,tint)


func _hanging_pot(parent: Node3D, plants) -> void:
	# Three cords pass under the base and meet at a small screw hook.
	var at := Vector3(-3.494,1.913,2.908)
	var top := at+Vector3.UP*.921
	var soffit := Vector3(at.x,2.98+(3.1-at.z)*1.75/3.1,at.z)
	_tube([top,soffit+Vector3.UP*.008],.013,SHADE)
	var slope := Vector3(0,3.1,1.75).normalized()
	_tube([soffit-slope*.031,soffit+slope*.004],.052,CANE,12,.068)
	_throw(at,[Vector2(.003,0),Vector2(.086,0),Vector2(.128,.036),
			Vector2(.165,.102),Vector2(.183,.206),Vector2(.153,.205),
			Vector2(.147,.165)],Color("ce6941"))
	_round(at+Vector3.UP*.199,.18,.018,OXIDE)
	_round(at+Vector3.UP*.152,.174,.008,CHALK)
	_round(at+Vector3.UP*.129,.17,.005,CHALK)
	_tube([at+Vector3.UP*.162,at+Vector3.UP*.178],.159,Color("5c3824"),20)
	for j in 3:
		var d := Vector3.RIGHT.rotated(Vector3.UP,j*TAU/3.+.61)
		_tube([at+Vector3.DOWN*.005,at+.106*d+Vector3.UP*.007,
			at+.171*d+Vector3.UP*.09,at+.203*d+Vector3.UP*.207,top],.008,FIBRE)
	_buf = _brass
	_tube([top-Vector3.UP*.056,top+Vector3.UP*.034],.025,Color.WHITE,10,.017)
	_buf = _paint
	var blooms := Node3D.new()
	blooms.name = "Nasturtiums"
	blooms.position = at+Vector3.UP*.178
	blooms.scale = Vector3(.8,.91,.76)
	parent.add_child(blooms)
	plants.flowers(blooms,Vector3.ZERO,1)
	# Trailing shoots, each with two alternating rows of folded leaves.
	for i in 3:
		var out := Vector3.BACK.rotated(Vector3.UP,(i-1)*1.26)
		var side := out.cross(Vector3.UP)
		var path := [at+Vector3.UP*.169,at+.153*out+Vector3.UP*.257]
		for j in 9-i:
			var p := at+out*(.211+.014*sin(j*.76))+side*.031*sin(j*.55+i)+Vector3.UP*(.225-j*.063)
			path.append(p)
			var aim := side*(1 if j%2 else -1)
			var tip := p+aim*.057+out*.018-Vector3.UP*.068
			var mid := p.lerp(tip,.47)+out*.013
			var wing := (aim*.025+Vector3.UP*.022)
			var tint := Color("699a44").lerp(Color("b3c64a"),j*.078)
			for s: int in [-1,1]:
				var shoulder := mid+wing*s-out*.012
				var normal := (shoulder-p).cross(tip-p).normalized()
				for axis in [normal,-normal]:
					_point(p,axis,tint)
					_point(tip if axis==normal else shoulder,axis,tint)
					_point(shoulder if axis==normal else tip,axis,tint)
		_tube(path,.005,Color("516b39"),5,.002)


func _sweep() -> void:
	var heel := Vector3(1.218,.003,2.869)
	var neck := Vector3(1.198,.363,2.813)
	var grip := Vector3(1.083,1.588,2.681)
	_tube([neck-Vector3.UP*.082,grip],.024,CANE,10,.019)
	for i in 4:
		var p := neck.lerp(grip,.838+i*.019)
		_tube([p,p+(grip-neck)*.015],.022,SEA if i!=1 else CHALK,9)
	for i in 31:
		var u := (i-15)/15.
		var foot := heel+Vector3(.179*u,.004+.011*u*u,.032*sin(i*1.971))
		var mid := neck.lerp(foot,.61)+Vector3(.014*u,0,.016)
		_tube([neck+Vector3(.031*u,.022,.014*sin(i)),mid,foot],.009,
				REED.lerp(FIBRE,.5+.47*sin(4.1*i)),5,.016)
	for i in 3:
		var path := []
		for j in 17:
			var a := j*TAU/16.
			path.append(neck+Vector3((.062+i*.013)*cos(a),-.025-i*.025,.032*sin(a)))
		_tube(path,.008,OXIDE if i!=1 else CANE,5,-1.,true)


func _watering_can() -> void:
	var at := Vector3(-4.084,.003,1.81)
	var enamel := Color("6b9e8e")
	_throw(at,[Vector2(.151,0),Vector2(.186,.026),Vector2(.179,.266),
			Vector2(.168,.293),Vector2(.119,.32),Vector2(.094,.32),
			Vector2(.093,.292)],enamel)
	_round(at+Vector3.UP*.021,.184,.011,SEA)
	_round(at+Vector3.UP*.317,.102,.009,SHADE)
	_tube([at+Vector3.UP*.277,at+Vector3.UP*.281],.115,SHADE,20)
	# Two bent grips. A wood sleeve fits over the crown of the carrying bail.
	for j in 2:
		var path := []
		for i in 17:
			var a := i*PI/16.
			path.append(at+(Vector3(.178*cos(a),.24+.265*sin(a),0) if j==0
					else Vector3(0,.151+.113*cos(a),-.169-.153*sin(a))))
		_tube(path,.013,SEA,8)
		if j==0:_tube(path.slice(5,12),.024,CANE,10)
	var elbow := at+Vector3(0,.086,.151)
	var lip := at+Vector3(0,.36,.528)
	var axis := (lip-elbow).normalized()
	_tube([elbow,lip],.046,enamel,16,.021)
	_tube([lip,lip+.066*axis],.026,SHADE,16,.075)
	_buf = _brass
	var rose := lip+.074*axis
	_tube([lip+.057*axis,rose],.077,Color.WHITE,20)
	_buf = _paint
	var tangent := Vector3.RIGHT.cross(axis)
	for j in 19:
		var a := j*2.4
		var p := rose+(Vector3.RIGHT*cos(a)+tangent*sin(a))*.014*sqrt(j)
		_tube([p,p+.002*axis],.004,SHADE,5)
	for i in 6:
		var p := at+Vector3(-.18,.051+i*.038,0)
		_tube([p,p-Vector3.RIGHT*.009],.009,SHADE,6)

func _creel() -> void:
	var at := Vector3(3.437,.006,2.829)
	# Bulging splits weave past tapering stakes and fold back into the mouth.
	var profile := [Vector2(.174,0),Vector2(.224,.081),Vector2(.257,.236),
			Vector2(.249,.37),Vector2(.197,.467),Vector2(.135,.499),Vector2(.132,.545)]
	_throw(at,profile,Color("996231"))
	_tube([at+Vector3.UP*.474,at+Vector3.UP*.48],.152,Color("4b3021"),16)
	for i in 20:
		var radial := Vector3.RIGHT.rotated(Vector3.UP,i*TAU/20.)
		var path := []
		for p: Vector2 in profile:
			path.append(at+radial*p.x+Vector3.UP*p.y)
		_tube(path,.011,REED,5)
	for i in 16:
		var h := .025+.031*i
		var j := 1
		while profile[j].y < h:j+=1
		var a: Vector2 = profile[j-1]
		var b: Vector2 = profile[j]
		var radius := lerpf(a.x,b.x,inverse_lerp(a.y,b.y,h))
		var path := []
		for k in 41:
			var r := radius+.004+.012*cos(k*PI*.5+i*PI)
			path.append(at+Vector3.UP*h+Vector3.RIGHT.rotated(Vector3.UP,k*TAU/40.)*r)
		_tube(path,.011,REED if i%4 else FIBRE,5,-1.,true)
	_round(at+Vector3.UP*.544,.13,.019,FIBRE)
	_round(at+Vector3.UP*.051,.213,.016,OXIDE)
	_round(at+Vector3.UP*.395,.243,.015,OXIDE)
	# Arched split cane handle with a bound grip.
	var handle := []
	for j in 19:
		var a := j*PI/18.
		handle.append(at+Vector3(.235*cos(a),.425+.351*sin(a),.012*sin(a)))
	_tube(handle,.017,CANE,7)
	_tube(handle.slice(6,13),.023,OXIDE,8)


func _drying_net() -> void:
	# The peg sits on the corner post, clear of the outer shutter.
	var root := Vector3(3.545,2.704,2.819)
	_tube([root+Vector3(0,0,-.336),root+Vector3.BACK*.034],.028,CANE,9)
	_buf = _brass
	_tube([root+Vector3.BACK*.022,root+Vector3.BACK*.057],.035,Color.WHITE,10)
	_buf = _paint
	var rows := []
	for i in 15:
		var v := i/14.
		var row := []
		for j in 7:
			var u := (j-3.)/3.
			var x := (.233+.038*sin(v*PI))*u*minf(1.,.035+v*2.95)
			var y := -v*(1.552-.197*u*u+.063*u)
			var z := .067*sin(j*2.91+v*2.)*v
			row.append(root+Vector3(x,y,z))
		rows.append(row)
	var cord := Color("759889")
	for i in 14:
		for j in 6:
			var t := (i+j)%2
			_tube([rows[i][j+t],rows[i+1][j+1-t]],.0055,cord,4)
	for j in [0,6]:
		var line := []
		for row in rows:line.append(row[j])
		_tube(line,.013,CORD,6)
	_tube(rows.back(),.013,CORD)
	for i in 5:
		var j := 6*(i%2)
		var p: Vector3 = rows[4+2*i][j]
		_throw(p,[Vector2(.009,-.117),Vector2(.051,-.08),Vector2(.068,-.027),
				Vector2(.068,.033),Vector2(.048,.086),Vector2(.011,.117)],
				OXIDE if i%2 else SEA,12)
		_tube([p-Vector3.UP*.031,p+Vector3.UP*.031],.07,CHALK,12)


func _hawser() -> void:
	# The loose end of the coiled line runs back through a wooden peg.
	var hook := Vector3(4.015,1.807,1.227)
	_tube([hook-Vector3.RIGHT*.181,hook+Vector3.RIGHT*.122],.032,CANE,9)
	_buf = _brass
	_tube([hook+Vector3.RIGHT*.111,hook+Vector3.RIGHT*.137],.043,Color.WHITE,12)
	_buf = _paint
	var path := []
	for i in 113:
		var a := TAU*i/16.
		var u := i/112.
		path.append(hook+Vector3(.197*u-.081,.053+(.413-.042*u)*(cos(a)-1),
				.217*sin(a)+.022*sin(1.21*a)))
	path.append(hook+Vector3(.137,-.152,-.143))
	path.append(hook+Vector3(.129,-.537,-.204))
	path.append(hook+Vector3(.096,-.872,-.245))
	_tube(path,.016,CORD,6)
	for j in 3:
		var wrap := []
		for i in 17:
			var a := i*TAU/16.
			wrap.append(hook+Vector3(.022+.124*cos(a),-.114-j*.027,.224*sin(a)))
		_tube(wrap,.014,OXIDE,5,-1.,true)

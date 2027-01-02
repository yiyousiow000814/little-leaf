extends RefCounted
## 樱花瓣：落在地上的，和空中慢慢飘的。樱花车站先用，樱花小镇的街和染井村可以用同一份。
## settle(parent,spots)：spots 是地面上的点（父节点坐标），一片一个点。
## drift(parent,box,count)：box 是花瓣飘的空间，底面就是地面。
## 材质在 coats 里，曝光和天光每帧跟车站别的材质一起传。
## 多远看得到跟画质设置走：地上的高画质 20 米（低 10、中 15、最高 28），跟原来一样。空中的高画质 28 米。
const GROUND:=20.
const AIR:=28.
const SHADER=preload("res://terrain/sakura_stop/petals.gdshader")
const TINTS=["ffdae4","ffe8ee","ffcddb"]
const OUTLINE=[[-1,0],[-.55,.36],[-.05,.62],[.42,.70],[.78,.54],[1,.26],[.78,0],[1,-.26],[.78,-.54],[.42,-.70],[-.05,-.62],[-.55,-.36]]
var coats: Array[ShaderMaterial]=[]
var rng:=RandomNumberGenerator.new()
var still:ArrayMesh
var flying:ArrayMesh
var quality:Node

func _init(quality_node:Node,seed_value:=740):
	quality=quality_node
	rng.seed=seed_value
	still=petal(.10,false)
	flying=petal(.34,true)
	quality.changed.connect(far)
	far()

func petal(curl:float,falling:bool)->ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rim:=[]
	for p in OUTLINE:rim.append(Vector3(p[0],(p[1]*p[1]+pow(maxf(p[0],0.),2.)*.6)*curl,p[1])*.024)
	for j in 12:
		for v in [Vector3(.004,0,0),rim[(j+1)%12],rim[j]]:
			st.set_normal(Vector3(-v.x*curl*30.,1.,-v.z*curl*30.).normalized())
			st.add_vertex(v)
	var mesh:=st.commit()
	var coat:=ShaderMaterial.new()
	coat.shader=SHADER
	coat.set_shader_parameter("fall",1. if falling else 0.)
	coat.set_shader_parameter("lit_k",Vector3(1.,.97,.94))
	mesh.surface_set_material(0,coat)
	coats.append(coat)
	return mesh

# 一格的角到格子中心有 .71 格远。着色器在格子被关掉以前就把花瓣慢慢缩小到没有，所以不会一整格突然不见
func far(_keys=[]):
	coats[0].set_shader_parameter("reach",quality.reach("plants",GROUND)-5.*.71)
	coats[1].set_shader_parameter("reach",quality.reach("plants",AIR)-10.*.71)

func batch(parent:Node3D,mesh:ArrayMesh,rows:Array,cell:float,metres:float):
	# 切成小格，远的整格不画
	var bins:={}
	for row in rows:
		var key:=Vector2i(floori(row[0].origin.x/cell),floori(row[0].origin.z/cell))
		if not bins.has(key):bins[key]=[]
		bins[key].append(row)
	for key in bins:
		var centre:=Vector3((key.x+.5)*cell,0.,(key.y+.5)*cell)
		var multi:=MultiMesh.new()
		multi.transform_format=MultiMesh.TRANSFORM_3D
		multi.use_colors=true
		multi.use_custom_data=true
		multi.mesh=mesh
		multi.instance_count=bins[key].size()
		for i in multi.instance_count:
			var row=bins[key][i]
			multi.set_instance_transform(i,Transform3D(row[0].basis,row[0].origin-centre))
			multi.set_instance_color(i,Color(TINTS[rng.randi()%3]))
			multi.set_instance_custom_data(i,row[1])
		var node:=MultiMeshInstance3D.new()
		node.multimesh=multi
		node.position=centre
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.extra_cull_margin=6.
		quality.distance(node,"plants",0.,metres)
		parent.add_child(node)

func settle(parent:Node3D,spots:Array,lift:=.011):
	var rows:=[]
	for p in spots:
		var b:=Basis(Vector3.UP,rng.randf()*TAU)*Basis(Vector3.RIGHT,rng.randf_range(-.22,.22))*Basis(Vector3.BACK,rng.randf_range(-.22,.22))
		rows.append([Transform3D(b.scaled(Vector3.ONE*rng.randf_range(.85,1.25)),p+Vector3.UP*lift),Color(rng.randf(),0,0,0)])
	batch(parent,still,rows,5.,GROUND)

func drift(parent:Node3D,box:AABB,count:int):
	var rows:=[]
	for i in count:
		var p:=box.position+Vector3(rng.randf()*box.size.x,0.,rng.randf()*box.size.z)
		rows.append([Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*rng.randf_range(1.,1.6)),p),Color(rng.randf(),rng.randf(),rng.randf(),box.size.y)])
	batch(parent,flying,rows,10.,AIR)

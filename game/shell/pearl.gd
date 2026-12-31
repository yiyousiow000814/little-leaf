extends RefCounted
var _scene_quality=preload("res://quality/access.gd").current()

const Finish=preload("res://shell/nacre.gd")
const PILES={"pier22":[2091,2433,2721,3693,3981,4269],"pier35":[1092,1380,1722,2280,2784,4926],"pier36":[1458,1746,2034]}
var records:Array

func _init(rows=null):
	records=rows if rows!=null else JSON.parse_string(FileAccess.get_file_as_string("res://shell/pearl.json")).buildings
var finishes=[]
var lamps=[]
var panels=[]
var previous=-1.
var removed={}
var previous_end=0
var climate
var hour=12.
var poses={}

func prepare(scene):
	var owners=JSON.parse_string(FileAccess.get_file_as_string("res://shell/island_owners.json")).owners
	var by_id={}
	for record in records:
		by_id[int(record.id)]=record
	for home in scene.survey.homes:
		var id=int(home.id)
		if not by_id.has(id):continue
		var row=by_id[id]
		home.door=row.door
		home.base=row.base
		home.vector=row.vector
		home.width=row.width
		home.depth=row.size[0]*.46
		if not owners.has(str(id)):continue
		var old=owners[str(id)]
		for k in old.groups:removed[k]=true
		previous_end=maxi(previous_end,int(old.collision[0]+old.collision[1]))
	assert(previous_end==102246 and removed.size()==281)
	scene.survey.positions=scene.survey.positions.filter(func(p): return not (p[0]=="lamp" and absf(p[1]-5871.4)<.02 and absf(p[2]-15782.3)<.02))

# Spans index the frozen street survey, not the replacement shells.
static func adjust(key,vertices,position):
	if key=="objects163_438":
		assert(vertices.size()==1551)
		return vertices.slice(0,840)+vertices.slice(1263)
	if key=="fence11":
		assert(vertices.size()==10368)
		return vertices.slice(0,8784)
	if position and PILES.has(key):
		for n in PILES[key]:
			for j in range(n,n+288):
				if vertices[j].y>2.:vertices[j].y-=.34
	return vertices

func install(scene,points,stone):
	for n in [103776,103824,103872,104016,104064,104112,106497,106545,106593,106641,106689,106929,107229,107277,107325]:
		for j in range(n,n+48):
			if points[j].y>2.:points[j].y-=.34
	var faces=points.slice(previous_end,188781)+points.slice(189969,614526)+points.slice(614568)
	var source=FileAccess.open("res://shell/pearl.bin",FileAccess.READ)
	for row in records:
		faces.append_array(install_row(scene,source,row,stone))
	assert(source.get_position()==source.get_length())
	source.close()
	return faces

static func skip(file,count):
	for i in count:
		file.get_32()
		var size=file.get_32()
		file.seek(file.get_position()+size)

func install_row(scene,source,row,stone,distant=false):
	var id=int(row.id)
	var room=row.get("interior",{})
	var local=Transform3D.IDENTITY
	var root=Node3D.new()
	root.name="Shell_"+str(id)
	scene.add_child(root)
	var spec={"sites":{},"parts":room.get("parts",{})}
	var foot=Vector3.ZERO
	var center=Vector3.ZERO
	var outside=Vector3.BACK
	var side=Vector3.RIGHT
	if id>=0:
		foot=Vector3(row.door[0],row.base,row.door[1])
		center=Vector3(row.center[0],row.base,row.center[1])
		outside=Vector3(row.vector[0],0,row.vector[1])
		side=Vector3(outside.z,0,-outside.x)
		var newfoot=scene.relocation.world_point(id,foot)
		var rotation=Basis.looking_at(scene.relocation.world_point(id,foot-outside)-newfoot,Vector3.UP)
		local=Transform3D(rotation,newfoot-rotation*foot)
		if newfoot==foot and scene.relocation.world_point(id,foot-outside)==foot-outside:local=Transform3D.IDENTITY
		root.transform=local
		poses[id]=[local*foot,local.basis*side,local.basis*outside,local*center]
		spec.sites["Shop"+str(id)]=[[center.x,center.z,center.y],row.angle]
		var bulbs=room.get("lights",[])
		if bulbs.is_empty() and id!=0:
			bulbs=[[[center.x,center.z,center.y+minf(2.75,row.height*.59)],"ffd7a1",minf(6.,row.height),1.45]]
		for lamp in ([] if distant else bulbs):
			var light=OmniLight3D.new()
			light.light_color=Color(lamp[1])
			light.position=Vector3(lamp[0][0],lamp[0][2],lamp[0][1])
			light.omni_range=lamp[2]
			light.distance_fade_enabled=true
			light.distance_fade_begin=19.
			light.distance_fade_length=9.
			lamps.append([light,lamp[3] if lamp.size()>3 else 1.42])
			root.add_child(light)
	var solid=scene.chunk(source).to_vector3_array()
	solid=local*solid
	for group in row.groups:
		var key=group[0]
		var mode=key.get_slice("|",1) if key.contains("|") else "body"
		if distant and mode not in ["outer","frame","glass","plinth","wingL","wingR"]:
			skip(source,3)
			continue
		var node=MeshInstance3D.new()
		node.name=key.replace("|","_")
		var arr=[]
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX]=scene.chunk(source).to_vector3_array()
		arr[Mesh.ARRAY_NORMAL]=scene.chunk(source).to_vector3_array()
		var col=scene.chunk(source)
		var cl=PackedColorArray()
		cl.resize(col.size())
		for j in range(0,col.size(),3):
			var tint=Color8(col[j],col[j+1],col[j+2])
			cl[j]=tint
			cl[j+1]=tint
			cl[j+2]=tint
		arr[Mesh.ARRAY_COLOR]=cl
		node.mesh=ArrayMesh.new()
		node.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		node.material_override=stone
		if Finish.KINDS.has(mode):
			var mat=Finish.make(mode,id==2023,id)
			var nave=id==2023 and mode in ["floor","nacre"]
			var reach=minf(3.85,foot.distance_to(center)) if mode=="night" else minf(10.,foot.distance_to(center)*1.67)
			Finish.frame(mat,center if nave else foot-outside*.22,side,outside,Vector2(14.5,12.) if nave else Vector2(row.size[0],row.size[1]),reach)
			node.material_override=mat
			finishes.append(mat)
			if mode in ["day","night"]:
				node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				_scene_quality.distance(node,"scenery",0.,60.)
			if mode=="nacre":_scene_quality.distance(node,"scenery",0.,62.)
		elif mode in ["wingL","wingR"]:
			var sign_x=1. if mode=="wingR" else -1.
			var pivot=foot-outside*.264+side*sign_x*(row.width*.5-.058)
			panels.append([node,pivot,sign_x,local*foot,0.])
		elif mode in ["lit","flame"]:
			var mat=StandardMaterial3D.new()
			mat.emission_enabled=true
			mat.emission=Color("ffb956")
			mat.emission_energy_multiplier=2.3
			node.material_override=mat
		elif key.begins_with("Shop") and not key.contains("|"):
			scene.shop_surface(node,spec)
		elif id>0 and mode not in ["frame","plinth"]:
			_scene_quality.distance(node,"scenery",0.,60.)
		root.add_child(node)
	return solid

func setup(scene):
	if not ("climate" in scene):
		climate=preload("res://shell/island_climate.gd").new()
		climate.setup(scene)
		climate.draw(scene,hour)
	illuminate(0.)

func illuminate(dark):
	if absf(previous-dark)<.001:return
	previous=dark
	for mat in finishes:mat.set_shader_parameter("night",dark)
	for bulb in lamps:bulb[0].light_energy=bulb[1]*(.69+.45*dark)

func advance(scene,dt):
	if climate:
		climate.advance(dt,0.)
		climate.draw(scene,hour)
		illuminate(climate.dark)
	for leaf in panels:
		var target=1. if scene.cam.position.distance_to(leaf[3]+Vector3.UP*1.48)<2.54 else 0.
		if target==leaf[4]:continue
		leaf[4]=move_toward(leaf[4],target,dt*1.47)
		var spin=Basis(Vector3.UP,-leaf[2]*smoothstep(0.,1.,leaf[4])*1.55)
		leaf[0].transform=Transform3D(spin,leaf[1]-spin*leaf[1])

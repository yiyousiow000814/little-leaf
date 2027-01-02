extends "res://terrain/stream_quality.gd"
const Trim=preload("res://terrain/stations/trim.gd")
const NAMES=["leaf","forest","coast"]
const FINISH={"wood":.80,"board":.82,"stone":.92,"rough":.95,"paint":.62,"glass":.12,"glass_clear":.12}
var site:Node3D
var current=-1
var papers=[]
var timber=[]
var glazing:ShaderMaterial
var lighting=preload("res://terrain/stations/lighting.gd").new()
var masonry={}
var hands=[]
var tie_mesh:ArrayMesh

func _stream(eye):
	var next=-1
	for k in [1,2]:
		if eye.distance_to(Trim.ORIGINS[k])<1100.:next=k
	if next==current:return
	if site:
		site.queue_free()
		site=null
		papers.clear()
		timber.clear()
		glazing=null
		lighting.pools.clear()
		hands.clear()
		tie_mesh=null
	current=next
	if next<0:return
	site=Node3D.new()
	add_child(site)
	site.position=Trim.ORIGINS[next]
	var folder="res://terrain/stations/"+NAMES[next]+"/"
	var parts=JSON.parse_string(FileAccess.get_file_as_string(folder+"parts.json"))
	var kit=[]
	for key in parts:
		var doc=GLTFDocument.new()
		var state=GLTFState.new()
		var err=doc.append_from_buffer(FileAccess.get_file_as_bytes(folder+parts[key]),folder,state)
		if err!=OK:
			push_error("station "+key+" "+error_string(err))
			continue
		var part=doc.generate_scene(state)
		part.name=key
		site.add_child(part)
		for m in part.find_children("*","MeshInstance3D",true,false):
			if current==2 and key=="站前广场的地面":
				preload("res://terrain/stations/paving.gd").dress(m)
			for index in m.mesh.get_surface_count():
				var coat=m.mesh.surface_get_material(index)
				if coat and coat.resource_name=="glass":
					preload("res://terrain/stations/panes.gd").bind(m)
					break
			for s in m.mesh.get_surface_count():
				var mat=m.mesh.surface_get_material(s)
				if mat:
					if mat.resource_name=="lamp_paper":lighting.shades(site,m,s)
					var style=finish(mat)
					if style:m.mesh.surface_set_material(s,style)
			if key=="铁轨":
				tie_mesh=preload("res://terrain/stations/tie.gd").sample(m.mesh,current,site.position)
				if current==2:Trim.approach(m,site.position)
			if key.begins_with("碎石"):
				ballast(m)
				m.visible=false
			elif key.begins_with("远看"):
				m.visibility_range_begin=120. # quality: ok authored paired roof transition
			elif key.ends_with("瓦"):
				m.visibility_range_end=120. # quality: ok authored paired roof transition
			elif key.begins_with("花"):
				m.visibility_range_end=50. # quality: ok design close foliage
		if key in ["矮石墙","铁护栏"]:
			site.remove_child(part)
			kit.append(part)
	if current==0:
		preload("res://terrain/stations/freight.gd").build(site,masonry.stone,kit)
		for part in kit:part.free()
	preload("res://terrain/stations/tactile.gd").build(site,folder,masonry.stone,deg_to_rad(6.92) if current==2 else 0.)
	fixtures()
	details()
	Trim.Joint.shoulders(site,current,masonry.rough)
	underlay()
	preload("res://terrain/stations/paving.gd").build(site,current,masonry.stone)
	_process(0.)

func finish(mat):
	var kind=mat.resource_name
	if kind in ["wood","board"] and mat.albedo_texture:
		var wood=ShaderMaterial.new()
		wood.shader=preload("res://terrain/stations/timber.gdshader")
		wood.set_shader_parameter("timber",mat.albedo_texture)
		wood.set_shader_parameter("surface_roughness",FINISH[kind])
		timber.append(wood)
		return wood
	if kind=="glass":
		if not glazing:
			glazing=ShaderMaterial.new()
			glazing.shader=preload("res://terrain/stations/window.gdshader")
		return glazing
	if kind=="leaf":
		var leaf=ShaderMaterial.new()
		leaf.shader=preload("res://terrain/stations/leaf.gdshader")
		return leaf
	if kind in ["stone","rough","paint"]:
		if not masonry.has(kind):
			var wall=ShaderMaterial.new()
			wall.shader=preload("res://terrain/stations/masonry.gdshader")
			wall.set_shader_parameter("surface_roughness",FINISH[kind])
			wall.set_shader_parameter("grain",{"stone":.105,"rough":.135,"paint":.034}[kind])
			masonry[kind]=wall
		return masonry[kind]
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=false
	mat.metallic=0.
	mat.albedo_color=Color(.75,.73,.72)
	mat.roughness=FINISH.get(kind,.8)

	if kind=="glass_clear":
		mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color=Color(1,1,1,.16)
		mat.metallic_specular=.7
	if kind=="lamp_paper":
		mat.emission_enabled=true
		mat.emission=Color("ffd9a0")
		papers.append(mat)

func ballast(m):
	var rows=[[[9325.,64.,7054.69],[9341.6,64.30,7054.69],[9352.,64.30,7054.69]],
		[[3988.,75.7,7778.31],[4000.4,75.7,7778.31],[4005.,75.7,7778.31]],
		[[6142.09,19.30,10788.10],[6154.40,19.30,10786.61],[6159.07,19.30,10786.04]]][current]
	var step=Vector3(.747,0,6.155) if current==2 else Vector3(0,0,6.2)
	var rot=Basis(Vector3.UP,-PI*.5+(deg_to_rad(6.92) if current==2 else 0.))
	var axes=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/stations/leaf/axes.json")) if current==0 else []
	for line in rows.size():
		var start=rows[line]
		var count=19 if current==2 else (21 if current==0 and line==2 else 25)
		var spans=[]
		for i in count:
			var point=Vector3(start[0],start[1],start[2])+step*i
			if current==0:
				point.x=site.position.x+axes[line][i]
				rot=Basis(Vector3.UP,-PI*.5+atan2(axes[line][i+1]-axes[line][i],6.2))
			spans.append(Transform3D(rot,point-site.position))
		# Range checks are per MultiMesh centre. One long batch used to
		# vanish under the camera at both ends of a 155 m platform.
		for i in range(0,count,3):gravel(m.mesh,spans.slice(i,i+3))
	for j in Trim.Joint.JOINTS[current]:
		var position=Vector3(j[4],j[5]-.025,j[0])
		if current==2:position=Vector3(6142.09,0.,10788.1)+position.rotated(Vector3.UP,Trim.Joint.ANGLE)
		var frame=Basis(Vector3.UP,-j[1]*PI*.5+(Trim.Joint.ANGLE if current==2 else 0.))
		gravel(m.mesh,[Transform3D(frame.scaled_local(Vector3(1.,1.,.87)),position-site.position)])

func gravel(mesh,spans):
	var multi=MultiMesh.new()
	multi.transform_format=MultiMesh.TRANSFORM_3D
	multi.mesh=mesh
	multi.instance_count=spans.size()
	for i in spans.size():multi.set_instance_transform(i,spans[i])
	var part=MultiMeshInstance3D.new()
	part.multimesh=multi
	site.add_child(part)
	part.visibility_range_end=40. # quality: ok design near ballast

func _process(_dt):
	if not site:return
	var hour=get_parent().sky.hour
	var night=1.-smoothstep(-.09,.17,sin((hour-6.)*PI/12.))
	for wall in masonry.values():wall.set_shader_parameter("daylight",1.-night)
	for wood in timber:wood.set_shader_parameter("daylight",1.-night)
	if glazing:
		var sky=get_parent().sky.sky_mat
		glazing.set_shader_parameter("daylight",1.-night)
		glazing.set_shader_parameter("horizon",sky.get_shader_parameter("rim_col"))
		glazing.set_shader_parameter("zenith",sky.get_shader_parameter("mid_col"))
	lighting.update(get_parent().cam.global_position,night)
	for p in papers:p.emission_energy_multiplier=night*1.35
	for h in hands:h[0].rotation.z=-hour*TAU/h[1]

func fixtures():
	var models=get_parent().sky.world_lamps.models
	var posts=[]
	var styles=["小叶镇_大街_低","森林小镇_街上_低","海边小镇_大街和海边_低"]
	var positions=[
		[[9312.4,65.1,7064,7153,7163],[9333.3,65.25,7064],[9333.5,65.25,7158],[9333.8,65.25,7195],[9308.5,70.1,7059,7072],[9370.,70.57,7094.5],[9372.5,70.17,7123.6]],
		[[3979.9,76.8,7790,7804,7848.5,7862,7875,7900],[3994.2,76.8,7790,7878.6,7901],[3960.5,72.92,7815,7837,7846,7860,7871],[3950.6,69.17,7822.4],[3954.8,69.4,7838.5]],
		[[6136.1,20.4,10804.8],[6137.5,20.4,10816.2],[6145.6,20.4,10883.3],[6147.3,20.4,10896.7],[6167.5,20.4,10910.3],[6155.6,20.4,10911.8],[6122.7,12.85,10831.6],[6124.3,12.85,10845.],[6126.1,12.85,10859.9],[6128.7,12.85,10881.3],[6134.4,12.85,10894.9],[6110.5,12.1,10828.1],[6112.5,12.1,10846.5],[6114.3,12.1,10861.4],[6118.,12.1,10886.8],[6105.3,12.1,10870.6]]]
	for row in positions[current]:
		for j in range(2,row.size()):
			posts.append(models.pose(Vector3(row[0],row[1],row[j])-site.position,0.))
	models.batch(site,styles[current],posts)
	lighting.posts(site,posts,models.lights(styles[current]))
	# Indirect warm light under the otherwise unlit platform canopies.
	if current==0:
		for x in [9318.3,9333.3]:
			for z in [7074.,7084.,7094.,7122.,7132.,7142.]:
				if x>9320. and z<7128. and z>7100.:continue
				lighting.add(site,Vector3(x,68.35,z)-site.position,Color("ffdfb3"),3.65,8.5)
	var near=PI/2.
	if current==0:
		sign_at("小叶车站 东口",Vector3(9369.4,74.28,7109),near,.62)
		sign_at("小叶车站 东口",Vector3(9361.2,73.76,7100.9),PI,.46)
		sign_at("小叶车站 东口",Vector3(9361.2,73.76,7117.1),0.,.46)
		sign_at("小叶车站",Vector3(9304.6,74.9,7077.9),PI,.90,Color.WHITE)
		sign_at("小叶车站",Vector3(9304.6,74.9,7152.1),0.,.90,Color.WHITE)
	if current==1:
		sign_at("森林车站",Vector3(3964.05,76.7,7828),-near,.60)
		sign_at("出口",Vector3(3979.72,79.3,7811.8),near,.27)
	if current==2:
		sign_at("海 边 车 站",Vector3(6127.7,17.37,10852.2),-near+deg_to_rad(6.92),.59,Color("315763"))
		sign_at("Seaside Station",Vector3(6127.7,16.98,10852.2),-near+deg_to_rad(6.92),.17)
		sign_at("明信片和旧书",Vector3(6131.1,17.32,10870.9),-near+deg_to_rad(6.92),.27)
		sign_at("租单车和太阳伞",Vector3(6121.,15.25,10824.3),0.,.19)
		sign_at("洗手间",Vector3(6123.5,15.12,10889.),PI,.20)
	var boards=[
		[[9318.3,67.52,7078.8,7090.,7132.4],[9333.3,67.67,7090.,7137.8]],
		[[3982.85,79.2,7822.75,7839.25],[3994.2,79.2,7811.7,7833.3,7857.15]],
		[[6141.97,22.92,10831.07],[6144.62,22.92,10852.9],[6146.61,22.92,10869.28],[6151.07,22.92,10810.57],[6153.72,22.92,10832.41],[6157.69,22.92,10865.17],[6159.02,22.92,10876.1]]]
	for row in boards[current]:
		for j in range(2,row.size()):
			for side in [-1.,1.]:
				var pos=Vector3(row[0],row[1],row[j])
				var angle=near*side+(deg_to_rad(6.92) if current==2 else 0.)
				sign_at(["小叶车站","森林车站","海边车站"][current],pos+Vector3.UP*.055,angle,.22)
				sign_at(["Little Leaf Station","Forest Station","Seaside Station"][current],pos-Vector3.UP*.113,angle,.08)

var cn=SystemFont.new()
func sign_at(words,point,angle,size,ink=Color("304d43")):
	if cn.font_names.is_empty():cn.font_names=PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC","PingFang SC"])
	var label=Label3D.new()
	label.text=words
	label.font=cn
	label.font_size=96
	label.outline_size=0
	label.pixel_size=size/96.
	label.modulate=ink
	label.double_sided=false
	label.position=point-site.position+Vector3.BACK.rotated(Vector3.UP,angle)*.041
	label.rotation.y=angle
	site.add_child(label)

func details():
	var sites=[
		[[9319.3,67.72,7092.8],[9319.3,67.72,7124],[9333.3,67.85,7092.8],[9333.3,67.85,7135]],
		[[3982.85,79.35,7828.25],[3994.2,79.35,7822.5],[3994.2,79.35,7851.65]],
		[[6143.3,23.06,10842],[6154.4,23.06,10837.9],[6157.,23.06,10859.7]]]
	var tilt=deg_to_rad(6.92)
	for row in sites[current]:
		for side in [-1.,1.]:
			clock(Vector3(row[0],row[1],row[2]),PI*.5*side+(tilt if current==2 else 0.),.27,.075)
	if current==1:
		clock(Vector3(3973.5,80.45,7815.8),PI,.55,.067)
		clock(Vector3(3973.5,80.45,7840.2),0.,.55,.067)
	if current==2:
		clock(Vector3(6136.5,22.75,10879.4),tilt-PI*.5,.98,.064)
		clock(Vector3(6140.2,22.75,10882.3),tilt,.98,.064)
		clock(Vector3(6143.05,22.75,10878.6),tilt+PI*.5,.98,.064)
		clock(Vector3(6139.4,22.75,10875.7),tilt+PI,.98,.064)
	var places=get_parent().get_node("places")
	for row in preload("res://terrain/stations/trees.gd").ROWS[current]:
		var tree=MeshInstance3D.new()
		tree.mesh=places.tree_model("station_round",posmod(int(row[0]*10),4),false)
		var size=tree.mesh.get_aabb().size
		var width=4.6 if current==0 else 7.
		var scale_x=width/maxf(size.x,size.z)
		tree.scale=Vector3(scale_x,(width+1.8)/size.y,scale_x)
		if current==2:
			# grove_town.fit already accounts for leaf-card extents (radius 1).
			tree.scale=Vector3(3.5,6.75+.28*sin(row[0]*3.),3.5)
			tree.rotation.y=fposmod(row[0]*1.42,TAU)
		tree.position=Vector3(row[0],row[1],row[2])-site.position
		site.add_child(tree)

func clock(at,angle,radius,offset):
	var face=Node3D.new()
	site.add_child(face)
	face.position=at-site.position
	face.rotation.y=angle
	var ink=StandardMaterial3D.new()
	ink.albedo_color=Color("26372d")
	for period in [1.,12.]:
		var pivot=Node3D.new()
		face.add_child(pivot)
		pivot.position.z=offset+(.009 if period==1. else 0.)
		var needle=MeshInstance3D.new()
		needle.mesh=BoxMesh.new()
		var length=radius*(.82 if period==1. else .55)
		needle.mesh.size=Vector3(radius*(.042 if period==1. else .076),length,.006)
		needle.position.y=length*.44
		needle.material_override=ink
		pivot.add_child(needle)
		hands.append([pivot,period])

# Support the paving joints from below. Leave the stair and lift openings clear.
func underlay():
	if current==0:
		slab(Vector3(9317.,65.1,7120.6),10.8,119.8,0.)
	elif current==1:
		steps(7811.8,4.04,[Vector2(3968.2,72.91),Vector2(3968.88,72.91),Vector2(3973.15,74.86),Vector2(3974.81,74.86),Vector2(3979.1,76.81),Vector2(3979.6,76.81)])
		steps(7828.,7.52,[Vector2(3951.23,69.39),Vector2(3955.31,71.32),Vector2(3956.54,71.32),Vector2(3959.95,72.92),Vector2(3960.3,72.92)])
		slab(Vector3(3964.42,72.9,7811.8),9.22,4.05,0.)
		slab(Vector3(3983.,76.8,7846.),5.94,119.8,0.)
		slab(Vector3(3994.2,76.8,7846.),8.42,119.8,0.)
	else:
		var angle=deg_to_rad(6.92)
		for row in [[-5.35,2.6,6.88,109.2],[6.2,2.6,8.58,109.2],[5.3,61.6,28.18,8.8]]:
			var pos=Vector3(row[0],0.,row[1]).rotated(Vector3.UP,angle)
			slab(pos+site.position,row[2],row[3],angle)

func slab(centre,width,length_m,angle):
	var base=StaticBody3D.new()
	base.collision_layer=8
	base.collision_mask=0
	var shape=CollisionShape3D.new()
	shape.shape=BoxShape3D.new()
	shape.shape.size=Vector3(width,.12,length_m)
	base.add_child(shape)
	site.add_child(base)
	base.position=centre-site.position-Vector3.UP*.056
	base.rotation.y=angle

func steps(z,width,profile):
	for i in range(1,profile.size()):
		var a=profile[i-1]
		var b=profile[i]
		var body=StaticBody3D.new()
		var shape=CollisionShape3D.new()
		shape.shape=BoxShape3D.new()
		shape.shape.size=Vector3(a.distance_to(b)+.02,.12,width)
		body.collision_layer=8
		body.collision_mask=0
		body.rotation.z=(b-a).angle()
		site.add_child(body)
		body.position=Vector3((a.x+b.x)*.5,(a.y+b.y)*.5,z)-site.position-body.basis.y*.06
		body.add_child(shape)

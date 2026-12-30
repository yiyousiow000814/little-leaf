extends "res://terrain/rooms/decor/park.gd"
## 麦丘 1–8, 10. All named openings, side rooms and finishes remain house-local.
const HOMES=["11091","11092","11093","11094","11095","11096","11097","11098","11099"]
const LINEN=preload("res://terrain/rooms/decor/mai_cloth.gdshader")
var shapes:Dictionary={}
var entries

var village:String
func _init(region:String="wheat"):
	village=region
	super("mai" if region=="wheat" else region)

func _near_plan(plan,at:Vector2,margin:float)->bool:
	for r in plan.regions:
		if Rect2(r[0],r[1],r[2]-r[0],r[3]-r[1]).grow(margin).has_point(at):return true
	return false

func _pleats(span:float,drop:float,inset:bool)->ArrayMesh:
	var key=Vector3(span,drop,float(inset))
	if shapes.has(key):return shapes[key]
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rows:=ceili(drop/.14)
	var outer:=span*.5+.095
	var idx:=0
	for side in [-1.,1.]:
		for j in rows+1:
			var v:=float(j)/rows
			var width:float=(.185*span+.076)*(.87+.13*v)
			for i in 33:
				var u:=i/32.
				var a:=8.*PI*u
				var x:float=side*(outer-width*u)
				st.set_uv(Vector2(u,v))
				st.set_uv2(Vector2(v,side*outer*(1.-u)-x))
				var depth:=.015*sin(a)*(.72+.28*v)
				st.set_normal(Vector3(side*8.*PI*.015*cos(a)/width,0.,1.).normalized())
				st.add_vertex(Vector3(x,-.015-drop*v+.004*v*cos(a),depth))
				if j<rows and i<32:
					for k in ([0,1,33,1,34,33] if side<0 else [0,33,1,1,33,34]):st.add_index(idx+k)
				idx+=1
		# Each ring shares its panel's UV2.y travel and sits at a fold crossing.
		var ring:=TorusMesh.new()
		ring.inner_radius=.016
		ring.outer_radius=.021
		ring.rings=10
		ring.ring_segments=4
		var arrays:=ring.get_mesh_arrays()
		var axis:=Basis(Vector3.BACK,PI*.5)
		for k in 5:
			var u:=k*.25
			var x:float=side*(outer-(.185*span+.076)*.87*u)
			for a in arrays[Mesh.ARRAY_VERTEX].size():
				st.set_normal(axis*arrays[Mesh.ARRAY_NORMAL][a])
				st.set_uv(Vector2(-1.,-1.))
				st.set_uv2(Vector2(0.,side*outer*(1.-u)-x))
				st.add_vertex(axis*arrays[Mesh.ARRAY_VERTEX][a]+Vector3.RIGHT*x)
			for a in arrays[Mesh.ARRAY_INDEX]:st.add_index(idx+a)
			idx+=arrays[Mesh.ARRAY_VERTEX].size()
	if not inset:
		var post:=CylinderMesh.new()
		post.height=.073
		post.top_radius=.011
		post.bottom_radius=.014
		post.radial_segments=8
		post.rings=0
		var brace:=post.get_mesh_arrays()
		var turn:=Basis(Vector3.RIGHT,PI*.5)
		for side in [-1.,1.]:
			var p:=Vector3(side*(outer+.041),0.,-.031)
			for i in brace[Mesh.ARRAY_VERTEX].size():
				st.set_normal(turn*brace[Mesh.ARRAY_NORMAL][i])
				st.set_uv(Vector2(-1.,-1.))
				st.set_uv2(Vector2.ZERO)
				st.add_vertex(turn*brace[Mesh.ARRAY_VERTEX][i]+p)
			for i in brace[Mesh.ARRAY_INDEX]:st.add_index(idx+i)
			idx+=brace[Mesh.ARRAY_VERTEX].size()
	var mesh:=st.commit()
	mesh.custom_aabb=mesh.get_aabb().grow(.09)
	shapes[key]=mesh
	return mesh

func _dress(house,plan):
	var curtains: Array=[]
	for joint in house.get_children():
		if not (joint is Node3D and joint.get_child_count()>=2 and joint.get_child(0) is MeshInstance3D and joint.get_child(0).mesh is CylinderMesh):continue
		for p in plan.rails:
			if Vector3(p[0],p[1],p[2]).distance_to(joint.position)>.003:continue
			var rod=joint.get_child(0)
			for old in joint.get_children().slice(1):old.free()
			rod.position.z=-.081 if p[8] else .064
			rod.position.y=-p[9]
			rod.scale.y=p[4]+(.332 if p[8] else .36)
			var node:=MeshInstance3D.new()
			node.mesh=_pleats(p[4],p[5]-.015,p[8])
			node.position=rod.position
			var mat:=ShaderMaterial.new()
			mat.shader=LINEN
			mat.set_shader_parameter("top_color",Color(plan.colors[int(p[6][0])]))
			mat.set_shader_parameter("border_color",Color(plan.colors[int(p[6][1])]))
			mat.set_shader_parameter("gathered",0. if p[7] else 1.)
			mat.set_shader_parameter("inset",p[8])
			node.material_override=mat
			node.name="Linen"
			joint.add_child(node)
			curtains.append(node)
			break
	house.set_meta("linen",curtains)

# Future schedules can gather a pair or air a window without changing the
# physical opening, its visibility or the light. The mounting bar stays put.
func draw_pair(house,index:int,opened:bool):
	var node:MeshInstance3D=house.get_meta("linen")[index]
	var current=float(node.material_override.get_shader_parameter("gathered"))
	if node.has_meta("draw"):node.get_meta("draw").kill()
	var tween:=node.create_tween()
	node.set_meta("draw",tween)
	var end:=1. if opened else 0.
	tween.tween_property(node.material_override,"shader_parameter/gathered",end,absf(current-end)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)

func air_window(house,index:int,opened:bool):
	var node:MeshInstance3D=house.get_meta("linen")[index]
	node.set_meta("ajar",opened)

func refresh(occupants,lights,eye):
	super(occupants,lights,eye)
	if not is_instance_valid(entries) or not entries.active.has(village):return
	var doors=entries.active[village][1]
	for id in occupants:
		if not manifest.plans.has(id):continue
		var house:Node3D=occupants[id]
		if not house.has_meta("vents") or house.get_meta("vent_source",0)!=doors.get_instance_id():
			var links: Array=[]
			for node in house.get_meta("linen"):
				var linked: Array=[]
				for portal in doors.rows:
					var p:Vector3=portal[0].to_local(node.global_position)
					if absf(p.x)<2.45 and absf(p.z+.46)<.27 and p.y>1. and p.y<2.8:linked.append(portal)
				links.append([node,linked,0.])
			house.set_meta("vents",links)
			house.set_meta("vent_source",doors.get_instance_id())
		for link in house.get_meta("vents"):
			var amount:=1. if link[0].get_meta("ajar",false) else 0.
			for row in link[1]:amount=maxf(amount,smoothstep(.05,.96,row[4]))
			if not is_equal_approx(link[2],amount):
				link[0].material_override.set_shader_parameter("vent",amount)
				link[2]=amount

func _wall_tint(colors: Array,pattern:String):
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://terrain/rooms/decor/mai_wall.gdshader")
	var kind:=0
	match pattern:
		"两色手刷":kind=1
		"木板下墙":kind=2
		"瓷砖腰线":kind=3
		"露石":kind=4
		"叶印","菱格","花印","宽竖条","拼纸":kind=5
	mat.set_shader_parameter("surface_type",kind)
	for i in 4:
		var c:=Color(colors[i])
		mat.set_shader_parameter("c"+str(i),Vector3(c.r,c.g,c.b))
	return mat

# Return the rounded top edge into the wall. The clipped spans include
# separate pieces below windows, clear of the actual door apertures.
func _wall(group:Node3D,plan:Dictionary,id:String):
	super(group,plan,id)
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count:=0
	for p in plan.panels:
		if p[0] not in ["木板下墙","素"]:continue
		var wood:bool=p[0]=="木板下墙"
		var top:=1.036 if wood else .09
		if p[5]>=top or p[7]<top:continue
		var low:=top-.045 if wood else .003
		var depth:=.025 if wood else .012
		var along:bool=p[1]=="S" or p[1]=="N"
		var sign_in:=1. if p[1] in ["S","W"] else -1.
		var inward:Vector3=(Vector3.FORWARD if along else Vector3.RIGHT)*sign_in
		var profile:=[Vector2(-.002,low),Vector2(depth,low),Vector2(depth,top-.004),Vector2(depth-.0012,top-.0012),Vector2(depth-.004,top),Vector2(-.002,top)]
		for j in 5:
			var l:Vector2=profile[j]
			var r:Vector2=profile[j+1]
			var normal:Vector3=(inward*(r.y-l.y)-Vector3.UP*(r.x-l.x)).normalized()
			for k in [0,1,2,2,1,3]:
				var u:float=p[4] if k%2==0 else p[6]
				var pt:Vector2=l if k<2 else r
				var pos:=Vector3(u,pt.y,-p[2]) if along else Vector3(p[2],pt.y,-u)
				st.set_normal(normal)
				st.set_color(Color(plan.colors[3 if wood else 1]))
				st.add_vertex(pos+inward*pt.x+Vector3.UP*p[3])
				count+=1
	if count>0:
		var rail:=MeshInstance3D.new()
		var mat:=StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=true
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		mat.roughness=.75
		rail.mesh=st.commit()
		rail.material_override=mat
		group.add_child(rail)

func _rug(group,plan):
	for r in plan.rugs:
		var w:float=r[2]-r[0]
		var d:float=r[3]-r[1]
		var half:=Vector2(w,d)*.5
		var points:=PackedVector2Array()
		if r[5]=="圆编":
			for i in 64:points.append(half*Vector2.from_angle(TAU*i/64.))
		else:
			for corner in [Vector2(1,1),Vector2(-1,1),Vector2(-1,-1),Vector2(1,-1)]:
				for i in 4:
					var a:float=corner.angle()-PI*.25+i*PI/6.
					points.append((half-Vector2.ONE*.024)*corner+Vector2.from_angle(a)*.024)
		var st:=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in points.size():
			var a:Vector2=points[i-1]
			var b:Vector2=points[i]
			var x:=a*(half-Vector2.ONE*.021)/half
			var y:=b*(half-Vector2.ONE*.021)/half
			for v in [Vector2.ZERO,x,y,x,a,y,y,a,b]:
				var uv:Vector2=v+half
				st.set_normal(Vector3.UP)
				st.set_uv(uv)
				st.add_vertex(Vector3(r[0]+uv.x,r[4]+(.0055 if v==a or v==b else .014),-r[1]-uv.y))
		var item:=MeshInstance3D.new()
		item.mesh=st.commit()
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat=_tint(5,plan.colors,r[6])
		mat.set_shader_parameter("c0",Vector3(w,d,["","圆编","边框","宽条","流苏格"].find(r[5])))
		item.material_override=mat
		group.add_child(item)
